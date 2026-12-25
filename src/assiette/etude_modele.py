"""Statistique de l'article : imputation, calibration, contraste entre deux causes de décès.

Tout y est testé sur données fabriquées (tests/test_etude.py). Le modèle de Cox lui-même est dans
`cox.py` ; ici, on combine plusieurs modèles ajustés sur les mêmes personnes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm, t as student

from . import cox

# --- Moindres carrés pondérés, brique commune -------------------------------------------------------


def _coefs(z: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    a = z * w[:, None]
    return np.linalg.solve(a.T @ z + 1e-8 * np.diag((a * z).sum(0) + 1e-12), a.T @ y)


def _avec_constante(z) -> np.ndarray:
    z = np.asarray(z, float)
    e = z.std(0)
    return np.column_stack([np.ones(len(z)), (z - z.mean(0)) / np.where(e > 0, e, 1)])


# --- Imputation multiple ----------------------------------------------------------------------------


def risque_cumule(entree, sortie, evenement) -> np.ndarray:
    """Nelson-Aalen sur le suivi de chacun : résume l'issue pour l'imputation (White et Royston)."""
    entree, sortie, d = np.asarray(entree, float), np.asarray(sortie, float), np.asarray(evenement, bool)
    temps, morts = np.unique(sortie[d], return_counts=True)
    a_risque = np.searchsorted(np.sort(entree), temps, "left") - np.searchsorted(np.sort(sortie), temps, "left")
    cumul = np.concatenate([[0], np.cumsum(morts / np.maximum(a_risque, 1))])
    return cumul[np.searchsorted(temps, sortie, "right")] - cumul[np.searchsorted(temps, entree, "right")]


def imputer(t: pd.DataFrame, incompletes: list[str], auxiliaires: pd.DataFrame, jeux: int = 20, tours: int = 8,
            donneurs: int = 10, graine: int = 0) -> list[pd.DataFrame]:
    """Équations enchaînées par appariement prédictif : chaque trou reçoit la valeur d'une personne ressemblante.

    Les coefficients sont retirés au sort à chaque passage (rééchantillonnage), pour que les jeux diffèrent
    autant que l'incertitude le demande. Les valeurs imputées existent toujours dans les données.
    """
    trous = {c: t[c].isna().to_numpy() for c in incompletes if t[c].isna().any()}
    fixes = _avec_constante(auxiliaires)
    sortie = []
    for j in range(jeux):
        rng = np.random.default_rng((graine, j))
        v = {c: t[c].to_numpy(float).copy() for c in incompletes}
        for c, m in trous.items():
            v[c][m] = rng.choice(v[c][~m], m.sum())
        for _ in range(tours if len(trous) > 1 else 1):
            for c, m in sorted(trous.items(), key=lambda k: k[1].sum()):
                z = np.column_stack([fixes, _avec_constante(np.column_stack([v[k] for k in incompletes if k != c] or [np.zeros(len(t))]))[:, 1:]])
                obs = np.flatnonzero(~m)
                b = _coefs(z[obs], v[c][obs], np.ones(len(obs)))
                tirage = rng.choice(obs, len(obs))
                b_tire = _coefs(z[tirage], v[c][tirage], np.ones(len(obs)))
                pred = z[obs] @ b
                ordre = np.argsort(pred)
                place = np.searchsorted(pred[ordre], z[m] @ b_tire)
                debut = np.clip(place - donneurs // 2, 0, len(obs) - donneurs)
                v[c][m] = v[c][obs[ordre[debut + rng.integers(0, donneurs, m.sum())]]]
        sortie.append(pd.DataFrame(v, index=t.index))
    return sortie


def rubin(estimations: np.ndarray, variances: np.ndarray, ddl: float) -> dict:
    """Règles de Rubin, degrés de liberté de Barnard et Rubin (jamais plus que ceux du plan)."""
    q, u = np.asarray(estimations, float), np.asarray(variances, float)
    m = len(q)
    moyenne, dedans = q.mean(), u.mean()
    entre = q.var(ddof=1) if m > 1 else 0.0
    total = dedans + (1 + 1 / m) * entre
    part = (1 + 1 / m) * entre / total
    observe = (ddl + 1) / (ddl + 3) * ddl * (1 - part)
    nu = 1 / (part ** 2 / (m - 1) + 1 / observe) if part > 1e-12 and m > 1 else ddl
    return resume(moyenne, np.sqrt(total), nu) | {"part_manquante": float(part)}


def resume(b: float, e: float, ddl: float) -> dict:
    q = student.ppf(0.975, ddl)
    return {"beta": float(b), "erreur": float(e), "ddl": float(ddl), "rr": float(np.exp(b)), "bas": float(np.exp(b - q * e)),
            "haut": float(np.exp(b + q * e)), "p": float(2 * student.sf(abs(b / e), ddl))}


def ddl_plan(strates, grappes) -> int:
    d = pd.DataFrame({"s": np.asarray(strates), "g": np.asarray(grappes)}).drop_duplicates()
    return len(d) - d["s"].nunique()


# --- Plusieurs causes, mêmes personnes ----------------------------------------------------------------


@dataclass
class Joint:
    """Coefficients de plusieurs modèles de Cox, avec leur covariance de plan commune."""
    noms: list[tuple[str, str]]       # (cause, variable)
    beta: np.ndarray
    variance: np.ndarray
    ddl: int
    evenements: dict

    def combinaison(self, poids: dict) -> tuple[float, float]:
        c = np.zeros(len(self.beta))
        for cle, v in poids.items():
            c[self.noms.index(cle)] += v
        return float(c @ self.beta), float(c @ self.variance @ c)


def joint(x: dict | pd.DataFrame, entree, sortie, causes: dict[str, np.ndarray], poids, strates, grappes, garder: list[str]) -> Joint:
    """Un Cox par cause ; la covariance entre causes vient des fonctions d'influence, sommées par grappe.

    Supposer l'indépendance serait faux : ce sont les mêmes personnes, les mêmes menus, les mêmes grappes.
    """
    noms, beta, influence, n = [], [], [], {}
    for cause, d in causes.items():
        xc = x[cause] if isinstance(x, dict) else x
        m = cox.ajuster(xc, entree, sortie, d, poids, strates, grappes)
        i = [m.noms.index(v) for v in garder]
        noms += [(cause, v) for v in garder]
        beta.append(m.beta[i])
        influence.append(m.influence[:, i])
        n[cause] = m.evenements
    return Joint(noms, np.concatenate(beta), cox.variance_de_plan(np.hstack(influence), strates, grappes), ddl_plan(strates, grappes), n)


def tirage_grappes(strates, grappes, rng) -> np.ndarray:
    """Bootstrap de Rao et Wu : n − 1 grappes tirées avec remise par strate, poids remis à l'échelle."""
    s, g = np.asarray(strates), np.asarray(grappes)
    cle, code = np.unique(np.column_stack([s, g]).astype(float), axis=0, return_inverse=True)
    facteur = np.zeros(len(cle))
    for st in np.unique(cle[:, 0]):
        i = np.flatnonzero(cle[:, 0] == st)
        n = len(i)
        facteur[i] = n / (n - 1) * np.bincount(rng.integers(0, n, n - 1), minlength=n) if n > 1 else 1.0
    return facteur[code.ravel()]


