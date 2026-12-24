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
médian est de 1,8 % pour les lieux étudiés. Il atteint 7,4 % pour le monde en 1962, et dépasse 10 % dans 26 pays où des céréales locales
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

1. **Valeurs recopiées.** Environ 75 % sont identiques à 2 % près. Les garder diluerait tout changement ; l'analyse porte sur les autres. Le revers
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

### Le modèle

Modèle de Cox dont l'échelle de temps est l'**âge**, avec entrée différée : à chaque âge, on compare ceux qui meurent à ceux du même âge encore suivis. Il est écrit dans
`cox.py` parce que les bibliothèques courantes ne combinent pas entrée différée, poids de sondage et variance de plan (strates et grappes). Il est vérifié
contre `statsmodels` à 10⁻⁶ près dans le cas simple, et sur données fabriquées pour les poids et les grappes.

Ajustements, par blocs : sexe et énergie ; origine, études, revenu ; tabac, alcool, activité ; fruits, légumes, céréales complètes, noix, sucres ajoutés ; et enfin
corpulence et maladies. **Le modèle principal s'arrête avant ce dernier bloc** : si la viande agissait en faisant grossir, corriger de la corpulence effacerait l'effet cherché.

### Trois épreuves pour le modèle

**Témoin positif.** Le tabac doit tuer : 2,05 [1,81 ; 2,33], et 13,9 pour les maladies respiratoires. Ce contrôle est bloquant.

**Témoin négatif.** Les accidents ne devraient pas dépendre de la viande. Or : 1,42 [1,08 ; 1,87], sur 103 décès. Deux lectures, hasard ou confusion résiduelle, et la même
conséquence : on ne peut pas présenter un rapport de 1,20 pour le cœur comme causal. Le témoin a été choisi avant de voir ce résultat, et il est rapporté parce qu'il gêne.

**Puissance.** La part λ de signal dans la moyenne de deux rappels se déduit de leur corrélation : 0,22 pour la viande rouge. Un effet réel β apparaît à peu près
comme λβ. Le plus petit effet réel détectable quatre fois sur cinq est donc 1,77 par 100 g/j. La simulation d'injection le confirme sans formule : un effet réel de 1,10
ressort dans 15 % des simulations sur 40, un effet nul dans 5 %.

La simulation est optimiste : elle suppose l'erreur aléatoire et ne contient aucune confusion.

### Les graisses saturées

Même modèle, avec la part d'énergie en saturées par tranches de cinq points. Le cholestérol sert de contrôle de sens : le lien attendu est retrouvé (+2,3 mg/dL, erreur-type 0,6), plus faible que
dans les essais en milieu contrôlé, comme le veut l'atténuation. Les personnes sous hypolipémiants sont retirées de ce calcul.

### Le remplacement simulé

Femmes de 20 à 50 ans : la moitié de la viande rouge est retirée et remplacée gramme pour gramme (18 g par jour en moyenne, les menus d'une journée étant souvent sans viande rouge). Compositions
de SR Legacy. « Sous le besoin » compare la moyenne de un ou deux jours au besoin moyen estimé des National Academies ; ces jours varient plus que l'habitude, donc
les niveaux sont surestimés. Le besoin en fer suppose un régime mixte ; il serait plus élevé avec du fer végétal.

## 4. Les études publiées

Les chiffres de `litterature.RISQUES` ont été recopiés à la main, puis **vérifiés par programme** : chaque extrait doit se trouver mot pour mot dans le résumé PubMed de la bonne étude (29 sur 29),
et un test vérifie que le chiffre recopié est bien celui de l'extrait. Les résumés appartiennent aux éditeurs et ne sont pas redistribués ; seul le résultat du contrôle l'est.

Ce n'est **pas** une revue systématique. Les études ont été choisies pour représenter les positions en présence, y compris contradictoires.

## 5. Le discours

**Livres.** Fréquences annuelles de Google Books, lissées sur cinq ans. Le corpus surreprésente l'édition savante et change de composition dans le temps.

**Mots témoins.** Dix mots sans rapport avec l'alimentation, fixés avant de regarder leurs courbes. Trois sont plus corrélés à la baisse du bœuf que « saturated fat ». C'est l'argument central contre
toute lecture causale de ces courbes.

**PubMed.** Part des articles sur la viande rouge dont le titre ou le résumé contient risque, cancer, mortalité ou maladie. « fish consumption » sert de comparaison : sans elle, on prendrait
l'évolution générale du vocabulaire médical pour un acharnement contre la viande.

## 6. Ce que cette étude ne permet pas de dire

* Qu'une personne devrait manger plus ou moins de viande rouge.
* Que la viande rouge est sans danger : l'enquête ne verrait pas un effet modéré.
* Que la viande rouge cause des maladies cardiovasculaires : le témoin négatif l'interdit.
* Que les aliments français ont les mêmes teneurs que les aliments américains.
* Qui a « causé » le recul du bœuf : prix, goûts, santé et volaille ne sont pas séparés.
