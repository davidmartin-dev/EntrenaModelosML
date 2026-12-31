# Activité 2. Dans quel bac ça va ?

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../actividades/02-reciclaje-imagenes.md) fait foi.

**Niveau :** 4e à 2de · **Durée :** 3 séances de 50 minutes · **Organisation :** équipes de 3 ou 4 · **Type de projet :** images

Chaque équipe entraîne un modèle qui reconnaît, avec la caméra, dans quel bac va un déchet. Ensuite, elle l'utilise dans une page web ou une appli de téléphone. L'activité permet de parler de la variété des données, de la classe « rien » et de la matrice de confusion.

## Objectifs

- Réunir un jeu d'images varié et équilibré.
- Interpréter les réussites par classe et la matrice de confusion.
- Reconnaître les biais d'un jeu de données (fond, lumière, objets répétés).

## Préparation

- Un projet d'images par équipe.
- Des ordinateurs avec webcam (ou des portables). L'adresse de la plateforme doit commencer par `https://` pour que la caméra marche.
- Des déchets propres de chaque type : canettes, briques, bouteilles en plastique, papier et carton, épluchures en plastique ou dessinées… Environ 5 ou 6 objets différents par classe.
- En option, pour la séance 3 : des téléphones Android avec [MIT App Inventor](https://ai2.appinventor.mit.edu) et l'appli MIT AI2 Companion.

Instructions pour le projet (à copier et coller) :

```markdown
## Défi : dans quel bac ça va ?

Classes : **jaune** (emballages), **bleu** (papier et carton), **marron** (biodéchets) et **rien** (la table vide).

1. Prends **30 photos** de chaque classe avec la **Caméra** (utilise la rafale et bouge l'objet).
2. Utilise des **objets différents** et change de temps en temps le fond et la lumière.
3. Entraîne avec *Reconnaissance d'images (MobileNet)*.
4. Regarde la **fiche** : quelles classes confond-il ?
```

## Séance 1 : réunir des images

1. **(10 min) Démarrage.** Montre une canette et demande : comment une personne sait-elle qu'elle va dans le jaune ? À la couleur, à la forme, à la matière ? Que devrait voir un ordinateur ?
2. **(30 min) Photos.** Chaque équipe crée les classes et prend les photos avec la caméra. Répartis les rôles : qui tient, qui déclenche et qui vérifie. Insiste sur la classe **rien** : sans elle, le modèle donnera toujours un bac, même s'il n'y a rien devant.
3. **(10 min) Vérification.** Supprimez les photos floues ou sur lesquelles on ne voit pas l'objet (sélection et **Corbeille**).

## Séance 2 : entraîner, mesurer et améliorer

1. **(10 min) Entraîner** avec MobileNet. Pendant ce temps, regarde la file dans ton **Tableau de bord** : plusieurs équipes s'entraînent à la fois.
2. **(15 min) Lire la fiche.**
   - Quel est le pourcentage de réussite du modèle et avec combien de photos a-t-il été mesuré ?
   - Dans la **matrice de confusion**, chaque ligne est la vraie classe et chaque colonne la réponse du modèle. Quelles classes confond-il ? Est-ce logique (une brique et une boîte en carton se ressemblent) ?
3. **(15 min) Tester avec ce qu'il n'a pas vu.** Dans **3. Tests**, avec la caméra en direct, utilisez des objets absents des photos et notez ce qui se passe. Ensuite, échangez de table avec une autre équipe : autre fond et autre lumière.
4. **(10 min) Améliorer.** Ajoutez des photos des cas ratés, entraînez à nouveau et comparez les deux modèles.

## Séance 3 : l'utiliser ailleurs

Choisis l'une des deux options :

- **Page web (plus simple) :** dans **4. Téléchargements → Page web (HTML)**, téléchargez la page et ouvrez-la d'un double-clic. Elle marche sans connexion, avec la caméra de l'ordinateur. Défi : imprimez des affiches des bacs et vérifiez si la page a raison avec des déchets apportés de la maison.
- **App Inventor (plus complet) :** dans **4. Téléchargements → App Inventor**, importez l'appli d'exemple `.aia`, testez-la avec le Companion et modifiez-la pour que, selon la classe, elle change la couleur de l'écran et dise le bac à voix haute (`TextToSpeech`).

**(15 min) Mise en commun :**

- Quelle équipe a obtenu le modèle qui marche le mieux avec de nouveaux objets ? Qu'a-t-elle fait de différent ?
- Si toutes les photos de « jaune » sont des canettes rouges, qu'a vraiment appris le modèle ?
- Utiliseriez-vous ce modèle dans un vrai centre de tri ? Que faudrait-il ?

## Pour aller plus loin

- Entraîner avec *MobileNet 96 px* et le mettre sur une carte ESP32-S3 avec caméra (par exemple, la XIAO ESP32S3 Sense). Les instructions de **Téléchargements** expliquent comment le compiler sur l'ordinateur.
- Essayer *Ressemblance aux exemples (k voisins)*, presque instantané après un entraînement avec MobileNet, et discuter du pourquoi.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Jeu de données | Classes équilibrées, objets et fonds variés, classe « rien » | Peu de photos, un seul objet par classe ou sans « rien » |
| Interprétation | Explique la matrice de confusion avec des exemples | Ne regarde que le pourcentage total |
| Amélioration | Repère un biais et le corrige avec de nouvelles données | Relance l'entraînement sans rien changer |
| Utilisation | La page ou l'appli marchent avec de nouveaux déchets | Ne marche qu'avec les objets des photos |
| Travail en équipe | Rôles répartis et échangés | Une seule personne fait tout |
