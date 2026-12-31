# Activités avec CyberPi (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/cyberpi/README.md) fait foi.

Quatre activités pour la CyberPi de Makeblock. La carte recueille les données, la plateforme entraîne le modèle et la carte l'utilise toute seule, sans ordinateur ni internet. Chaque fiche donne le programme avec des blocs et en Python : choisis-en un.

| Activité | Matériel | Classes | Niveau | Séances |
| --- | --- | --- | --- | --- |
| [1. Minuteur d'exercice](1-exercise-timer.md) | Seulement la carte | Exercice, Repos | 5e-4e | 2 |
| [2. La boîte surveillée](2-guarded-box.md) | Distance et lumière | Fermée, Ouverte, Main dedans | 5e-3e | 2 |
| [3. J'arrose la plante ?](3-watering.md) | Humidité du sol et lumière | Arroser, Attendre, Ne pas arroser | 4e-2de | 2-3 |
| [4. Des ordres avec un objet de couleur](4-colour-commands.md) | Smart Camera | Gauche, Droite, Près, Rien | 3e et lycée | 3 |

Commence par la 1, qui n'a besoin d'aucun module. La 4 n'a **pas été testée avec une vraie Smart Camera** : essaie-la toi-même avant de l'emmener en classe.

**Tu as d'autres capteurs ?** Remplace ceux de la fiche. Le programme d'enregistrement et le modèle s'adaptent tout seuls à ceux que tu choisis. Prends-en un qui change nettement d'une classe à l'autre.

**Il faut :** par groupe, une CyberPi avec câble USB, les modules de la fiche et un ordinateur avec Chrome ou Edge et internet pour ouvrir mBlock. Pour utiliser la carte sans câble, une batterie. L'administration doit avoir installé le module « CyberPi (mBlock) » (voir le [guide de CyberPi](../../cyberpi.md)).

**Pour programmer avec des blocs**, les enseignants installent d'abord l'extension avec un compte Makeblock (voir [Avec des blocs](../../cyberpi.md#avec-des-blocs)). Tant qu'elle n'est pas publiée, elle ne marche qu'avec le compte qui l'a installée. Avec Python, aucun compte n'est nécessaire pour ouvrir le projet.

## Étapes communes

1. **Créer le projet** de type **Nombres (capteurs)** et les classes, avec les noms exacts de la fiche. Le programme les utilise.
2. **Télécharger l'enregistreur** avec **Enregistrer avec CyberPi** : coche seulement les capteurs de la fiche. Télécharge aussi `lector.html`.
3. **Téléverser l'enregistreur** depuis ide.mblock.cc, en mode **Téléverser**. Déconnecte la carte dans mBlock, sans enlever le câble, et connecte-la dans `lector.html`.
4. **Vérifier les capteurs** à l'écran. Un capteur non branché affiche 0 : touche-le ou couvre-le et regarde s'il change.
5. **Enregistrer.** Choisis la classe avec le joystick et appuie sur **B** : elle enregistre 10 lignes, une par seconde. Fais au moins **3 séries par classe**, et change quelque chose à chaque fois. Les lignes répétées sont écartées à l'importation.
6. **Importer.** Enregistre le CSV dans le lecteur et importe-le dans le projet.
7. **Enregistrer les lignes de test.** Débranche le câble et rebranche-le pour que la carte reparte de zéro, recharge la page du lecteur, connecte et enregistre **1 série de plus par classe**, de préférence avec une autre personne. Garde ce deuxième CSV, mais **ne l'importe pas**.
8. **Entraîner** avec **Arbre de décision** et avec **Forêt aléatoire**.
9. **Mesurer les réussites.** Dans **3. Tests**, choisis un modèle, coche **Comparer avec un autre modèle** et envoie le deuxième CSV. Un tableau montre les réussites de chaque classe.
10. **Le mettre sur la carte.** Dans **4. Téléchargements**, cherche **CyberPi (mBlock)** et choisis **Python** ou **Blocs**.
    - **Python :** ouvre le `.mblock` et remplace `al_empezar` et `en_cada_medida` par celles de la fiche. Ne touche pas au reste.
    - **Blocs :** ouvre mBlock avec l'extension, monte le programme de la fiche et colle le texte de `modele.txt` dans **utiliser le modèle**.

Si la carte montre bien la classe mais que ton programme ne fait rien, regarde comment tu as écrit le nom. En Python, il s'écrit sans accents, comme à l'écran.

**Si le modèle se trompe,** regarde quelles classes il confond et enregistre plus de lignes de celles-là. Ensuite, entraîne et remets le modèle sur la carte.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 25 lignes différentes ou plus par classe, avec des situations variées | Peu de lignes ou presque identiques |
| Test | Mesure avec des lignes que le modèle n'a pas vues et explique les erreurs | Regarde seulement le pourcentage de la fiche |
| Programme | Marche sur la carte et comporte un changement personnel | Utilise le programme sans changement |
| Réflexion | Explique ce que le modèle ne peut pas reconnaître et pourquoi | Dit qu'il se trompe, sans expliquer pourquoi |
