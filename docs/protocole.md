# Protocole de l'article : viande rouge, mortalité cardiovasculaire et témoins négatifs

Déposé le 25 décembre 2026, **avant** tout calcul d'association sur les données de réplication (NHANES 1999-2004 et NHANES III). L'horodatage est celui du commit public. Tout écart
sera déclaré dans le manuscrit.

## 1. Question

Dans NHANES, l'association entre viande rouge non transformée et mortalité cardiovasculaire se distingue-t-elle de celle observée avec des causes de décès que la viande ne devrait pas
provoquer, une fois l'erreur de mesure prise en compte ?

## 2. Ce qui a déjà été vu

* **NHANES 2005-2018 : tout.** Associations de la viande rouge avec la mortalité totale (1,02), cardiovasculaire (1,13 [0,93 ; 1,37] sur 2005-2014), cardiaque (1,21 [0,99 ; 1,49]) et accidentelle
  (1,42 [1,07 ; 1,88], 103 décès), douze variantes, part de signal λ (0,16 à covariables égales). Le témoin « accident » avait été choisi avant de voir son résultat, mais **la question ci-dessus a été
  formulée après**. Ces cycles sont donc exploratoires.
* **NHANES 1999-2004 et NHANES III :** nombre de décès par cause (tous âges), noms des variables, part des codes aliments reconnus par la table FPED 2005-2006 (97,6 à 99,1 % des lignes).
  **Aucune association, aucune exposition par cause.** Un article publié (Kappeler 2013, PMID 23486512) ne trouve pas d'association cohérente dans NHANES III ; il n'étudie pas les témoins.

## 3. Hypothèses

