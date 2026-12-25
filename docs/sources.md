# Provenance des données

Collecte de référence : 24 décembre 2026. `data/processed/manifeste.json` donne, pour chaque fichier, l'adresse, la taille et l'empreinte SHA-256.

| Source | Contenu | Conditions |
| --- | --- | --- |
| [Our World in Data](https://ourworldindata.org/diet-compositions), d'après la [FAO](https://www.fao.org/faostat/) | calories par famille d'aliments et viande par type, 1961-2024 | CC BY |
| [USDA FoodData Central](https://fdc.nal.usda.gov/), SR Legacy (avril 2018) | composition de 7 793 aliments | domaine public |
| [USDA SR11](https://www.ars.usda.gov/) (1997) | même base, édition ancienne | domaine public |
| [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) 2005-2018 (CDC) | enquête de santé et rappels alimentaires | domaine public ; toute tentative d'identification est interdite |
| [Registre des décès lié](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm) (NCHS, 2019) | décès et cause | domaine public ; dates légèrement perturbées par le NCHS |
| [FPED](https://www.ars.usda.gov/) (USDA) | plats convertis en équivalents alimentaires | domaine public |
| [Google Books Ngram](https://books.google.com/ngrams/info) | fréquence des expressions, 1900-2022 | CC BY 3.0 |
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) (NCBI) | comptes annuels d'articles ; résumés pour vérifier les citations | résumés non redistribués |

## Pièges rencontrés

* **FPED est publié en `.exe`**, des archives 7z auto-extractibles. Ils ne sont jamais exécutés : on lit l'archive à partir de la *dernière* signature 7z, la première étant dans le code du programme.
* **Mil et sorgho** manquent à la source agrégée pour 26 pays.
* **SR11** : la vitamine A et les folates n'ont pas les mêmes unités qu'en 2018.
* **`WTDRD1`** doit être divisé par le nombre de cycles combinés, sinon la population est multipliée par sept.
* **PubMed** limite le débit : la collecte est lente et reprend où elle s'est arrêtée.

## Études citées

| Étude | PMID | Objet |
| --- | --- | --- |
| Schwingshackl 2017 | [28446499](https://pubmed.ncbi.nlm.nih.gov/28446499/) | groupes d'aliments et mortalité, méta-analyse |
| Pan 2012 | [22412075](https://pubmed.ncbi.nlm.nih.gov/22412075/) | viande rouge et mortalité, cohortes de Harvard |
| Li 2024 | [39174161](https://pubmed.ncbi.nlm.nih.gov/39174161/) | viande et diabète, 31 cohortes |
| Vieira 2017 | [28407090](https://pubmed.ncbi.nlm.nih.gov/28407090/) | alimentation et cancer colorectal |
| de Souza 2015 | [26268692](https://pubmed.ncbi.nlm.nih.gov/26268692/) | graisses saturées, méta-analyse de cohortes |
| Siri-Tarino 2010 | [20071648](https://pubmed.ncbi.nlm.nih.gov/20071648/) | graisses saturées, méta-analyse de cohortes |
| Hooper 2020 (Cochrane) | [32827219](https://pubmed.ncbi.nlm.nih.gov/32827219/) | réduire les saturées, essais |
| Ramsden 2016 | [27071971](https://pubmed.ncbi.nlm.nih.gov/27071971/) | essai du Minnesota réanalysé |
| Sacks 2017 (AHA) | [28620111](https://pubmed.ncbi.nlm.nih.gov/28620111/) | avis de l'American Heart Association |
| Mensink 2003 | [12716665](https://pubmed.ncbi.nlm.nih.gov/12716665/) | graisses et cholestérol, 60 essais contrôlés |
| Guasch-Ferré 2019 | [30958719](https://pubmed.ncbi.nlm.nih.gov/30958719/) | viande rouge et lipides sanguins, essais |
| Lescinsky 2022 | [36216940](https://pubmed.ncbi.nlm.nih.gov/36216940/) | force des preuves sur la viande rouge |
| Johnston 2019, Zeraatkar 2019 | [31569235](https://pubmed.ncbi.nlm.nih.gov/31569235/), [31569213](https://pubmed.ncbi.nlm.nih.gov/31569213/) | NutriRECS |
| Tong 2019 | [31484644](https://pubmed.ncbi.nlm.nih.gov/31484644/) | végétariens, infarctus et AVC |
| Haider 2018 | [27880062](https://pubmed.ncbi.nlm.nih.gov/27880062/) | ferritine des végétariens |
| Hall 2019 | [31105044](https://pubmed.ncbi.nlm.nih.gov/31105044/) | essai sur les ultra-transformés |
| Davis 2004, Mayer 2022 | [15637215](https://pubmed.ncbi.nlm.nih.gov/15637215/), [34651542](https://pubmed.ncbi.nlm.nih.gov/34651542/) | teneurs historiques des légumes |
| Fan 2008, Loladze 2014 | [19013359](https://pubmed.ncbi.nlm.nih.gov/19013359/), [24867639](https://pubmed.ncbi.nlm.nih.gov/24867639/) | minéraux du blé ; effet du CO₂ |
| Kearns 2016 | [27617709](https://pubmed.ncbi.nlm.nih.gov/27617709/) | financement par l'industrie du sucre |
| Oppenheimer 2014 | [24228658](https://pubmed.ncbi.nlm.nih.gov/24228658/) | les objectifs alimentaires de 1977 |
| Kromhout 1999 | [10478272](https://pubmed.ncbi.nlm.nih.gov/10478272/) | étude des sept pays |

## Repères de la chronologie

| Année | Événement | Source |
| --- | --- | --- |
| 1955 | infarctus d'Eisenhower | [American Heart Association](https://www.heart.org/en/news/2024/02/15/the-presidential-heart-attack-that-changed-america) |
| 1957 | critique de Keys par Yerushalmy et Hilleboe | [PubMed](https://pubmed.ncbi.nlm.nih.gov/13441073/) |
| 1961 | l'AHA déconseille les saturées | [PMC9794145](https://pmc.ncbi.nlm.nih.gov/articles/PMC9794145/) |
| 1967 | revue financée par l'industrie du sucre | [Kearns 2016](https://pubmed.ncbi.nlm.nih.gov/27617709/) |
| 1977 | objectifs alimentaires du Sénat, deux éditions | [Oppenheimer 2014](https://pubmed.ncbi.nlm.nih.gov/24228658/) |
| 2010 | méta-analyse sans lien entre saturées et cœur | [Siri-Tarino 2010](https://pubmed.ncbi.nlm.nih.gov/20071648/) |
| 2015 | classement du CIRC | [communiqué](https://www.iarc.who.int/wp-content/uploads/2018/07/pr240_E.pdf) |
| 2019 | NutriRECS | [PubMed](https://pubmed.ncbi.nlm.nih.gov/31569235/) |
| 2026 | recommandations américaines 2025-2030 | [analyse de Harvard](https://nutritionsource.hsph.harvard.edu/2026/01/09/dietary-guidelines-for-americans-2025-2030-progress-on-added-sugar-protein-hype-saturated-fat-contradictions/) |

## Sources propres à l'article

| Source | Usage |
| --- | --- |
| NHANES 1999-2004, `wwwn.cdc.gov` | aliments déclarés, tabac, alcool, activité ; première réplication |
| NHANES III (1988-1994), `adult.dat` et `exam.dat` | fréquences de consommation ; seconde réplication. Énergie et nutriments vides dans le fichier public |
| Décès liés, `ftp.cdc.gov` | suivi jusqu'au 31 décembre 2019. **Causes détaillées absentes en 2015-2018** |
| FPED 2005-2006, `ars.usda.gov` | équivalents par aliment, appliqués à 1999-2004 |
| PubMed (E-utilities) | `article/references.bib`, écrit et vérifié par `article/references.py` |
