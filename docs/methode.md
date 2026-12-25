# Méthode, et ce qu'elle ne permet pas de dire

Les décisions dans l'ordre où elles ont été prises, y compris celles qui ont été annulées.

## 1. Le régime

**Disponible n'est pas mangé.** La FAO calcule production + importations − exportations − usages non alimentaires, divisé par la
population. Le gaspillage des ménages est inclus. Les niveaux sont donc trop hauts ; les tendances sont fiables tant que
le gaspillage évolue peu, ce qui n'est pas vérifiable ici. La viande est en poids de carcasse.

**Familles.** Les 25 postes de la source sont regroupés en dix familles (`config.FAMILLES`). `quality.postes_ranges` échoue si
un poste nouveau apparaît, est oublié ou compté deux fois. Les oléagineux sont rangés avec les huiles : ils
servent presque uniquement à en produire. Ranger les graisses animales à part de la viande et du lait est un choix de la FAO ; il
évite de confondre le beurre et le bœuf.

**Fenêtres.** Avant et après sont des moyennes de trois ans (1961-1963, 2022-2024), pour qu'une mauvaise récolte ne fasse pas la conclusion.

**Contrôles.** La somme des calories par aliment doit retrouver le total par macronutriment, publié séparément. L'écart
médian est de 1,8 % pour les lieux étudiés. Il atteint 7,4 % pour le **monde** en 1961-1963, un lieu étudié : les calories manquantes grossissent les parts de départ. Il dépasse 10 % dans 26 pays où des céréales locales
manquent. La FAO a changé de méthode en 2010 : le saut de la viande rouge cette année-là (+0,1 % en France, −3,1 % aux États-Unis) est
du même ordre que les variations ordinaires.

## 2. La densité en micronutriments

densité = moyenne, sur 16 vitamines et minéraux, de min(100 %, teneur pour 100 kcal ÷ apport de référence)

* **Pourquoi par calorie ?** On mange à peu près une quantité fixe de calories. La question utile est : que rapportent-elles ?
  La version « pour 100 g » est donnée à côté parce qu'elle réduit nettement l'écart des ultra-transformés.
* **Pourquoi un plafond ?** Sans lui, 100 kcal de foie couvrent des dizaines de fois la vitamine A et l'aliment paraît
  complet. Le retirer ne change pas la conclusion.
* **Références** : valeurs quotidiennes de la FDA (2016), les mêmes pour tous les aliments ; elles fixent le poids relatif des nutriments.
* **Écartés** : aliments de moins de 10 kcal pour 100 g, ou dont plus de trois teneurs sur seize manquent.
* **Ce que la mesure ignore** : biodisponibilité, fibres, polyphénols, protéines, sel, sucre.

### Classer la transformation

NOVA repose sur la liste des ingrédients, que l'USDA ne donne pas dans SR Legacy. Le classement utilise la catégorie et le libellé
(`features.transformation`). Différences assumées avec NOVA :

| Aliment | NOVA | Ici | Pourquoi |
| --- | --- | --- | --- |
| farine blanche, riz blanc, pâtes | peu transformé | transformé | la question porte justement sur ce que le raffinage retire |
| jus de fruits sans sucre | peu transformé | transformé | on retire la pulpe et les fibres |
| pain industriel, biscuits | ultra-transformé | ultra-transformé | catégorie entière, faute d'ingrédients |

La variante « NOVA » de l'analyse de sensibilité reclasse farine, riz et jus parmi les bruts : l'écart passe de −31 % à −35 %.

**Relecture.** 75 aliments (25 par niveau, tirés au hasard) ont été classés à la main, sans afficher la réponse du programme, puis comparés : 2 erreurs, soit 3 % [0 ; 9] (`relecture_transformation.csv`).
Elles n'ont pas été corrigées, pour que le taux reste honnête. Limites : règles et relecture ont le même auteur, ce n'est pas un second avis ; et le taux vaut pour cet échantillon à parts
égales, pas pour la table entière, dont 56 % des aliments sont peu transformés. Une erreur repérée plus tard (« Dessert topping, semi solid,
frozen », classé peu transformé) montre la sensibilité du calcul : la corriger à elle seule ferait passer les écarts de −31 % à −32 % et −34 %. Lire « environ un tiers », pas « 31 ».

Neuf aliments repères doivent être bien classés (`quality.aliments_repere`). Les premiers essais se trompaient : voir le
[journal](journal.md).

### Comparer à famille égale

Une régression du logarithme de la densité sur le degré de transformation et la famille, une observation par denrée (médiane de ses
variantes). Intervalles par rééchantillonnage des denrées. Un test vérifie que la méthode retrouve un écart de −50 % introduit
dans des données fabriquées, et **ne trouve rien** quand il n'y en a pas, même si les familles sont déséquilibrées.

**Les paires** répondent à l'objection « ce ne sont pas les mêmes matières premières ». Elles ont été choisies à la main d’après la matière première, sans en retirer après coup,
pour couvrir conserve, raffinage, friture et salaison. Ce n'est pas un échantillon.

### Les teneurs d'hier et d'aujourd'hui