# --- Erreur de mesure -----------------------------------------------------------------------------------


@dataclass
class Calibration:
    """Variances de l'habitude et de l'erreur d'un jour, à covariables égales."""
    variables: list[str]
    habitude: np.ndarray      # Σ_T
    erreur: np.ndarray        # Σ_e, un seul jour

    def matrice(self, jours: int) -> np.ndarray:
        """Coefficients de l'habitude attendue sur la moyenne observée (matrice de fiabilité)."""
        return self.habitude @ np.linalg.inv(self.habitude + self.erreur / jours)

    def fiabilite(self, jours: int) -> dict:
        v, e = np.diag(self.habitude), np.diag(self.erreur)
        return dict(zip(self.variables, v / (v + e / jours)))


def calibrer(jour1: pd.DataFrame, jour2: pd.DataFrame, z, poids, facteur: float = 1.0) -> tuple[Calibration, pd.DataFrame]:
    """Calibration par régression sur rappels répétés.

    Deux rappels du même individu partagent son habitude, pas ses hasards : leur covariance, à covariables
    égales, est la variance de l'habitude. Renvoie l'habitude attendue de chacun, qu'il ait un ou deux
    rappels. « facteur » réduit la variance de l'habitude, pour simuler une erreur plus forte qu'estimée.
    """
    v, w = list(jour1.columns), np.asarray(poids, float)
    a, b = jour1.to_numpy(float), jour2[v].to_numpy(float)
    deux = ~np.isnan(b).any(1)
    zc = _avec_constante(z)
    # Le second rappel (par téléphone) a une moyenne un peu différente : on la ramène à celle du premier.
    decalage = np.average(b[deux] - a[deux], axis=0, weights=w[deux])
    b = b - decalage
    moyenne = np.where(deux[:, None], (a + np.where(deux[:, None], b, 0)) / 2, a)
    attendu = zc @ _coefs(zc, a, w)
    ra, rb, wd = (a - attendu)[deux], (b - attendu)[deux], w[deux] / w[deux].sum()
    ra, rb = ra - wd @ ra, rb - wd @ rb
    croise = (ra * wd[:, None]).T @ rb
    habitude = (croise + croise.T) / 2 * facteur
    ecart = ra - rb
    erreur = (ecart * wd[:, None]).T @ ecart / 2
    if facteur != 1:      # variance totale inchangée : ce qui n'est plus de l'habitude est de l'erreur
        erreur = erreur + (croise + croise.T) / 2 * (1 - facteur)
    valeurs, vecteurs = np.linalg.eigh(habitude)
    habitude = vecteurs @ np.diag(np.maximum(valeurs, 1e-4 * np.diag(habitude + erreur).min())) @ vecteurs.T
    c = Calibration(v, habitude, erreur)
    x = np.where(deux[:, None], attendu + (moyenne - attendu) @ c.matrice(2).T, attendu + (moyenne - attendu) @ c.matrice(1).T)
    return c, pd.DataFrame(x, columns=v, index=jour1.index)


