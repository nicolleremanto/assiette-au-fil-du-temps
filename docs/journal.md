# Journal des décisions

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