Éditions 1997 (SR11) et 2018 (SR Legacy) de la même base, jointes sur le numéro d'aliment. Trois précautions :

1. **Valeurs recopiées.** 78 % sont identiques à 2 % près. Les garder diluerait tout changement ; l'analyse porte sur les autres. Le revers
   est un biais de sélection : une valeur remesurée peut l'avoir été parce qu'elle semblait fausse.
2. **Matière sèche.** Un légume plus aqueux est dilué, pas appauvri.
3. **Méthodes de dosage.** Celles des folates, du fer et du cuivre ont changé. Une partie des écarts vient du laboratoire, sans qu'on sache laquelle.
   Folates, vitamines A et E, sélénium et B12 ne sont pas comparés : unités ou codes différents entre éditions, ou teneurs nulles.

## 3. La viande rouge et la mortalité

### Population et exposition

Sept cycles de NHANES (2005-2018), adultes de 20 ans et plus, hors grossesse, avec un rappel alimentaire fiable et un suivi : 34 343 personnes et 3 756 décès
au 31 décembre 2019. Chaque étape de tri est dans `population.json`.

La viande vient de FPED, qui décompose les plats (lasagnes, hamburgers) en ingrédients. **Viande rouge** : bœuf, porc, agneau, gibier, *non transformés*. **Charcuterie** : toute
viande salée, fumée ou reconstituée, volaille comprise. Les quantités sont pour 2 000 kcal ; les grammes bruts figurent en variante. Légumineuses et noix sont comptées en
équivalents de 28 g de viande, l'unité de l'USDA : l'échange simulé se fait portion pour portion.

**Âge plafonné.** L'enquête code « 80 » toute personne de 80 ans et plus (85 en 2005-2006) : 2 197 personnes, 1 205 décès sur 3 756. À cet âge, le modèle compare donc des gens dont l'écart d'âge réel est inconnu. La variante
« sans les 80 ans et plus » donne 1,04 [0,94 ; 1,15] toutes causes, 1,12 [0,89 ; 1,41] pour le cœur et les AVC, 1,48 [1,12 ; 1,95] pour les accidents.

**Causes de décès.** Le fichier public détaille dix causes jusqu'au cycle 2013-2014, puis trois seulement : cœur, cancer, autres. Les causes détaillées (AVC, donc cardiovasculaire ; respiratoire ;
accidents) s'étudient sur 2005-2014. Mortalité totale, cœur seul et cancer gardent tous les cycles. Une première version ignorait cette rupture : voir l'erratum du [journal](journal.md).

**Réponses manquantes.** Diplôme inconnu : niveau moyen (3 sur 5) ; revenu et corpulence : médiane ; tabac inconnu : non-fumeur. Simple, et légèrement
défavorable à l'ajustement.

### Le modèle

Modèle de Cox dont l'échelle de temps est l'**âge**, avec entrée différée : à chaque âge, on compare ceux qui meurent à ceux du même âge encore suivis. Il est écrit dans
`cox.py` parce que les bibliothèques courantes ne combinent pas entrée différée, poids de sondage et variance de plan (strates et grappes). Il est vérifié
contre `statsmodels` à 10⁻⁶ près dans le cas simple, et sur données fabriquées pour les poids et les grappes.

Ajustements, par blocs : sexe et énergie ; origine, études, revenu ; tabac, alcool, activité ; fruits, légumes, céréales complètes, noix, sucres ajoutés ; et enfin
corpulence et maladies. **Le modèle principal s'arrête avant ce dernier bloc** : si la viande agissait en faisant grossir, corriger de la corpulence effacerait l'effet cherché.

### Trois épreuves pour le modèle

**Témoin positif.** Le tabac doit tuer : 2,05 [1,81 ; 2,33], et 14,4 pour les maladies respiratoires. Ce contrôle est bloquant.

**Mise à jour.** Ce qui suit porte sur 2005-2014 et n'est **pas confirmé** par deux autres échantillons (article, p combiné 0,82). Ce test n'avait que 47 % de puissance pour l'effet d'origine, que l'intervalle de 1999-2004 contient (1,16 [0,85 ; 1,58] ; hétérogénéité p = 0,46). Ni le hasard ni la confusion résiduelle ne sont écartés.

**Témoin négatif.** Les accidents ne devraient pas dépendre de la viande. Or : 1,42 [1,07 ; 1,88], sur 103 décès. Deux lectures, hasard ou confusion résiduelle, et la même
conséquence : cela empêche de lire comme causales les associations plus faibles trouvées pour le cœur (1,13 [0,93 ; 1,37] avec les AVC ; 1,21 [0,99 ; 1,49] pour le cœur seul). Sans pondération, le lien avec les accidents vaut 1,34 [0,98 ; 1,81] : le signal d'alarme est lui-même fragile. Le témoin a été choisi avant de voir ce résultat, et il est rapporté parce qu'il gêne.

