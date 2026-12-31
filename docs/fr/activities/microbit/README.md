# Activités avec micro:bit V2 (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/README.md) fait foi.

Cinq activités adaptées des [projets avec CreateAI](https://microbit.org/projects/make-it-code-it/) de la Fondation Micro:bit. La carte recueille les données, la plateforme entraîne le modèle et la carte l'utilise toute seule, sans ordinateur ni internet.

| Activité | Capteurs | Classes | Niveau | Séances |
| --- | --- | --- | --- | --- |
| [1. Minuteur d'exercice](1-exercise-timer.md) | Accéléromètre | Exercice, Sans exercice | 5e-4e | 2 |
| [2. Minuteur d'activités](2-activity-timer.md) | Accéléromètre | Marcher, Sauter, Immobile | 5e-3e | 2 |
| [3. L'ami conteur](3-storytelling-friend.md) | Accéléromètre | Sauter, Rouler, Dormir | 5e-4e | 2-3 |
| [4. Interrupteur de lumière](4-light-switch.md) | Accéléromètre et micro | Clap, Salut, Immobile | 4e-2de | 2-3 |
| [5. Journal sportif](5-sports-logger.md) | Accéléromètre | Immobile, Marcher, Courir | 3e et lycée | 3 |

Commence par la 1 : elle n'a que deux classes et se vérifie avec un chronomètre. La 4 est la plus difficile, car les gestes sont courts.

**Il faut :** par groupe, une micro:bit V2 avec câble USB, boîtier de piles et bracelet ou élastique, et un ordinateur avec internet pour ouvrir MakeCode. L'administrateur doit avoir installé les modules « Arbre pour micro:bit V2 » et « micro:bit V2 (MakeCode) » (voir le [guide de micro:bit](../../microbit.md)).

## Étapes communes

1. **Créer le projet** de type **Nombres (capteurs)** et les classes, avec les noms exacts de la fiche. Le programme les utilise.
2. **Télécharger le programme d'enregistrement** avec **Enregistrer avec micro:bit** : une carte et seulement les capteurs de la fiche. L'importer dans MakeCode et le charger sur la carte.
3. **Enregistrer.** Place la carte, choisis la classe avec **B** et appuie sur **A** : elle enregistre 10 lignes, une par seconde. Fais au moins **3 séries par classe**. Commence le mouvement avant d'appuyer sur A, ou demande à quelqu'un d'autre d'appuyer.
4. **Transférer les lignes.** Branche la carte, télécharge le CSV de **MY_DATA.HTM** et importe-le dans le projet. Garde le fichier.
5. **Enregistrer les lignes de test.** Efface ce qui est enregistré (**A+B** deux fois) et enregistre **1 série de plus par classe**, de préférence avec une autre personne. Télécharge ce deuxième CSV, mais **ne l'importe pas**.
6. **Entraîner** avec **Arbre pour micro:bit V2**, une fois avec un arbre et une fois avec la petite forêt. Lis les **Vérifications** de la fiche.
7. **Mesurer les réussites.** Dans **3. Tests**, choisis le modèle, coche **Comparer avec un autre modèle** et envoie le deuxième CSV avec **Tester un fichier .csv**. Un tableau montre les réussites de chaque classe et, dessous, les lignes ratées.
8. **Le mettre sur la carte.** Dans **4. Téléchargements**, télécharge **micro:bit V2 (MakeCode)** et importe-le dans MakeCode.
9. **Mettre le programme.** Dans MakeCode, clique sur **JavaScript**, efface tout le contenu de `main.ts`, colle le programme de la fiche et reviens à **Blocs**. Clique sur **Télécharger** pour le charger sur la carte.

Si MakeCode marque en rouge un nom comme `ClaseML.Sauter`, la classe du projet s'appelle autrement. Écris `ClaseML.` et choisis le bon nom dans la liste. Les accents et les espaces disparaissent : « Sans exercice » devient `ClaseML.SansExercice`.

**Si le modèle se trompe,** regarde quelles classes il confond, efface les lignes mal enregistrées et enregistres-en d'autres de ces classes. Ensuite, entraîne, télécharge et colle à nouveau le programme.

## Comparer avec CreateAI

[micro:bit CreateAI](https://createai.microbit.org) fait la même chose avec un réseau de neurones et l'accéléromètre seul. Comparer les deux outils est une bonne activité pour finir, et cela aide à améliorer cette plateforme.

CreateAI a besoin de Chrome ou Edge, et d'[une carte avec Bluetooth ou de deux cartes sans](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Utilise dans les deux les mêmes classes, la même personne, la même position de la carte et le même nombre de secondes enregistrées.
2. Entraîne dans les deux et charge chaque modèle sur la carte, l'un après l'autre.
3. Écris une liste dans le désordre avec 10 répétitions de chaque classe. Une personne la lit, une autre fait le mouvement pendant 3 secondes et une autre note ce que répond la carte.
4. Refais la même liste avec l'autre modèle.

| Classe | Réussites avec EntrenaModelosML | « Je ne sais pas » | Réussites avec CreateAI | Sans réponse |
| --- | --- | --- | --- | --- |
| | sur 10 | | sur 10 | |
| | sur 10 | | sur 10 | |
| | sur 10 | | sur 10 | |

Avec 10 répétitions, un écart d'une ou deux réussites peut être dû au hasard.

Pour la mise en commun : lequel répond le plus vite ? Lequel explique pourquoi il décide ? Où restent les données dans chacun ?

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 30 lignes ou plus par classe, variées et avec la carte toujours placée pareil | Peu de lignes ou toutes identiques |
| Test | Mesure avec des lignes que le modèle n'a pas vues et explique les erreurs | Regarde seulement le pourcentage de la fiche |
| Programme | Marche sur la carte et comporte un changement personnel | Utilise le programme sans changement |
| Réflexion | Explique ce que le modèle ne peut pas reconnaître et pourquoi | Dit qu'il se trompe, sans expliquer pourquoi |
