# L'assiette au fil du temps

[![tests](https://github.com/nicolleremanto/assiette-au-fil-du-temps/actions/workflows/tests.yml/badge.svg)](https://github.com/nicolleremanto/assiette-au-fil-du-temps/actions/workflows/tests.yml)

Ce que nous mangeons a changé, mais pas toujours comme on le raconte. Ce projet confronte aux données quatre idées répandues : les
aliments modernes seraient vides, la viande rouge tuerait, les graisses animales auraient disparu de nos assiettes, et le discours
de santé expliquerait le tout.

Le rapport complet est le notebook [`notebooks/rapport.ipynb`](notebooks/rapport.ipynb). Ce README en donne la version courte, lisible
sans connaissance en nutrition ni en statistiques. **Rien ici n'est un conseil médical.**

> **Erratum du 25 décembre 2026.** La version publiée la veille annonçait un risque cardiovasculaire de 1,20 [1,00 ; 1,45] pour 100 g de viande rouge par jour. **Ce chiffre
> était faux.** Le fichier public des décès ne détaille plus les causes après le cycle 2013-2014 : accidents, AVC et maladies respiratoires y sont fondus dans « autres causes ». Nous
> comptions donc zéro AVC et zéro accident chez les participants de 2015-2018, au lieu de les écarter. Corrigé, le risque cardiovasculaire est de **1,13 [0,93 ; 1,37]** ; celui des accidents
> reste à 1,42 [1,07 ; 1,88]. L'exclusion des deux premières années de suivi était aussi mal codée, et la puissance surestimée. La conclusion ne change pas (l'enquête ne peut pas
> trancher), mais l'indice cardiovasculaire est plus faible qu'annoncé. Un contrôle bloquant et des tests empêchent désormais cette erreur. Détail dans le [journal](docs/journal.md).

> **Suite, le même jour : l'alerte des accidents n'est pas confirmée, ni écartée.** Refaite sur deux autres échantillons, selon un [protocole](docs/protocole.md) écrit avant, l'association entre viande rouge et morts par accident n'est pas retrouvée
> (p = 0,82). Mais ce test n'avait que 47 % de chances de la voir si elle était réelle : hasard et mode de vie mal corrigé restent tous deux possibles. La conclusion, elle, tient : l'enquête ne peut pas trancher. C'est l'objet d'un
> [article](#larticle-et-sa-réplication).

## Sommaire

1. [En bref](#en-bref)
2. [Les questions et leur difficulté](#les-questions-et-leur-difficulté)
3. [La démarche](#la-démarche)
4. [Les données](#les-données)
5. [Les résultats en neuf points](#les-résultats-en-neuf-points)
6. [L'article et sa réplication](#larticle-et-sa-réplication)
7. [Glossaire](#glossaire)
8. [Reproduire](#reproduire)
9. [Organisation du dépôt](#organisation-du-dépôt)
10. [Limites](#limites)

## En bref

**Le régime a beaucoup changé, surtout par les huiles. Les aliments transformés sont environ 30 % moins riches par calorie que les bruts de la même famille. Sur la viande rouge, nos
données ne peuvent pas trancher, et nous montrons pourquoi** ; les grandes études publiées suggèrent un risque faible pour la viande rouge, plus net pour la
charcuterie.

| Question | Ce que l'analyse montre | Ce qu'elle ne montre pas |
| --- | --- | --- |
| Le régime a-t-il changé ? | Les huiles végétales passent de 6 à 12 % des calories en France depuis 1961. La viande rouge a reculé d'un quart depuis 1980, la volaille a pris le relais | Ce que les gens avalent vraiment : on mesure la nourriture disponible |
| Le transformé est-il plus pauvre ? | Oui : −31 % de micronutriments par calorie à famille égale, −52 % de vitamine C en médiane pour une mise en conserve | Que l'ultra-transformé est pire que le transformé : sur ce critère, ils se valent |
| Les légumes se sont-ils vidés ? | Pas d'effondrement entre 1997 et 2018 | L'évolution depuis 1950 : la base ne remonte pas assez loin |
| Moins de viande rouge, meilleure santé ? | Aucun lien visible avec la mortalité totale : 1,02 [0,93 ; 1,11] pour 100 g par jour | Que la viande est sans danger : un effet de +10 % n'aurait été vu que dans 5 % des cas |
| Et pour le cœur ? | Rien de net : 1,13 [0,93 ; 1,37] pour le cœur et les AVC, 1,21 [0,99 ; 1,49] pour le cœur seul | Que c'est la viande, ni que ce n'est pas elle : sur 1999-2014, l'estimation est aussi forte pour les accidents (1,22 [0,97 ; 1,53]) que pour le cœur (1,11 [0,98 ; 1,27]) |
| Pourquoi la diabolisation ? | Une peur, une hypothèse devenue consigne, des intérêts industriels. Le bœuf reculait avant que les livres n'en parlent autant | Ce qui a causé le recul : prix, goûts et santé ne sont pas séparés |

## Les questions et leur difficulté

**« Moins riches » par rapport à quoi ?** Par gramme, un biscuit bat une laitue : il contient moins d'eau. Par calorie, c'est l'inverse. Et comparer des
légumes à des gâteaux ne dit rien de la transformation. Il faut comparer à famille égale, puis le même aliment avant et après.

**Les mangeurs de viande ne sont pas des gens comme les autres.** Aux États-Unis, ils fument plus et sont moins diplômés. S'ils meurent plus tôt, est-ce le steak
ou le reste ?

**On sait mal ce que les gens mangent.** L'enquête connaît un ou deux jours de menus par personne. Ne rien trouver peut vouloir dire qu'il n'y a rien, ou
qu'on n'y voit rien.

**L'histoire se raconte trop bien.** Deux courbes qui montent et descendent sur cinquante ans se ressemblent toujours.

## La démarche

1. **Décrire** soixante ans de disponibilités alimentaires en France, aux États-Unis et dans le monde.
2. **Mesurer** la densité en 16 micronutriments de 5 635 aliments, à famille égale, puis sur 26 paires avant/après, puis entre deux éditions de la même base.
3. **Suivre** 34 343 adultes jusqu'à leur décès éventuel, avec trois épreuves qui peuvent disqualifier le résultat :
   * un *témoin positif* : le modèle retrouve-t-il que le tabac tue ?
   * un *témoin négatif* : la viande « prédit »-elle des morts par accident, ce qu'on n'attend guère ?
   * une *injection* : si l'on ajoute un effet connu, le modèle le retrouve-t-il ?
4. **Confronter** aux études publiées, dont chaque chiffre est vérifié mot pour mot dans PubMed.
5. **Dater** le discours, et le soumettre à des mots témoins comme « parking » ou « jogging ».

Le détail est dans [`docs/methode.md`](docs/methode.md).

## Les données

| Source | Contenu | Volume |
| --- | --- | --- |
| [FAO via Our World in Data](https://ourworldindata.org/diet-compositions) | calories et viande par personne, 1961-2024 | 327 330 lignes |
| [USDA](https://fdc.nal.usda.gov/) | composition des aliments, éditions 1997 et 2018 | 7 793 aliments |
| [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) et [registre des décès](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm) (CDC) | alimentation, mode de vie, décès jusqu'en 2019 | 70 190 personnes, dont 34 343 retenues |
| [Google Books](https://books.google.com/ngrams), [PubMed](https://pubmed.ncbi.nlm.nih.gov/) | fréquence des expressions, nombre d'articles | 1900-2022, 1965-2024 |

**Le piège des valeurs recopiées.** Entre les éditions 1997 et 2018, les trois quarts des teneurs sont identiques. Comparer les tables entières « prouverait » que rien n'a changé.
L'analyse porte sur les autres.

**Contrôles.** Vingt et un contrôles, aucun échec, deux alertes. L'une concerne nos résultats : pour le **monde** en 1961-1963, la somme par aliment est 7,4 % sous le total officiel, ce qui grossit un peu les parts de départ.
L'autre concerne 26 pays non étudiés ici, dont les céréales locales manquent à la source. Ils sont dans
[`controles_qualite.csv`](data/processed/controles_qualite.csv), et chacun est testé sur une anomalie fabriquée.

## Les résultats en neuf points

### 1. La révolution, ce sont les huiles

![Part de chaque famille d'aliments dans les calories, 1961-1963 et 2022-2024](reports/figures/01_regime.png)

**Comment lire.** Point gris : début des années 1960. Point bleu : aujourd'hui.

**Ce qu'on en conclut.** Les huiles végétales ont presque doublé leur part partout. La viande rouge a perdu un quart de la sienne en France et aux États-Unis. Surprise : en France, la
part des graisses animales (beurre, crème, saindoux) a *augmenté*, de 6,4 à 9,4 %.

**Limites.** Nourriture disponible, gaspillage compris. Pour le monde, il manque 7 % des calories en 1961-1963 : la part de départ des huiles est donc plutôt surestimée, et leur hausse sous-estimée.

### 2. Moins de viande rouge, pas moins de viande

![Viande rouge et volaille par personne depuis 1961](reports/figures/02_viandes.png)

**Ce qu'on en conclut.** En France, la viande rouge passe de 74 kg par personne en 1980 à 55 kg en 2024, son niveau de 1961. La volaille a presque triplé. Dans le monde, la
viande rouge continue d'augmenter.

**Limites.** Poids de carcasse, os compris : le poids mangé est bien plus faible.

### 3. Les aliments transformés sont moins riches, par calorie

![Densité en micronutriments selon le degré de transformation](reports/figures/03_densite_familles.png)

**Comment lire.** Pour 100 kcal, quelle part des besoins quotidiens l'aliment couvre-t-il, en moyenne sur 16 vitamines et minéraux ?

**Ce qu'on en conclut.** À famille égale, −31 % [−37 ; −25] pour le transformé et −31 % [−38 ; −24] pour l'ultra-transformé. Sur les minéraux que l'industrie n'ajoute presque jamais,
l'ultra-transformé descend à −42 %. Le résultat garde son signe dans neuf façons de mesurer.

![Vingt-six aliments avant et après transformation](reports/figures/04_paires.png)

Sur le même aliment, la densité baisse 21 fois sur 26. Enrichir la farine blanche lui rend sa densité apparente, mais seulement pour ce qu'on y ajoute.

![Perte médiane par nutriment](reports/figures/05_pertes.png)

La vitamine C perd 72 % toutes transformations confondues, 52 % pour les seules conserves.

**Limites.** Pour 100 g, l'écart de l'ultra-transformé n'est plus que de −13 % : ces aliments sont surtout trop caloriques. Le degré de transformation est
déduit du libellé, faute de liste d'ingrédients : 2 erreurs sur 75 aliments relus à la main, soit 3 % [0 ; 9]. Aliments américains.

### 4. Les légumes d'aujourd'hui ne sont pas vides

![Variation des teneurs entre 1997 et 2018](reports/figures/06_evolution_teneurs.png)

**Comment lire.** À gauche de zéro, la teneur a baissé. En gris, on ne peut pas exclure que rien n'ait changé.

**Ce qu'on en conclut.** Rapportées à la matière sèche, deux baisses nettes (vitamine B1, potassium), deux hausses (zinc, protéines), le reste compatible avec la stabilité. Sur 50 à 80 ans, d'autres travaux trouvent des
baisses de [6 à 38 %](https://pubmed.ncbi.nlm.nih.gov/15637215/), ou de [moitié pour le fer](https://pubmed.ncbi.nlm.nih.gov/34651542/) au Royaume-Uni. Sérieux, mais loin du « il faut vingt pommes pour en faire une ».

**Limites.** Vingt ans seulement, et les méthodes de dosage ont changé.

### 5. Viande rouge et mortalité : pas de lien visible...

![Risque associé à la viande rouge et à la charcuterie selon les ajustements](reports/figures/08_ajustements.png)

**Comment lire.** À 1, aucun lien. À 1,20, 20 % de décès en plus. De haut en bas, on tient compte de davantage de différences entre les personnes.

**Ce qu'on en conclut.** Rien de net, ni sur la mortalité totale, ni sur les décès cardiovasculaires : 1,13 [0,93 ; 1,37], sur les cycles 2005-2014, les seuls où les AVC sont codés. De plus, la viande rouge vient avec un mode de vie :

![Mode de vie selon la viande rouge consommée](reports/figures/07_profil.png)

### 6. ...mais l'enquête ne peut pas trancher

![Le même modèle pour chaque cause de décès, dont les accidents](reports/figures/09_temoins.png)

**Ce qu'on en conclut.** Le tabac double la mortalité : le modèle fonctionne. Mais la viande rouge « prédit » aussi les **morts par accident** (1,42 [1,07 ; 1,88]). Aucun
mécanisme direct évident ne l'explique. Soit c'est le hasard (103 décès), soit le modèle capte un mode de vie qu'on n'a pas su mesurer : travail physique, vie rurale, alcool. Dans les deux cas, on ne peut pas
lire comme un effet de la viande les associations, plus faibles, trouvées pour le cœur : 1,21 [0,99 ; 1,49] pour le cœur seul, sur tous les cycles.

**Depuis, nous avons vérifié.** Deux autres échantillons ne confirment pas ce lien avec les accidents. Ils ne l'excluent pas non plus : l'un d'eux donne 1,16 [0,85 ; 1,58], compatible avec l'absence de lien comme avec le chiffre d'origine (voir [l'article](#larticle-et-sa-réplication)).

![Effet retrouvé par le modèle quand on introduit un effet connu](reports/figures/10_injection.png)

Et l'absence de lien ne rassure pas davantage : avec deux jours de menus, un effet réel de +10 % ne serait détecté que dans 5 % des cas, à peine plus que le hasard. Pour l'être quatre fois sur cinq, il devrait plus que doubler le risque (2,1).

### 7. Ce que disent les études mieux armées

![Résultats publiés sur la viande et les graisses saturées](reports/figures/11_etudes_publiees.png)

**Ce qu'on en conclut.** Lien faible et répété : [+10 % de mortalité pour 100 g de viande rouge par jour, +23 % pour 50 g de charcuterie](https://pubmed.ncbi.nlm.nih.gov/28446499/). Réduire les saturées a diminué les accidents
cardiovasculaires de [17 % dans les essais](https://pubmed.ncbi.nlm.nih.gov/32827219/), avec peu ou pas d'effet sur la mortalité. Les experts en tirent des conseils opposés : [l'American Heart Association](https://pubmed.ncbi.nlm.nih.gov/28620111/) recommande de remplacer les saturées,
[NutriRECS](https://pubmed.ncbi.nlm.nih.gov/31569235/) de ne rien changer à la viande rouge.

**Limites.** Études choisies pour représenter le débat, pas une revue systématique. Les cohortes partagent le défaut mis en évidence au point 6.

### 8. Réduire, oui, mais remplacer par quoi ?

![Effet sur les apports d'une division par deux de la viande rouge](reports/figures/12_echange.png)

**Comment lire.** Vert : moins de femmes concernées par le problème. Orange : davantage.

**Ce qu'on en conclut.** Diviser par deux la viande rouge réduit un peu l'excès de graisses saturées et augmente un peu le nombre de femmes sous le besoin en zinc et en vitamine B12. Le poisson évite la perte de B12,
les légumineuses celle de fer. L'ampleur dépend des aliments choisis : ici du bœuf haché à 20 % de gras et du saumon sauvage. Avec du bœuf à 5 % et du cabillaud, le gain sur les
saturées tombe de 5,4 à 2,7 points et la B12 baisse aussi avec le poisson. Le bilan dépend du remplaçant plus que de la viande retirée.

**Limites.** Le fer végétal s'absorbe moins bien, ce que le calcul ignore.

### 9. Comment la viande rouge est devenue suspecte

![Repères du débat, fréquence dans les livres et bœuf disponible](reports/figures/13_discours.png)

**Ce qu'on en conclut.** Une peur (l'infarctus d'Eisenhower, 1955), l'hypothèse d'Ancel Keys, contestée puis devenue consigne ([American Heart Association](https://pmc.ncbi.nlm.nih.gov/articles/PMC9794145/), 1961), une revue [financée en secret par l'industrie du sucre](https://pubmed.ncbi.nlm.nih.gov/27617709/) (1967), une politique
publique ([Sénat américain](https://pubmed.ncbi.nlm.nih.gov/24228658/), 1977), adoucie dans sa seconde édition. Ce recul doit aux éleveurs, mais d'abord, selon l'historien Gerald Oppenheimer, à l'absence de consensus scientifique. La viande elle-même devient la cible avec le cancer :
[classement du CIRC](https://www.iarc.who.int/wp-content/uploads/2018/07/pr240_E.pdf), 2015.

Le discours a-t-il fait baisser le bœuf ? La corrélation avec « saturated fat » est forte (−0,80). Celle du mot « parking » l'est davantage (−0,88) :

![Corrélation entre la fréquence de mots et la consommation de bœuf](reports/figures/14_correlations.png)

Une expression fait mieux que « parking » : « eat red meat » (−0,91), aussi la seule du thème dont les variations annuelles suivent celles du bœuf (−0,33). Sur seize mots testés, le hasard en produit facilement une
(probabilité corrigée : 0,19). Un indice, pas une preuve.

Le bœuf culmine en 1976 aux États-Unis, l'expression « saturated fat » en 2010. Côté recherche, le vocabulaire du risque domine les articles sur la viande rouge, mais le poisson a fini
par le rejoindre. Depuis le début des années 1980, le cancer y pèse plus que le cœur, avec un maximum vers 2000 :

![Articles de PubMed sur la viande rouge et les graisses saturées](reports/figures/15_cadrage.png)

**Limites.** Neuf dates choisies par nous. Un récit sourcé, pas une démonstration.

## L'article et sa réplication

Une seule question : dans cette enquête, le lien entre viande rouge et mort cardiovasculaire **se distingue-t-il** de celui observé avec les accidents, que la viande ne devrait pas provoquer ?

Pour y répondre honnêtement, nous avons publié le [protocole](docs/protocole.md), règle de décision comprise, avant tout calcul d'association dans deux autres échantillons : NHANES 1999-2004 et NHANES III (1988-1994). Nous en connaissions déjà le nombre de décès par cause, les noms de variables et la part des aliments reconnus.

![Viande rouge, cœur et accidents dans chaque échantillon (figure de l'article, en anglais)](article/figures/figure1_samples.png)

**Comment lire.** Orange : cœur et AVC. Bleu : accidents. Vert : le rapport des deux. À 1, la viande est liée autant à l'un qu'à l'autre.

| | Cœur et AVC | Accidents | Rapport des deux |
| --- | ---: | ---: | ---: |
| 1999-2014 réunis, 37 105 adultes | 1,11 [0,98 ; 1,27] | 1,22 [0,97 ; 1,53] | 0,91 [0,70 ; 1,19] |
| Réplication 1999-2004 | 1,08 [0,91 ; 1,29] | 1,16 [0,85 ; 1,58] | 0,94 [0,66 ; 1,32] |
| Réplication NHANES III (par fois et par jour) | 0,93 [0,82 ; 1,05] | 0,88 [0,46 ; 1,68] | 1,05 [0,54 ; 2,04] |

**Ce qu'on en conclut.** Le résultat est *non informatif*, au sens fixé d'avance : les deux liens ne sont ni distincts, ni équivalents. À caractéristiques égales, l'habitude n'explique que 8 % de ce qu'une personne déclare un
jour donné, 15 % avec deux jours. Une fois cette erreur corrigée, le rapport va de 0,02 à 6,67 : autant dire qu'on ne sait pas. L'alerte des accidents n'est pas confirmée, mais la réplication manquait de puissance (47 %).

**Ce qui nuance.** L'estimation pour le cœur dépasse 1 dans les 144 façons défendables de faire l'analyse, et l'intervalle exclut 1 pour le cœur seul jusqu'en 2018 (1,16 [1,01 ; 1,33]). Mais l'estimation pour les accidents est en médiane aussi forte (1,14
contre 1,15).

Le manuscrit, en anglais, est dans [`article/manuscript.md`](article/manuscript.md), avec son [supplément](article/supplement.md). Il n'a pas été relu par des pairs. Chacun de ses chiffres vient d'un fichier de résultats, contrôlé par
[`verifier_chiffres.py`](article/verifier_chiffres.py).

## Glossaire

| Terme | En clair |
| --- | --- |
| **Micronutriments** | Vitamines et minéraux : indispensables, sans apporter de calories. |
| **Densité en micronutriments** | Part des besoins quotidiens couverte par 100 kcal d'un aliment, en moyenne sur 16 nutriments. |
| **Ultra-transformé** | Produit industriel fait surtout d'ingrédients qu'on n'a pas en cuisine. Ici déduit du nom de l'aliment. |
| **Rapport de risque** | 1 : même risque de mourir au même âge. 1,20 : 20 % de plus. |
| **[0,93 ; 1,11]** | Intervalle à 95 % : les valeurs compatibles avec les données. S'il contient 1, on ne peut pas exclure l'absence de lien. |
| **Confusion** | Deux choses vont ensemble à cause d'une troisième. |
| **Témoin négatif** | Question dont on connaît la réponse (« aucun lien »). Si le modèle en trouve un, on se méfie du reste. |
| **Cohorte / essai** | La cohorte observe des gens qui ont choisi leur régime ; l'essai le tire au sort. |

## Reproduire

```bash
git clone https://github.com/nicolleremanto/assiette-au-fil-du-temps.git
cd assiette-au-fil-du-temps
pip install -r requirements.txt
```

Ouvrir `notebooks/rapport.ipynb` et faire **Run All** (Python 3.11 ou plus récent, environ une minute). Les tables nécessaires, environ 11 Mo, sont dans le dépôt.

Pour tout reconstruire depuis les sources (environ 350 Mo) :

```bash
make pipeline
```

Le téléchargement dépend du débit des serveurs publics et reprend où il s'est arrêté ; le calcul prend environ cinq minutes, surtout pour les simulations de puissance. Autres cibles : `make rapide` (depuis les tables versionnées), `make tests`, `make qualite`, `make figures`,
`make rapport`, `make article` (figures, tables et manuscrit depuis les résultats versionnés ; demande pandoc) et `make etude` (toutes les analyses de l'article, environ 30 minutes). À chaque poussée, GitHub Actions lance les tests et exécute le notebook sur un clone neuf.

## Organisation du dépôt

```
src/assiette/
├── config.py        sources, familles, paramètres et leurs raisons
├── collect.py       téléchargement idempotent et manifeste
├── parse.py         formats d'origine → tables
├── features.py      densité, degré de transformation, population d'étude
├── cox.py           modèle de survie pondéré, avec plan de sondage
├── analyse.py       les quatre questions
├── litterature.py   études citées, extraits et vérification
├── robustesse.py    variantes et injection d'effets connus
├── quality.py       vingt et un contrôles de qualité
├── viz.py           quinze figures
├── etude_donnees.py   article : NHANES 1999-2018 et NHANES III
├── etude_modele.py    article : imputation, calibration, contraste entre causes
├── etude.py           article : analyses du protocole (python -m assiette.etude)
├── etude_figures.py   article : figures et tableaux en anglais
└── pipeline.py      orchestration (python -m assiette.pipeline)

notebooks/rapport.ipynb   le rapport
article/                  manuscrit et supplément (anglais), résultats, références, contrôles
docs/                     protocole, méthode, sources, journal des décisions
data/processed/           tables légères versionnées
reports/                  figures et resultats.json
tests/                    tests sur données fabriquées
```

## Limites

Par ordre de gravité :

1. **La question de santé reste ouverte.** Notre enquête ne sépare pas le cœur des accidents et ne verrait pas un effet modéré.
2. **Un ou deux jours de menus par personne**, déclarés de mémoire. L'âge est plafonné à 80 ans dans l'enquête, or un tiers des décès surviennent au-delà ; sans ces personnes, les conclusions tiennent (1,04 [0,94 ; 1,15]).
3. **Des Américains et des aliments américains** pour tout ce qui concerne la santé et les micronutriments. La France n'est étudiée que pour le régime.
4. **Disponible n'est pas mangé** dans les données de la FAO, et le total mondial de 1961-1963 est incomplet de 7 %.
5. **La transformation est lue dans le nom de l'aliment**, pas dans ses ingrédients.
6. **Les études publiées sont une sélection**, et la chronologie un récit.