**Puissance.** La part λ de signal dans la moyenne de deux rappels se déduit de leur corrélation : 0,22 pour la viande rouge, mais 0,16 à covariables égales, la seule qui compte dans un modèle ajusté.
Un effet réel β apparaît à peu près comme λβ. Le plus petit effet réel détectable quatre fois sur cinq est donc 2,1 par 100 g/j. La simulation d'injection refait l'exercice avec le modèle complet (poids, grappes, covariables), 500 fois par effet : un
effet réel de 1,10 ressort dans 5 % des cas [4 ; 8], un effet nul dans 4 %, un effet de 1,60 dans 42 %.

Elle reste optimiste : erreur supposée aléatoire, aucune confusion.

### Les graisses saturées

Même modèle, avec la part d'énergie en saturées par tranches de cinq points. Le cholestérol sert de contrôle de sens : le lien attendu est retrouvé (+2,3 mg/dL, erreur-type 0,6), plus faible que
dans les essais en milieu contrôlé, comme le veut l'atténuation. Les personnes sous hypolipémiants sont retirées de ce calcul.

### Le remplacement simulé

Femmes de 20 à 50 ans : la moitié de la viande rouge est retirée et remplacée gramme pour gramme (18 g par jour en moyenne, les menus d'une journée étant souvent sans viande rouge). Compositions
de SR Legacy : bœuf haché à 20 % de gras, blanc de poulet, saumon sauvage, lentilles. Avec du bœuf à 5 % de gras et du cabillaud, le recul des saturées passe de 5,4 à 2,7 points et la part sous le besoin en B12
passe à 22,5 % au lieu de 18,4 % avec le poisson. « Sous le besoin » compare la moyenne de un ou deux jours au besoin moyen estimé des National Academies ; ces jours varient plus que l'habitude, donc
les niveaux sont surestimés. Le besoin en fer suppose un régime mixte ; il serait plus élevé avec du fer végétal.

## 4. Les études publiées

Les chiffres de `litterature.RISQUES` ont été recopiés à la main, puis **vérifiés par programme** : chaque extrait doit se trouver mot pour mot dans le résumé PubMed de la bonne étude (30 sur 30),
et un test vérifie que le chiffre recopié est bien celui de l'extrait. Les résumés appartiennent aux éditeurs et ne sont pas redistribués ; seul le résultat du contrôle l'est, avec une empreinte de chaque extrait : sur un clone neuf, un extrait modifié après coup fait échouer le contrôle.

Ce n'est **pas** une revue systématique. Les études ont été choisies pour représenter les positions en présence, y compris contradictoires.

## 5. Le discours

**Livres.** Fréquences annuelles de Google Books, lissées sur cinq ans. Le corpus surreprésente l'édition savante et change de composition dans le temps.

**Mots témoins.** Dix mots sans rapport avec l'alimentation, fixés avant de regarder leurs courbes. Trois sont plus corrélés à la baisse du bœuf que « saturated fat ». C'est l'argument central contre
toute lecture causale de ces courbes. « eat red meat » les dépasse de peu (−0,91) et ses variations annuelles suivent celles du bœuf (−0,33, p = 0,012) ; corrigé des seize mots testés, p = 0,19.

**PubMed.** Part des articles sur la viande rouge dont le titre ou le résumé contient risque, cancer, mortalité ou maladie. « fish consumption » sert de comparaison : sans elle, on prendrait
l'évolution générale du vocabulaire médical pour un acharnement contre la viande. Deux autres parts, cancer et cœur, testent l'idée d'un glissement de l'un à l'autre : elle est fausse, le cancer domine depuis les années 1980.

## 6. Ce que cette étude ne permet pas de dire

* Qu'une personne devrait manger plus ou moins de viande rouge.
* Que la viande rouge est sans danger : l'enquête ne verrait pas un effet modéré.
* Que la viande rouge cause des maladies cardiovasculaires : l'enquête ne la distingue pas du lien avec les accidents.
* Que les aliments français ont les mêmes teneurs que les aliments américains.
* Qui a « causé » le recul du bœuf : prix, goûts, santé et volaille ne sont pas séparés.

## Méthode de l'article

Le [protocole](protocole.md) fixe les choix ; le [supplément](../article/supplement.md) liste les écarts. En bref :

* **Deux causes, un contraste.** Un modèle de Cox par cause, sur les mêmes personnes. L'écart des deux coefficients reçoit son propre intervalle, avec leur covariance, tirée de l'influence de chaque personne sur chaque modèle.
* **Erreur de mesure.** Deux rappels d'une même personne partagent son habitude, pas ses hasards : leur covariance donne la part de signal. L'apport déclaré est remplacé par l'habitude attendue. L'incertitude vient de 500 rééchantillonnages de grappes qui refont tout le calcul.
* **Ce que la correction ne fait pas.** Elle agrandit les deux coefficients et leur écart par des facteurs proches, pas égaux : 7,9, 10,0 et 12,3 (6,2, 7,1 et 7,6 chez ceux qui ont deux rappels). Elle élargit l'intervalle sans guère gagner en puissance. Le protocole (6.5) parlait à tort d'un même facteur.
* **Réponses manquantes.** Vingt jeux complétés, puis combinés par les règles de Rubin.
