# Activité 3. Un robot qui obéit à la voix

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../actividades/03-ordenes-voz.md) fait foi.

**Niveau :** 2de, lycée général ou professionnel · **Durée :** 3 ou 4 séances de 50 minutes · **Organisation :** équipes de 3 · **Type de projet :** sons

Chaque équipe entraîne un modèle qui reconnaît quatre ordres vocaux et le silence, et l'utilise pour déplacer un personnage de TurboWarp ou, avec plus de temps, une carte ESP32-S3 avec micro. C'est la plus exigeante des trois premières : les sons varient beaucoup (voix, distance, bruit) et la classe « fond » est indispensable.

## Objectifs

- Réunir des données audio représentatives : plusieurs voix, distances et bruits de fond.
- Comparer des algorithmes (empreinte MFCC et réseau avec spectrogramme) en réussite, taille et vitesse.
- Utiliser le modèle dans un système qui agit : seuil de confiance et reconnaissance en continu.

## Préparation

- Un projet de sons par équipe.
- Des ordinateurs avec micro (ou des casques avec micro). L'adresse doit commencer par `https://`.
- Pour l'option avec carte : une ESP32-S3 avec micro (par exemple, XIAO ESP32S3 Sense) et l'IDE Arduino avec le cœur ESP32 installé. Les instructions de **Téléchargements** disent ce qu'il faut.
- En option : le jeu `ejemplos/` *audio_ordenes* (240 enregistrements en anglais de Speech Commands) pour comparer avec un grand jeu.

Instructions pour le projet (à copier et coller) :

```markdown
## Défi : ordres vocaux

Classes : **avance**, **recule**, **gauche**, **droite** et **fond**.

1. Enregistre chaque ordre **20 fois** ou plus avec le **Micro** : chaque seconde est un exemple, alors dis l'ordre une fois par seconde.
2. **Toute l'équipe** doit enregistrer, à des distances différentes.
3. Dans **fond**, enregistre 30 secondes de silence, de bruit de la classe et de gens qui parlent d'autre chose.
4. Entraîne avec *Empreinte du son* et avec *Reconnaissance de sons (spectrogramme)*, et compare.
```

## Séance 1 : enregistrer

1. **(10 min) Démarrage.** Écoutez le même mot dit par trois personnes. Est-ce pareil ? Qu'est-ce qui change ? Explique que le modèle ne reçoit pas le mot, mais une seconde de son, que la plateforme transforme en une sorte d'image du son (spectrogramme).
2. **(30 min) Enregistrement.** Chacun son tour, dans un coin calme puis dans la classe normale. Chaque seconde enregistrée est un exemple : mieux vaut dire l'ordre au milieu de chaque seconde. Écoutez quelques exemples et mettez à la corbeille ceux qui sont coupés.
3. **(10 min) Fond.** Enregistre la classe **fond**. Sans elle, le robot bougera au moindre bruit.

## Séance 2 : entraîner et comparer

1. **(15 min) Deux modèles.** Entraînez *Empreinte du son (MFCC + arbres)* et *Reconnaissance de sons (spectrogramme)*. Regardez dans leurs fiches la réussite, la taille et la durée d'entraînement.
2. **(20 min) Tests.** Dans **3. Tests**, *Comparer avec un autre modèle* et micro en continu. Faites essayer quelqu'un d'une autre équipe : sa voix est-elle comprise ?
3. **(15 min) Améliorer.** Enregistrez ce qui échoue (autre voix, plus loin, plus de bruit) et entraînez à nouveau.

## Séance 3 (et 4) : un robot qui obéit

**Option A, TurboWarp.** Dans **4. Téléchargements → TurboWarp**, chargez l'extension et programmez :

- `écouter en continu [allumer]` quand on clique sur le drapeau vert ;
- `quand [gauche] est reconnue` → tourner et avancer ; pareil avec les autres ordres ;
- ignorer les ordres avec une `confiance de [classe reconnue]` inférieure à 70, pour que le bruit ne déplace pas le personnage.

**Option B, carte ESP32-S3.** Dans **4. Téléchargements → ESP32-S3**, choisissez votre carte et *Le micro de la carte*. Ouvrez le projet dans l'IDE Arduino en suivant le `LEEME.md` (réglages de la carte, PSRAM et partitions) et téléversez-le. Le moniteur série affiche l'ordre reconnu et sa confiance. Défi : allumer une LED différente pour chaque ordre, ou faire bouger deux servos ou une voiture robot.

**(15 min) Mise en commun :**

- Quel algorithme a le mieux marché avec de nouvelles voix ? Et sur la carte, lequel tient et lequel répond le plus vite ?
- Que se passait-il avant d'avoir une bonne classe « fond » ?
- Quels risques présente un assistant vocal qui écoute toujours ? Où sont les enregistrements de cette plateforme ? (Sur le serveur de l'établissement, pas sur internet.)

## Pour aller plus loin

- Utiliser *YAMNet* (plus précis, mais il ne tient pas sur la carte) et discuter de l'équilibre entre précision et taille.
- Mesurer sur la carte la durée de chaque reconnaissance.
- Ajouter un mot d'activation (« robot ») comme classe à part, pour que le robot n'obéisse qu'après l'avoir entendu.

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données audio | Plusieurs voix et distances, classe « fond » complète | Une seule voix ou sans « fond » |
| Comparaison | Compare deux algorithmes avec des données (réussite, taille, temps) | Choisit sans comparer |
| Essai avec d'autres personnes | Teste avec d'autres voix et améliore | Ne teste qu'avec sa propre voix |
| Système | Utilise un seuil de confiance et répond bien en classe | S'active au moindre bruit |
| Réflexion | Parle de confidentialité et des limites du modèle | Ne fait pas le lien avec des usages réels |