* **H1 (principale).** Δ = β(cardiovasculaire) − β(accident) est différent de zéro.
* **H2 (réplication de l'alarme).** L'association viande rouge–accident vue en 2005-2014 se retrouve dans des données neuves.

Aucune direction n'est attendue pour H1. Si la viande n'agit que sur le cœur et que la confusion résiduelle est commune, Δ > 0 ; si tout est confusion commune, Δ = 0.

## 4. Données

| Échantillon | Rôle | Exposition |
| --- | --- | --- |
| NHANES 2005-2014 | exploratoire (déjà vu) | FPED, un ou deux rappels de 24 h |
| NHANES 1999-2004 | **réplication R1** | rappels (un en 1999-2002, un ou deux en 2003-2004), aliments convertis par la table FPED 2005-2006 |
| NHANES III (1988-1994) | **réplication R2**, analysée à part | fréquences mensuelles (bœuf ; porc et jambon) |
| NHANES 1999-2014 réunis | **estimation principale de Δ** | les deux premières lignes |
| NHANES 1999-2018 | sensibilité, cœur seul | idem |

Adultes de 20 ans et plus, hors grossesse déclarée, rappel fiable, 500 à 6 000 kcal, suivi de mortalité disponible (décès jusqu'au 31 décembre 2019). NHANES III : adultes de 20 ans et plus ayant répondu au questionnaire
de fréquence. 2015-2018 est exclu des causes détaillées, qui n'y sont pas codées.

**Dérivation de la viande en 1999-2004.** Grammes de chaque aliment × équivalents FPED 2005-2006 pour 100 g ; aliment absent de la table : moyenne des aliments partageant le plus long préfixe de code
(au moins trois chiffres). Validation avant usage : (a) même calcul sur 2005-2006 contre les totaux FPED officiels ; (b) table 2005-2006 appliquée aux aliments de 2009-2010, contre les totaux FPED 2009-2010, pour éprouver le
changement de version. **Critère :** corrélation ≥ 0,95 et écart moyen ≤ 5 % pour la viande rouge dans les deux cas ; sinon R1 est abandonné.

## 5. Variables

* **Exposition principale :** viande rouge non transformée (`PF_MEAT`), en g pour 2 000 kcal, par 100 g/j. **Secondaires :** charcuterie (50 g/j), volaille, poisson, légumineuses, noix, fruits, légumes, céréales complètes.
* **Issue principale :** cœur (001) + maladies cérébrovasculaires (005).
* **Témoin négatif principal :** accidents (004). **Témoins secondaires :** grippe et pneumonie (008) ; maladies respiratoires chroniques (003), témoin de la confusion par le tabac ; et la réunion des trois. Aucun n'est parfait :
  alcool, travail physique, ruralité, fragilité. C'est leur sensibilité à la confusion qui les rend utiles ; il suffit que l'effet causal de la viande y soit nettement plus faible que sur le cœur.
* **Écartés comme témoins** faute d'absence d'effet défendable : cancer, diabète, maladies rénales, Alzheimer.
* **Ajustement :** sexe ; cycle ; énergie ; origine ; études ; revenu ; statut tabagique, paquets-années, années depuis l'arrêt ; alcool du rappel et verres par jour d'ordinaire ; activité physique de loisir (croisée avec le changement de
  questionnaire de 2007) ; fruits, légumes, céréales complètes, sucres ajoutés, noix. Corpulence et maladies : en sensibilité seulement (maillons possibles).

## 6. Modèle

1. **Cox pondéré**, âge en échelle de temps, entrée différée, un modèle par cause, mêmes personnes et mêmes covariables. Poids du premier rappel, combinés selon la consigne du NCHS (poids de quatre ans pour 1999-2002).
2. **Covariance de β(cœur) et β(accident)** par les fonctions d'influence des deux modèles, sommées par grappe : le contraste ne suppose pas l'indépendance. Loi de t, degrés de liberté = grappes − strates.
3. **Imputation multiple** (20 jeux, équations enchaînées par appariement prédictif, avec issues et risque cumulé parmi les prédicteurs), règles de Rubin.
4. **Erreur de mesure.** Calibration par régression sur les rappels répétés : E[habitude | rappels, covariables], conjointe pour viande rouge et charcuterie, avec une part de signal propre au nombre de rappels de
   chacun. Les cycles à un seul rappel empruntent les variances de 2003-2014. Hypothèse : erreurs indépendantes d'un jour à l'autre et de l'issue. Incertitude propagée par **bootstrap de grappes**
   (Rao-Wu, 500 tirages) qui refait calibration et modèles, un jeu imputé par tirage.
5. **Ce que la calibration peut et ne peut pas changer.** La même exposition entre dans les deux modèles : l'erreur divise β(cœur), β(accident) et Δ par le même facteur. Elle change l'ampleur et l'intervalle de Δ, presque pas le
   test de Δ = 0.
6. **Correction par le témoin.** β causal = β(cœur) − κ β(accident), où κ est le rapport entre la confusion subie par le cœur et celle subie par les accidents. κ = 1 est le contraste principal ; résultat donné pour κ de 0 à 2.

## 7. Règle de décision (H1)

Sur Δ calibré, NHANES 1999-2014 réunis, bilatéral à 5 % :

* **Se distingue** si l'intervalle à 95 % de Δ exclut 0 **et** si Δ a le même signe dans R1 et dans R2.
* **Équivalent** si l'intervalle du rapport exp(Δ) tient entre 0,80 et 1,25.
* **Non informatif** sinon. C'est l'issue la plus probable : avec environ 200 morts accidentelles, l'erreur-type attendue du contraste, avant calibration, est de l'ordre de 0,12, soit un rapport détectable d'environ 1,4 par 100 g déclarés et
  bien davantage par 100 g d'habitude. Un tel résultat sera publié comme tel.

**H2.** Deux tests indépendants (R1, R2), combinés par la méthode de Stouffer pondérée par la racine du nombre de décès. Alarme répliquée si p bilatéral < 0,05 et rapport de risque > 1. Sinon, le 1,42 est décrit comme non répliqué.

## 8. Analyses secondaires

Corrigées ensemble par Holm : Δ pour la charcuterie ; Δ avec chacun des deux témoins secondaires et avec leur réunion. Descriptives, sans test : panneau de neuf expositions × (cœur, témoins).

**Sensibilité :** deux rappels obligatoires avec poids `WTDR2D` (2003-2014) ; calibration non paramétrique (second rappel régressé sur une courbe du premier) ; modèle en deux parties de type NCI (probabilité puis quantité, effets aléatoires
corrélés) ; calibration conjointe de toute l'assiette ; λ divisé par deux ; cœur seul 1999-2018 ; sans les deux premières années (entrée décalée) ; sans les 80 ans et plus ; sans maladie déclarée ; jamais fumeurs ; suivi limité à dix ans ;
corpulence et maladies ajoutées ; cas complets.

**Substitution isocalorique :** énergie partagée entre viande rouge, charcuterie, volaille, poisson, légumineuses, noix et reste ; remplacer 100 kcal de viande rouge, énergie totale constante, sur le cœur et sur les accidents.

**Courbe de spécifications :** seulement des choix défendables, tous énumérés (4 ajustements × 3 échelles d'exposition × 2 traitements des extrêmes × 3 populations × 2 délais = 144), appliqués à l'identique au cœur et aux accidents.

**Risques proportionnels :** effet séparé avant et après 70 ans d'âge atteint. **Valeur E** pour β(cœur) et sa borne.

## 9. Échec

* Témoin positif : si le tabac actuel n'augmente pas la mortalité totale (borne basse ≤ 1) dans un échantillon, cet échantillon est écarté.
* Validation de la dérivation non atteinte : R1 abandonné.
* Moins de 100 morts accidentelles dans l'échantillon réuni : H1 déclarée non testable.