def calibrer_courbe(jour1: pd.Series, jour2: pd.Series, z, poids, noeuds=(0.5, 0.75, 0.9, 0.97)) -> pd.Series:
    """Sans loi supposée : E[second rappel | premier, covariables] est l'habitude attendue sachant le premier.

    Courbe linéaire par morceaux, avec un saut pour « aucune viande ce jour-là ». Le second rappel ne sert
    qu'à apprendre la courbe.
    """
    a = jour1.to_numpy(float)
    q = np.unique(np.quantile(a[a > 0], noeuds))
    base = np.column_stack([a > 0, a, *[np.maximum(a - k, 0) for k in q]])
    g = np.column_stack([_avec_constante(z), base / np.where(base.std(0) > 0, base.std(0), 1)])
    ok = jour2.notna().to_numpy()
    return pd.Series(g @ _coefs(g[ok], jour2.to_numpy(float)[ok], np.asarray(poids, float)[ok]), index=jour1.index)


def deux_parties(jour1: pd.Series, jour2: pd.Series, z, poids, points: int = 11) -> tuple[dict, pd.Series]:
    """Modèle de type NCI : manger de la viande ou non ce jour-là, puis combien, avec effets personnels corrélés.

    Probabilité logistique, quantité log-normale ; les covariables entrent par deux scores estimés d'abord,
    dont l'échelle est réestimée avec le reste. Vraisemblance intégrée par quadrature de Gauss-Hermite.
    Renvoie les paramètres et l'habitude attendue de chacun (espérance a posteriori de probabilité × quantité).
    """
    from scipy.optimize import minimize
    from scipy.special import expit, log_expit

    y = np.column_stack([jour1, jour2]).astype(float)
    vu, mange = ~np.isnan(y), np.nan_to_num(y) > 0
    w = np.asarray(poids, float) / np.mean(poids)
    zc = _avec_constante(z)
    b = np.zeros(zc.shape[1])
    for _ in range(8):                                  # régression logistique du premier jour
        p = expit(zc @ b)
        b = b + _coefs(zc, (mange[:, 0] - p) / np.maximum(p * (1 - p), 1e-6), w * p * (1 - p))
    s1 = zc @ b
    ly = np.log(np.where(mange, y, 1))
    oui = mange[:, 0]
    s2 = zc @ _coefs(zc[oui], ly[oui, 0], w[oui])
    s1c, m1, s2c, m2 = s1 - s1.mean(), s1.mean(), s2 - s2.mean(), s2.mean()
    n, h = np.polynomial.hermite.hermgauss(points)
    u, v = (g.ravel() * np.sqrt(2) for g in np.meshgrid(n, n))
    lh = np.log(np.outer(h, h).ravel() / np.pi)
    signe = np.where(mange, 1.0, -1.0)

    def grille(q):
        a0, a1, b0, b1, l1, l2, lr, le = q
        e1, e2, r, se = np.exp(l1), np.exp(l2), np.tanh(lr), np.exp(le)
        eta = (a0 + a1 * s1c)[:, None] + e1 * u
        mu = (b0 + b1 * s2c)[:, None] + e2 * (r * u + np.sqrt(1 - r ** 2) * v)
        ll = np.repeat(lh[None], len(y), 0)
        for j in range(2):
            ll = ll + np.where(vu[:, j, None], log_expit(signe[:, j, None] * eta), 0)
            ll = ll + np.where(mange[:, j, None], -0.5 * ((ly[:, j, None] - mu) / se) ** 2 - le, 0)
        return ll, eta, mu, se

    def cout(q):
        ll = grille(q)[0]
        haut = ll.max(1)
        return -(w * (haut + np.log(np.exp(ll - haut[:, None]).sum(1)))).sum() / w.sum()

    depart = np.array([m1, 1, m2, 1, -0.7, -1.0, 0.0, np.log(ly[oui, 0].std() * 0.9)])
    r = minimize(cout, depart, method="L-BFGS-B", bounds=[(None, None)] * 4 + [(-4, 2), (-4, 2), (-3, 3), (-4, 3)],
                 options={"maxiter": 80})
    ll, eta, mu, se = grille(r.x)
    post = np.exp(ll - ll.max(1)[:, None])
    post /= post.sum(1)[:, None]
    habitude = (post * expit(eta) * np.exp(mu + se ** 2 / 2)).sum(1)
    noms = ["alpha0", "alpha1", "beta0", "beta1", "log_sd_proba", "log_sd_quantite", "atanh_rho", "log_sd_jour"]
    return dict(zip(noms, map(float, r.x))) | {"converge": bool(r.success)}, pd.Series(habitude, index=jour1.index)


