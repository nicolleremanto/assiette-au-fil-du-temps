# Journal des décisions

## 25 décembre 2026 : seconde relecture de l'article

Un relecteur a refait les calculs avec son propre code et retrouvé les chiffres. Ses remarques sur le texte étaient fondées :

* **« Ne se réplique pas » se lisait « n'existe pas ».** Faux : le test n'avait que 47 % de puissance, et 1999-2004 (1,16 [0,85 ; 1,58]) contient le chiffre d'origine. On écrit maintenant « ni confirmé, ni exclu ». Nous avions
  commis deux fois la même faute, dans les deux sens : trop croire à l'alerte, puis trop croire à sa disparition.
* **La calibration n'agrandit pas tout du même facteur** : 7,9 pour le cœur, 10,0 pour les accidents, 12,3 pour l'écart. Le protocole l'annonçait à tort ; il reste inchangé, l'écart est déclaré.
* **« Exclut un effet massif »** contredisait l'intervalle calibré. Supprimé.
* **Deux études de Hamer mal résumées** : leurs estimations pour les accidents contiennent 1, et leurs conclusions divergent. Corrigé après relecture des résumés.
* **Forme de la relation** : jamais examinée. Ajoutée après coup (catégories, terme quadratique), étiquetée comme telle ; rien de détectable, peu de puissance.
* **Lectures déclarées** : `article/lectures.csv` dit, pour chaque référence, si le texte, le résumé ou la seule notice a été lu.

## 25 décembre 2026 : article et réplication

**Résultat.** Verdict du protocole : non informatif. Rapport cœur/accidents 0,91 [0,70 ; 1,19] pour 100 g déclarés, 0,32 [0,02 ; 6,67] après calibration. Signes opposés dans les deux réplications.

