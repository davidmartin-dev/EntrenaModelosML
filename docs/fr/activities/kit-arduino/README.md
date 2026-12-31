# Activités avec le kit Arduino UNO R4 WiFi (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-arduino/README.md) fait foi.

Quatre activités pour le kit scolaire. La carte mesure avec les modules du kit, la plateforme entraîne le modèle et la carte l'utilise toute seule, sans ordinateur ni internet.

| Activité | Capteurs | Classes | Niveau | Séances | Situation du kit |
| --- | --- | --- | --- | --- | --- |
| [1. Le cube qui se reconnaît](1-cube.md) | Accéléromètre | Face 1 à Face 6, Secouer | 5e-3e | 2-3 | 6, El cubo inteligente |
| [2. Quelle ambiance dans la salle ?](2-classroom.md) | Lumière et son par hauteur | Vide, En silence, En groupes, Récréation | 4e-2de | 2-3 | 2, Medidor de luz del aula |
| [3. La machine va-t-elle bien ?](3-machine.md) | Accéléromètre et son par hauteur | Arrêtée, Normale, Déséquilibrée | Lycée | 3 | Nouvelle |
| [4. Quel est ce son ?](4-sounds.md) | Son par hauteur | Clap, Sifflet, Voix, Silence, Bruit de classe | 3e et lycée | 2-3 | Nouvelle |

Commence par la 1 : elle n'utilise qu'un capteur et se vérifie à l'œil nu.

Les situations du kit sont celles de la page [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), en espagnol. Là-bas, les élèves écrivent les règles ; ici, un modèle les apprend. Comparer les deux solutions est la meilleure question de chaque fiche.

**Il faut :** par groupe, le kit, un câble USB de données et un ordinateur avec l'IDE Arduino et Chrome ou Edge. Pour utiliser la carte sans câble, une batterie USB. L'administration doit avoir installé les modules « Arbre pour le kit Arduino » et « Kit Arduino UNO R4 WiFi » (voir le [guide du kit](../../arduino-kit.md)).

## Étapes communes

1. **Créer le projet** de type **Nombres (capteurs)** et les classes, avec les noms et dans l'ordre de la fiche. Le programme les utilise.
2. **Télécharger l'enregistreur** avec **Enregistrer avec le kit Arduino** : coche seulement les capteurs de la fiche, ainsi que le potentiomètre, le bouton-poussoir et l'écran si tu les as.
3. **Connecter** chaque module comme l'indique `conexiones.html`, avec la carte hors tension, et téléverser le programme.
4. **Vérifier les capteurs** dans le graphique de `lector.html` : si tu en bouges ou couvres un, il doit changer.
5. **Enregistrer.** Choisis la classe et enregistre : cela fait 10 lignes, une par seconde. Fais au moins **3 séries par classe** et change quelque chose à chaque fois.
6. **Importer.** Enregistre le CSV dans le lecteur et importe-le dans le projet. Les lignes répétées sont écartées.
7. **Enregistrer les lignes de test.** Clique sur **Effacer la carte** et enregistre **1 série de plus par classe**, de préférence avec une autre personne. Garde ce deuxième CSV, mais **ne l'importe pas**.
8. **Entraîner** avec **Arbre pour le kit Arduino**, une fois avec un arbre et une fois avec la forêt.
9. **Mesurer les réussites.** Dans **3. Tests**, choisis un modèle, coche **Comparer avec un autre modèle** et envoie le deuxième CSV. Un tableau montre les réussites de chaque classe.
10. **Regarder comment il décide** dans la fiche du modèle : sur quelle mesure pose-t-il sa première question ?
11. **Le mettre sur la carte.** Dans **4. Téléchargements**, télécharge **Kit scolaire Arduino (UNO R4 WiFi)**. Dans « ta partie » du programme, remplace `alEmpezar` et `enCadaMedida` par celles de la fiche. Ne touche pas au reste.

Si l'IDE dit qu'un nom comme `CLASE_SECOUER` n'existe pas, la classe du projet s'appelle autrement. Les bons noms sont dans la ligne `enum` du programme, sans accents ni espaces.

**Si le modèle se trompe,** regarde quelles classes il confond et enregistre plus de lignes de celles-là. Ensuite, entraîne et remets le modèle sur la carte.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 25 lignes différentes ou plus par classe, avec des situations variées | Peu de lignes ou presque identiques |
| Test | Mesure avec des lignes que le modèle n'a pas vues et explique les erreurs | Regarde seulement le pourcentage de la fiche |
| Programme | Marche sur la carte et comporte un changement personnel | Utilise le programme sans changement |
| Réflexion | Compare le modèle à une règle « si... alors » et dit quand choisir l'un ou l'autre | Dit qu'il se trompe, sans expliquer pourquoi |