# --- Lectures des résultats ----------------------------------------------------------------------------------


def holm(p: list[float]) -> list[float]:
    p = np.asarray(p, float)
    ordre = np.argsort(p)
    corrige = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[ordre])
    sortie = np.empty(len(p))
    sortie[ordre] = np.minimum(corrige, 1)
    return sortie.tolist()


def valeur_e(rr: float) -> float:
    """Force minimale qu'un facteur oublié devrait avoir avec la viande ET avec le décès (VanderWeele et Ding)."""
    r = max(rr, 1 / rr)
    return float(r + np.sqrt(r * (r - 1)))


def stouffer(z: list[float], poids: list[float]) -> dict:
    z, w = np.asarray(z, float), np.asarray(poids, float)
    s = float((w * z).sum() / np.sqrt((w ** 2).sum()))
    return {"z": s, "p": float(2 * norm.sf(abs(s)))}


def decouper(p: pd.DataFrame, age_coupe: float) -> pd.DataFrame:
    """Coupe le suivi de chacun à un âge atteint : deux périodes, donc deux effets possibles."""
    c = age_coupe * 12
    avant = p[p["entree"] < c].assign(tardif=0)
    coupe = avant["sortie"] > c
    avant = avant.assign(sortie=avant["sortie"].clip(upper=c), deces=avant["deces"].mask(coupe, 0), cause=avant["cause"].mask(coupe, 0))
    apres = p[p["sortie"] > c].assign(tardif=1)
    return pd.concat([avant, apres.assign(entree=apres["entree"].clip(lower=c))], ignore_index=True)