**Ce que la réplication a changé.** Le lien viande-accidents de 2005-2014 (1,42 ici ; 1,35 avec le modèle de l'article) n'est pas confirmé (p combiné 0,82), sans être exclu. Nous en avions fait un « signal d'alarme » : c'était trop en dire pour 103 décès. README, notebook, méthode et figure 9 sont corrigés.

| Décision | Raison |
| --- | --- |
| Comparer les deux causes par un contraste, pas par deux tests | « l'un significatif, l'autre non » n'est pas une différence |
| Dériver la viande de 1999-2004 des aliments déclarés | pas de fichier d'équivalents pour ces cycles ; méthode validée avant usage (r = 1,000 puis 0,994, écart +2,1 %) |
| Ne pas ajuster NHANES III sur l'énergie | le champ est vide dans le fichier public ; mieux vaut le dire que l'inventer |
| Ne pas ranger le protocole parmi les enregistrements officiels | c'est un commit horodaté, pas un registre |

**Erreurs rencontrées.** Le modèle de Cox ne convergeait pas quand une catégorie ne comptait aucun décès (coefficient infini) : il s'arrête maintenant quand la vraisemblance ne bouge plus, et un test vérifie que les autres
coefficients restent justes. Dans la courbe de spécifications, le lien « plus fort pour les accidents » n'apparaît que 47 fois sur 100 : il dépend du choix d'exprimer la viande par calorie. C'est écrit dans le manuscrit.

## 25 décembre 2026 : erratum

**L'erreur.** `config.CAUSES` cherchait accidents, AVC et maladies respiratoires dans les sept cycles. Or le fichier public des décès ne distingue, pour 2015-2018, que le cœur, le cancer
et « autres causes » : zéro accident, zéro AVC, zéro décès respiratoire sur les 319 décès retenus de ces deux cycles. Ces personnes comptaient donc comme à risque d'une cause qu'aucune ne pouvait
présenter. Repéré par un relecteur, vérifié dans les fichiers bruts.

| Résultat (viande rouge, 100 g/j) | Publié le 24 | Corrigé |
| --- | --- | --- |
| Cardiovasculaire (cœur + AVC) | 1,20 [1,00 ; 1,45], 1 132 décès | **1,13 [0,93 ; 1,37]**, 1 056 décès, 2005-2014 |
| Cœur seul, tous les cycles | non donné | 1,21 [0,99 ; 1,49], 931 décès |
| Accidents | 1,42 [1,08 ; 1,87] | 1,42 [1,07 ; 1,88], 2005-2014 |
| Respiratoire, tabac | 13,9 | 14,4 |
| Cardiovasculaire, sans les deux premières années | 1,12 [0,93 ; 1,35] | 1,08 [0,89 ; 1,32] |
| Signal dans deux rappels (λ) | 0,22 | 0,16 à covariables égales |
| Effet réel détectable 4 fois sur 5 | 1,77 | 2,14 |

**Pourquoi elle est passée.** Le contrôle « cause renseignée pour chaque décès » était au vert : la cause *était* renseignée, par « autres ». Personne n'avait croisé cause et cycle.

**Ce qui empêche qu'elle revienne.** `analyse.evenement` refuse de compter une cause là où elle n'est pas codée ; `quality.causes_codees` bloque la chaîne si une cause analysée est absente
de cycles où le hasard ne l'explique pas ; trois tests reproduisent l'erreur.

**Deux autres corrections.** L'exclusion des deux premières années laissait les survivants à risque dès l'examen, un temps où ils ne pouvaient pas mourir : l'entrée est maintenant décalée. Et la
puissance utilisait la part de signal *brute* : dans un modèle ajusté, seule compte la part à covariables égales, plus faible.

## 24 décembre 2026

| Décision | Raison |
| --- | --- |
| Séparer viande rouge et charcuterie partout | la littérature leur attribue des risques différents ; les confondre ferait porter à l'une le risque de l'autre |
| Écrire le modèle de Cox plutôt que d'ignorer le plan de sondage | aucune bibliothèque courante ne combine entrée différée, poids et grappes |
| Arrêter l'ajustement avant la corpulence | elle peut être un maillon de la chaîne, pas un facteur de confusion |
| Ajouter un témoin négatif | un lien viande-accidents dirait que le modèle mesure un mode de vie |
| Calculer la puissance avant d'interpréter l'absence de lien | un résultat nul dans une enquête aveugle ne dit rien |
| Vérifier les citations par programme | un chiffre recopié de mémoire est une erreur en attente |
| Fixer les mots témoins avant de voir leurs courbes | sinon on choisirait ceux qui arrangent |

**Erreurs commises, et comment elles ont été vues**

* « Not breaded » classé pané, « Breadfruit » (fruit à pain) classé pain, eau de cuisson salée comptée comme transformation industrielle. Repéré en lisant un tirage au
  hasard du classement ; chaque cas est devenu un test.
* Premier modèle de mortalité rendant des valeurs vides : covariables d'échelles trop différentes. Corrigé par standardisation, puis vérifié contre `statsmodels`.
* Écart de 0,003 avec `statsmodels` au premier essai. Il venait des entrées et sorties à la même date ; sans égalités, l'accord est à 10⁻⁶.
* Contrôle des calories en échec sur 26 pays : la source agrège mal le mil et le sorgho. Le seuil n'a pas été relâché ; le contrôle bloquant porte sur les lieux
  étudiés et l'anomalie des autres reste affichée en alerte.
* « Carottes en conserve plus denses parce que les calories passent dans l'eau » : faux, le libellé inclut le liquide. L'explication a été retirée, faute de pouvoir la trancher.
* « Trois quarts des valeurs n'ont pas été remesurées » : c'est une déduction, pas un fait. Reformulé en « identiques à 2 % près ».
* Le lien favorable aux légumineuses, d'abord présenté seul, a été soumis au même témoin négatif : il « protège » aussi des accidents.
* Deux identifiants PubMed erronés, repérés par la vérification des extraits.

**Corrections après relecture indépendante**

* « Détecté dans 15 % des cas » reposait sur 40 simulations, sans poids ni grappes : du bruit. Refait 500 fois avec le modèle complet.
* « −72 % de vitamine C en conserve » mélangeait friture, jus et raffinage. Les dix vraies conserves donnent −52 %. La phrase qui en tirait « ce qu'on fait compte plus que l'année » est retirée.
* « La recherche a glissé du cœur vers le cancer » n'avait pas été mesuré. Mesuré : faux.
* Classement : bâtonnets de poisson, purée en flocons, poudre de cacao et confiseries maison mal rangés, 88 aliments déplacés. Les conclusions tiennent (−31 % et −31 %).
* Le contrôle des citations ne contrôlait rien sur un clone neuf. Il compare maintenant une empreinte.
* « eat red meat », le mot le plus corrélé de tous, n'était pas signalé.
