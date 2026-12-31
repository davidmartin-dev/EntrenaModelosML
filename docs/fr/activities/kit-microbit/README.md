# Activités avec le kit micro:bit V2 (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/README.md) fait foi.

Cinq activités pour le kit scolaire. La carte mesure avec les modules du kit et avec ses propres capteurs, la plateforme entraîne le modèle et la carte commande toute seule les sorties du kit, sans ordinateur ni internet.

| Activité | Capteurs | Classes | Niveau | Séances | Situation du kit |
| --- | --- | --- | --- | --- | --- |
| [1. Le pot qui prévient](1-plant-pot.md) | Humidité de la terre et lumière LDR | Bien, A soif, Trop de soleil | 5e-3e | 2-3 | 6, La maceta inteligente |
| [2. La boîte qui sent qui la touche](2-box.md) | Accéléromètre, vibration et lumière LDR | Au repos, Déplacée, Frappée, Ouverte | 5e-3e | 2-3 | 5, Alarma para una caja secreta |
| [3. Mieux se garer](3-parking.md) | Ultrasons | Immobile, Approche lentement, Approche vite, S'éloigne | 4e-2de | 2 | 9, Aparcar con el oído |
| [4. Des gestes avec le joystick](4-joystick.md) | Joystick | Immobile, Cercle, Zigzag, Secousse | 5e-2de | 2 | 10, Atrapa la moneda |
| [5. Les sons de la classe](5-sounds.md) | Micro de la carte, par hauteur | Clap, Sifflet, Voix, Silence, Bruit de classe | 3e et lycée | 2-3 | Nouvelle |

Commence par la 4, qui n'a besoin que d'un module et s'enregistre en quelques minutes. Pour la 5, la carte suffit, même si le ruban de leds la rend plus spectaculaire.

Les situations du kit sont celles de la page [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), en espagnol et pensées pour la 6e. Là-bas, les élèves écrivent les règles ; ici, un modèle les apprend, et c'est pourquoi ces fiches vont de la 5e au lycée. Comparer les deux solutions est la meilleure question de chaque fiche.

**Il faut :** par groupe, le kit avec les piles de la carte d'extension, un câble USB de données et un ordinateur avec Chrome ou Edge et internet pour ouvrir MakeCode. L'administration doit avoir installé les modules « Arbre pour le kit micro:bit » et « Kit micro:bit V2 » (voir le [guide du kit](../../microbit-kit.md)).

## Étapes communes

1. **Créer le projet** de type **Nombres (capteurs)** et les classes, avec les noms exacts de la fiche. Le programme les utilise.
2. **Télécharger l'enregistreur** avec **Enregistrer avec le kit micro:bit** : coche seulement les capteurs de la fiche.
3. **Connecter** chaque module comme l'indique `conexiones.html`, avec la carte d'extension éteinte et sans le câble USB. Ensuite, allume les piles, importe le `.mkcd` dans MakeCode, télécharge-le sur la carte et ferme cet onglet.
4. **Vérifier les capteurs** dans le graphique de `lector.html` : si tu en utilises un, il doit changer.
5. **Enregistrer.** Choisis la classe avec **B** et appuie sur **A**, ou fais-le depuis le lecteur : cela enregistre 10 lignes, une par seconde. Fais au moins **3 séries par classe** et change quelque chose à chaque fois.
6. **Importer.** Enregistre le CSV dans le lecteur et importe-le dans le projet. Les lignes répétées sont écartées.
7. **Enregistrer les lignes de test.** Clique sur **Effacer la carte** et enregistre **1 série de plus par classe**, de préférence avec une autre personne. Garde ce deuxième CSV, mais **ne l'importe pas**.
8. **Entraîner** avec **Arbre pour le kit micro:bit**, une fois avec un arbre et une fois avec la forêt.
9. **Mesurer les réussites.** Dans **3. Tests**, choisis un modèle, coche **Comparer avec un autre modèle** et envoie le deuxième CSV. Un tableau montre les réussites de chaque classe.
10. **Regarder comment il décide** dans la fiche du modèle : sur quelle mesure pose-t-il sa première question ?
11. **Le mettre sur la carte.** Dans **4. Téléchargements**, télécharge **Kit scolaire micro:bit (V2, MakeCode)** et importe son `.mkcd`. Sa page `conexiones.html` dit où va chaque sortie. Appuie sur **A** sur la carte pour les tester.
12. **Mettre le programme.** Dans MakeCode, clique sur **JavaScript**, efface tout le contenu de `main.ts`, colle le programme de la fiche et reviens à **Blocs**. Clique sur **Télécharger** pour le charger sur la carte.

Si MakeCode marque en rouge un nom comme `ClaseML.Immobile`, la classe du projet s'appelle autrement. Écris `ClaseML.` et choisis le bon nom dans la liste. Les accents et les espaces disparaissent : « Trop de soleil » devient `ClaseML.TropDeSoleil`.

**Si le modèle se trompe,** regarde quelles classes il confond et enregistre plus de lignes de celles-là. Ensuite, entraîne, télécharge et colle à nouveau le programme.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 25 lignes différentes ou plus par classe, avec des situations variées | Peu de lignes ou presque identiques |
| Test | Mesure avec des lignes que le modèle n'a pas vues et explique les erreurs | Regarde seulement le pourcentage de la fiche |
| Programme | Marche sur la carte et comporte un changement personnel | Utilise le programme sans changement |
| Réflexion | Compare le modèle à une règle « si... alors » et dit quand choisir l'un ou l'autre | Dit qu'il se trompe, sans expliquer pourquoi |
