"""Modèle de Cox pondéré pour une enquête à plan de sondage complexe.

NHANES n'est pas un échantillon simple : certains groupes sont surreprésentés, et les personnes
sont tirées par grappes géographiques. Ignorer le premier point biaise les estimations, ignorer
le second rend les intervalles trop étroits. L'âge sert d'échelle de temps : on compare à chaque
âge ceux qui meurent à ceux du même âge encore en vie.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Ajustement:
    noms: list[str]
    beta: np.ndarray
    variance: np.ndarray
    evenements: int
    effectif: int
    influence: np.ndarray | None = None      # contribution de chaque personne aux coefficients

    def rapport(self, nom: str) -> dict:
        """Rapport de risque (hazard ratio) et intervalle à 95 %."""
        i = self.noms.index(nom)
        return self._resume(self.beta[i], self.variance[i, i])

    def contraste(self, plus: str, moins: str) -> dict:
        """Remplacer « moins » par « plus », à quantité égale."""
        c = np.zeros(len(self.beta))
        c[self.noms.index(plus)], c[self.noms.index(moins)] = 1, -1
        return self._resume(c @ self.beta, c @ self.variance @ c)

    def _resume(self, b: float, v: float) -> dict:
        e = np.sqrt(v)
        return {"rr": float(np.exp(b)), "bas": float(np.exp(b - 1.96 * e)), "haut": float(np.exp(b + 1.96 * e)),
                "beta": float(b), "erreur": float(e), "evenements": self.evenements}


def variance_de_plan(scores: np.ndarray, strates, grappes) -> np.ndarray:
    """Variance d'une somme, estimée entre grappes d'une même strate."""
    d = pd.DataFrame(scores).assign(_s=np.asarray(strates), _g=np.asarray(grappes))
    totaux = d.groupby(["_s", "_g"]).sum()
    n = totaux.groupby(level=0).transform("size").to_numpy()
    ecart = (totaux - totaux.groupby(level=0).transform("mean")).to_numpy()
    facteur = np.where(n > 1, n / np.maximum(n - 1, 1), 0.0)
    return (ecart * facteur[:, None]).T @ ecart


def ajuster(x: pd.DataFrame, entree, sortie, evenement, poids=None, strates=None, grappes=None,
            iterations: int = 40) -> Ajustement:
    """Vraisemblance partielle pondérée (égalités selon Breslow), avec entrée différée."""
    noms = list(x.columns)
    brut = x.to_numpy(float)
    centre, echelle = brut.mean(0), brut.std(0)
    if (echelle == 0).any():
        raise ValueError(f"variable constante : {[n for n, e in zip(noms, echelle) if e == 0]}")
    z = (brut - centre) / echelle
    entree, sortie = np.asarray(entree, float), np.asarray(sortie, float)
    d = np.asarray(evenement, bool)
    w = np.ones(len(z)) if poids is None else np.asarray(poids, float) / np.mean(poids)
    temps = np.unique(sortie[d])
    ordre_s, ordre_e = np.argsort(sortie), np.argsort(entree)
    rang_s = np.searchsorted(sortie[ordre_s], temps, "left")      # à risque : sortie ≥ t
    rang_e = np.searchsorted(entree[ordre_e], temps, "left")      # et entrée < t
    fin = np.searchsorted(temps, sortie, "right")
    debut = np.searchsorted(temps, entree, "right")
    morts = np.zeros(len(temps))
    np.add.at(morts, np.searchsorted(temps, sortie[d]), w[d])

    def a_risque(v):
        """Somme de v sur les personnes à risque à chaque instant de décès."""
        def restant(ordre, rang):
            c = np.concatenate([np.cumsum(v[ordre][::-1], axis=0)[::-1], np.zeros((1, *v.shape[1:]))])
            return c[rang]
        return restant(ordre_s, rang_s) - restant(ordre_e, rang_e)

    def etat(beta):
        r = w * np.exp(z @ beta)
        s0 = a_risque(r)
        moyenne = a_risque(r[:, None] * z) / s0[:, None]
        base = morts / s0
        cumul = np.concatenate([[0], np.cumsum(base)])
        expose = cumul[fin] - cumul[debut]
        gradient = (w[d, None] * z[d]).sum(0) - (morts[:, None] * moyenne).sum(0)
        info = (z * (r * expose)[:, None]).T @ z - (moyenne * morts[:, None]).T @ moyenne
        vrais = (w[d] * (z[d] @ beta)).sum() - (morts * np.log(s0)).sum()
        return r, moyenne, base, expose, gradient, info, vrais

    beta = np.zeros(z.shape[1])
    courant = etat(beta)
    for tour in range(iterations):
        pas = np.linalg.solve(courant[5], courant[4])
        for _ in range(20):                               # demi-pas si la vraisemblance recule
            essai = etat(beta + pas)
            if np.isfinite(essai[6]) and essai[6] >= courant[6] - 1e-9:
                break
            pas = pas / 2
        gain = essai[6] - courant[6]
        beta, courant = beta + pas, essai
        # Une catégorie sans aucun décès a un coefficient infini : il file, la vraisemblance ne bouge plus
        # et les autres coefficients non plus. On s'arrête là.
        if np.abs(pas).max() < 1e-8 or (tour > 12 and gain < 1e-9 * abs(courant[6])):
            break
    else:
        raise RuntimeError("le modèle de Cox n'a pas convergé")

    r, moyenne, base, expose, _, info, _ = courant
    inverse = np.linalg.inv(info)
    influence = None
    if strates is None:
        variance = inverse
    else:
        cumul_m = np.vstack([np.zeros(z.shape[1]), np.cumsum(base[:, None] * moyenne, axis=0)])
        residus = -(r[:, None] * (z * expose[:, None] - (cumul_m[fin] - cumul_m[debut])))
        residus[d] += w[d, None] * (z[d] - moyenne[np.searchsorted(temps, sortie[d])])
        influence = residus @ inverse
        variance = variance_de_plan(influence, strates, grappes)
        influence = influence / echelle
    return Ajustement(noms, beta / echelle, variance / np.outer(echelle, echelle), int(d.sum()), len(z), influence)


def regression(y, x: pd.DataFrame, poids, strates, grappes) -> tuple[pd.Series, pd.Series]:
    """Moindres carrés pondérés, erreurs types conformes au plan de sondage."""
    a = np.column_stack([np.ones(len(x)), x.to_numpy(float)])
    y, w = np.asarray(y, float), np.asarray(poids, float)
    inverse = np.linalg.inv((a * w[:, None]).T @ a)
    b = inverse @ (a * w[:, None]).T @ y
    v = inverse @ variance_de_plan(a * (w * (y - a @ b))[:, None], strates, grappes) @ inverse
    noms = ["constante", *x.columns]
    return pd.Series(b, noms), pd.Series(np.sqrt(np.diag(v)), noms)
