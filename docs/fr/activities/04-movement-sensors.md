# Activité 4. Qu'est-ce que je suis en train de faire ? Un détecteur de mouvements

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../actividades/04-movimientos-sensores.md) fait foi.

**Niveau :** 3e-2de, lycée général et professionnel · **Durée :** 3 séances de 50 minutes · **Organisation :** groupes de 3 · **Type de projet :** nombres (capteurs)

Chaque groupe mesure avec un accéléromètre comment bouge une personne (immobile, en train de marcher, de courir ou de sauter), entraîne un arbre de décision qui le reconnaît et le met sur la carte, qui dit en direct quel mouvement elle voit. À la différence des images ou des sons, ici les données sont **des nombres que les élèves décident eux-mêmes de mesurer** : que résumer de chaque seconde fait partie du problème.

## Objectifs

- Comprendre qu'un modèle apprend avec des mesures, et que choisir quoi mesurer (les *colonnes*) compte autant que l'algorithme.
- Lire un arbre de décision : quelle question il pose à chaque étape et pourquoi.
- Relier l'importance de chaque colonne à ce qui se passe physiquement.
- Mettre un modèle sur un microcontrôleur et le tester avec de vraies données.

## Préparation

- Un projet de type **Nombres (capteurs)** par groupe.
- Par groupe : une carte **ESP32** (ou Raspberry Pi Pico) avec **MicroPython**, un accéléromètre **MPU6050**, des fils, un câble USB et une batterie USB ou un long câble. Un ordinateur avec [Thonny](https://thonny.org).
- Le programme de mesure [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Chaque seconde, il écrit une ligne de 5 nombres : la moyenne de chaque axe (`media_x`, `media_y`, `media_z`), la variation de l'accélération (`variacion`) et sa valeur la plus haute (`pico`).
- **Sans cartes :** le jeu [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) a 40 lignes par classe avec les mêmes colonnes. Ce sont des données **simulées** : elles servent pour les séances 1 et 2, mais pas pour tirer des conclusions sur de vrais mouvements. On les importe en faisant glisser les quatre `.csv` dans l'éditeur, un dans chaque classe.

Branchements du MPU6050 : VCC à 3V3, GND à GND, SDA à la broche 21 et SCL à la 22 de l'ESP32 (sur la Pico, SDA à GP0 et SCL à GP1, en changeant la ligne `I2C_BUS` de `medir.py`).

Instructions pour le projet (à copier et coller) :

```markdown
## Défi : qu'est-ce que je suis en train de faire ?

Crée quatre classes : **immobile**, **marcher**, **courir** et **sauter**.

1. Fixe la carte à la taille, toujours de la même façon (même position et même orientation).
2. Avec `medir.py` dans Thonny, mesure **au moins 30 secondes de chaque mouvement**. Chaque seconde est une ligne.
3. Colle les lignes dans leur classe. La première ligne de la console contient les noms des colonnes : mets-les avec *Changer les noms des colonnes*.
4. Entraîne avec *Arbre de décision* et regarde l'arbre dans la fiche du modèle. Note la première question qu'il pose.
5. Télécharge-le pour **MicroPython** et fais dire à la carte, en direct, ce que tu es en train de faire.
```

## Séance 1 : mesurer

1. **(10 min) Démarrage.** Demande : comment une montre de sport sait-elle que tu cours ? Dessine au tableau ce que mesurerait un accéléromètre debout (la gravité, 9,8 m/s², vers le bas) et pendant un saut (de grandes montées et descentes). Présente les cinq colonnes : on ne garde pas chaque mesure, mais un **résumé de chaque seconde**.
2. **(10 min) Montage.** Chaque groupe branche le MPU6050, ouvre `medir.py` dans Thonny et l'exécute avec la carte immobile sur la table. `media_z` doit être proche de 9,8 (ou de -9,8, selon la position du capteur) et `variacion` petite.
3. **(20 min) Mesurer.** Une personne du groupe porte la carte fixée à la taille ; une autre s'occupe de Thonny ; la troisième note ce qu'on mesure et quand. Pour chaque mouvement : exécuter, bouger 30-40 secondes, arrêter, copier les lignes et les coller dans leur classe. Écartez les premières et les dernières lignes, quand on ne bougeait pas encore.
4. **(10 min) Premier coup d'œil.** Dans l'éditeur, comparez les lignes d'*immobile* et de *sauter*. Quelle colonne change le plus ? Écrivez une prévision : « le modèle utilisera surtout la colonne… ».

## Séance 2 : entraîner et comprendre

1. **(10 min) Entraîner.** Dans **2. Générer le modèle**, avec *Arbre de décision*. Il faut une seconde. Ouvrez la fiche.
2. **(15 min) Lire l'arbre.** La fiche dessine l'arbre : chaque case est une question du genre « variacion ≤ 1,2 ? ». Parcourez-le avec une ligne de chaque classe. Questions :
   - Quelle question pose-t-il d'abord ? Correspond-elle à votre prévision ?
   - Que dit l'**importance de chaque colonne** ? Y en a-t-il une à 0 % ? Pourquoi n'aide-t-elle pas ?
3. **(10 min) Comparer des algorithmes.** Entraînez aussi *Forêt aléatoire* et *Plus proches voisins*. Comparez la réussite et la matrice de confusion. Quels deux mouvements sont les plus confondus ? Est-ce logique physiquement ?
4. **(15 min) Tester.** Dans **3. Tests**, écrivez des lignes inventées : que faut-il pour que le modèle dise *courir* ? Testez aussi des lignes mesurées à nouveau avec la carte (s'il y en a plusieurs, chacune est testée).

## Séance 3 : le détecteur sur la carte

1. **(15 min) Télécharger.** Dans **4. Téléchargements → MicroPython**, téléchargez le .zip et suivez les **Instructions** : copier sur la carte, avec Thonny, le module du modèle et `main.py`. Copiez aussi `medir.py`.
2. **(10 min) Capteurs en direct.** Dans `main.py`, remplacez la ligne `leer_sensores = None` par :

   ```python
   from medir import leer_sensores
   ```

   Ainsi, `main.py` utilise la même fonction que celle qui a mesuré les données : les lignes sont calculées de la même façon pour apprendre et pour reconnaître. Exécutez `main.py` : chaque seconde, il écrit le mouvement et sa confiance.
3. **(15 min) Le mettre à l'épreuve.** Avec la carte à la taille (et la batterie USB, s'il y en a une), chaque groupe teste les quatre mouvements et d'autres qu'il n'a pas mesurés : monter l'escalier, s'asseoir, danser. Que dit-il ? Avec quelle confiance ?
4. **(10 min) Mise en commun.**
   - Si vous mettez la carte à l'envers ou dans la poche, réussit-il encore ? Pourquoi ?
   - Le modèle d'un groupe marche-t-il avec la personne d'un autre groupe ?
   - Quelle colonne ajouteriez-vous pour distinguer *monter l'escalier* de *marcher* ?
   - Une montre de sport fait exactement cela. Quelles données sur toi garde-t-elle ?

## Pour aller plus loin

- Ajouter une nouvelle classe (*escalier*, *vélo*) et la mesurer.
- Changer le résumé : mesurer 2 secondes au lieu d'une (`MEDIDAS = 100`), ou ajouter une colonne (par exemple, la valeur la plus basse). Il faut tout mesurer à nouveau, car les colonnes changent.
- Allumer une LED ou faire bouger un servo selon le mouvement reconnu.
- Avec Arduino au lieu de MicroPython : la destination **ESP32-S3** avec l'entrée « Les capteurs de la carte » crée `sensores.h`, avec une fonction `leerSensores()` à compléter avec le même calcul.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 4 classes avec 30 lignes ou plus, toujours mesurées de la même façon | Peu de lignes ou carte dans des positions différentes |
| Compréhension | Explique les questions de l'arbre et l'importance des colonnes | Lit le pourcentage de réussite sans l'interpréter |
| Comparaison | Compare des algorithmes avec la matrice de confusion | N'essaie qu'un seul algorithme |
| Carte | Le détecteur marche en direct avec la carte | Ne teste que sur le web |
| Réflexion | Relie les erreurs à la physique et à la façon de mesurer | N'explique pas les erreurs |
