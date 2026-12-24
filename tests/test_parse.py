import io
import json
import zipfile

import numpy as np
import pandas as pd
import pytest

from assiette import collect, config, features, litterature, parse


def test_mortalite_largeur_fixe(tmp_path):
    """Lignes réelles du NCHS : non éligible, vivant, décédé."""
    f = tmp_path / "m.dat"
    f.write_text("31128         2.   ..                     .  .\n"
                 "32127         10   ..                     166165\n"
                 "01003         1100201                     44 43 \n")
    t = parse.mortalite(f)
    assert t["SEQN"].tolist() == [31128, 32127, 1003]
    assert t["eligible"].tolist() == [2, 1, 1]
    assert np.isnan(t["deces"][0]) and t["deces"].tolist()[1:] == [0, 1]
    assert t["cause"][2] == 2 and t["mois"].tolist()[1:] == [165, 43]


def test_sr11_guillemets_et_separateurs(tmp_path):
    f = tmp_path / "sr11.zip"
    with zipfile.ZipFile(f, "w") as z:
        z.writestr("nut_data.txt", "~01001~^~203~^.850^16^.074^~1~\r\n~01001~^~204~^81.110^580^.065^~1~\r\n")
    t = parse.sr11(f)
    assert t["ndb"].tolist() == [1001, 1001] and t["valeur"].tolist() == [0.85, 81.11]


def test_sr_legacy_une_ligne_par_aliment(tmp_path):
    f = tmp_path / "sr.zip"
    with zipfile.ZipFile(f, "w") as z:
        z.writestr("d/food.csv", 'fdc_id,data_type,description,food_category_id\n7,x,"Apples, raw",9\n')
        z.writestr("d/sr_legacy_food.csv", "fdc_id,NDB_number\n7,9003\n")
        z.writestr("d/food_category.csv", "id,code,description\n9,0900,Fruits and Fruit Juices\n")
        z.writestr("d/food_nutrient.csv", "id,fdc_id,nutrient_id,amount\n1,7,1008,52\n2,7,1162,4.6\n3,7,9999,1\n")
    t = parse.sr_legacy(f)
    assert len(t) == 1 and t.loc[0, ["ndb", "energie", "vitamine C"]].tolist() == [9003, 52, 4.6]


def test_archive_extraite_sans_executer(tmp_path):
    """La signature 7z apparaît d'abord dans le programme : il faut prendre la dernière."""
    py7zr = pytest.importorskip("py7zr")
    tampon = io.BytesIO()
    with py7zr.SevenZipFile(tampon, "w") as z:
        z.writestr("bonjour", "a.txt")
    faux_exe = b"MZ programme " + collect.SIGNATURE_7Z + b" suite du programme" + tampon.getvalue()
    [f] = collect.ouvrir_archive_usda(faux_exe, tmp_path / "x")
    assert f.read_text() == "bonjour"
    with pytest.raises(ValueError, match="signature"):
        collect.ouvrir_archive_usda(b"MZ rien", tmp_path / "y")


def test_ngrams(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "RAW", tmp_path)
    (tmp_path / "ngrams").mkdir()
    (tmp_path / "ngrams" / "en_red_meat.json").write_text(json.dumps([{"ngram": "red meat", "timeseries": [1e-7, 2e-7]}]))
    t = parse.ngrams()
    assert t["expression"].unique().tolist() == ["red meat"] and t["annee"].tolist() == [1900, 1901]


def test_citations_verifiees_dans_la_bonne_etude():
    bloc = "\n\n\n".join(f"{i}. Revue.\n\nTitre.\n\n{x}\n\nPMID: {p} [Indexed]" for i, (p, x) in enumerate(
        litterature.CONSTATS.groupby("pmid")["extrait"].agg(" ".join).items(), 1))
    v = litterature.verifier(bloc)
    c = v[v["source"].isin(litterature.CONSTATS["source"])]
    assert c["trouve"].all()
    assert not litterature.verifier(bloc.replace("38%", "83%")).query("source == 'Davis 2004'")["trouve"].any()


def test_risques_publies_coherents():
    r = litterature.RISQUES
    assert ((r["bas"] < r["rr"]) & (r["rr"] < r["haut"])).all()
    for l in r.itertuples():        # le chiffre recopié figure bien dans son extrait
        if "%" not in l.extrait.split("(")[0]:
            assert f"{l.rr:.2f}" in l.extrait.replace("·", ".")


def test_adultes_filtres_et_moyenne_de_deux_jours():
    base = {c: 1.0 for c in parse._colonnes()}
    base |= {"RIDAGEYR": 45, "eligible": 1, "deces": 0, "mois": 60, "RIDEXPRG": np.nan, "DR1DRSTZ": 1, "DR2DRSTZ": 1,
             "WTDRD1": 7000.0, "DR1TKCAL": 2000.0, "DR2TKCAL": 2000.0, "DR1T_PF_MEAT": 4.0, "DR2T_PF_MEAT": 0.0}
    t = pd.DataFrame([base, base | {"RIDAGEYR": 12}, base | {"RIDEXPRG": 1}, base | {"DR1TKCAL": 9e3, "DR2TKCAL": 9e3},
                      base | {"eligible": 2}, base | {"DR2DRSTZ": 2}])
    p, etapes = features.adultes(t)
    assert len(p) == 2 and etapes["20 ans et plus"] == 5
    assert p["rouge"].tolist() == pytest.approx([2 * 28.35, 4 * 28.35])     # deux jours, puis un seul
    assert p["poids"][0] == pytest.approx(7000 / len(config.CYCLES))
