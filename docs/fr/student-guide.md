# Guide rapide pour les élèves

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../guia-alumnado.md) fait foi.

Tu vas apprendre à un ordinateur à reconnaître des choses : des phrases, des photos, des sons ou des mesures de capteurs. On ne programme pas : on lui donne des **exemples** et il apprend avec eux. Ce qu'il apprend s'appelle un **modèle**.

Le [guide visuel](visual-guide.md#2-le-projet) montre tous les écrans.

## Se connecter

1. Ouvre dans le navigateur l'adresse que te donne ton enseignant.
2. Dans **Entrer dans mon projet**, écris le nom du projet et son mot de passe. Les majuscules et les accents du nom ne comptent pas.
3. Si ton enseignant t'a donné un **code de groupe**, tu peux créer ton propre projet dans **Créer un nouveau projet**. Note bien le nom et le mot de passe : sans eux, tu ne pourras plus y revenir.

![Entrer dans le projet](../img/guia/fr/01-portada.webp)

En entrant, tu verras les instructions de ton enseignant. Tu peux les relire avec le bouton **Instructions**.

## Les quatre étapes

Les quatre étapes sont toujours en haut. Tu peux passer de l'une à l'autre quand tu veux.

### 1. Données : réunis des exemples

![Classes et exemples](../img/guia/fr/11-datos-imagen.webp)

- Crée une **classe** pour chaque chose à reconnaître : « pierre », « feuille », « ciseaux ». Il en faut au moins deux.
- Ajoute des **exemples** à chaque classe :
  - pour les images, des photos avec la **Caméra** ou des fichiers ;
  - pour les sons, des enregistrements avec le **Micro** (chaque seconde est un exemple ; avec **Enregistrer des mots**, chaque mot) ;
  - pour les textes, des phrases, une par ligne ;
  - pour les nombres, des lignes de mesures (par exemple, d'un capteur), une par ligne, ou un fichier `.csv`. Toutes les lignes doivent avoir les mêmes nombres, dans le même ordre.
- Ce qui ne sert pas, coche-le et mets-le à la **Corbeille**. On peut l'y récupérer.

> **L'astuce :** cherche la variété. Des photos avec des fonds, des lumières et des positions différentes ; des voix différentes ; des phrases courtes et longues. Si tu veux qu'il reconnaisse quand il n'y a rien, crée une classe « rien » ou « fond ».

### 2. Générer le modèle : entraîne

![Générer le modèle](../img/guia/fr/30-generar-modelo.webp)

1. Choisis un algorithme. Commence par l'un de ceux marqués **Pour commencer**. **Comment apprend-il ?** t'explique ce qu'il fait.
2. Appuie sur **Entraîner**. Tu verras combien de temps il reste ; si d'autres projets s'entraînent, tu attendras ton tour.
3. À la fin, ton modèle apparaît dans **Modèles du projet**. Ouvre sa **fiche** (l'icône des barres) pour voir à quel point il réussit, quelles classes il confond et comment il décide.

### 3. Tests : a-t-il appris ?

![Tests](../img/guia/fr/51-pruebas-imagen.webp)

Teste avec de **nouveaux** exemples, que le modèle n'a pas vus : une autre photo, une autre voix, une phrase inventée, une ligne mesurée à nouveau. Regarde la classe qu'il choisit et à quel point il est sûr (le pourcentage).

- S'il se trompe, reviens à **1. Données**, ajoute des exemples semblables à ceux qu'il rate et entraîne à nouveau.
- Appuie sur **Pourquoi ?** pour voir quel mot, quel moment, quelle partie de la photo ou quelle mesure a décidé. Vérifie qu'il regarde ce qu'il faut.
- Avec **Comparer avec un autre modèle**, tu peux voir si le nouveau modèle est meilleur que le précédent.

Ce que tu testes ici n'est pas enregistré dans le projet.

### 4. Téléchargements : emporte-le

Choisis le modèle et télécharge-le pour ce que tu vas utiliser : **TurboWarp**, **App Inventor**, une **carte** (ESP32, Arduino, micro:bit ou CyberPi), **MicroPython**, **Python** ou une **page web**. Le bouton **Instructions** te dit comment t'en servir. Ça marche sans internet.

![Téléchargements](../img/guia/fr/60-descargas.webp)

## Si quelque chose ne va pas

| Ce qui se passe | Que faire |
| --- | --- |
| « Nom ou mot de passe incorrects » | Vérifie le nom du projet. Si tu as oublié le mot de passe, demande à ton enseignant de le changer |
| La caméra ou le micro ne s'allument pas | Appuie sur le cadenas de la barre d'adresse et autorise la caméra ou le micro |
| Impossible d'entraîner | Il faut deux classes avec 2 exemples ou plus chacune |
| C'est long | D'autres entraînements passent avant. En attendant, tu peux continuer à ajouter des exemples |
| Il réussit peu | Plus de variété dans les exemples, des classes plus différentes entre elles, ou essaie un autre algorithme |
