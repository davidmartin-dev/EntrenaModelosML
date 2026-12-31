# Enregistrer des données avec micro:bit V2 (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../microbit.md) fait foi.

Une micro:bit V2 peut mesurer avec ses capteurs et créer les lignes d'un projet de **Nombres (capteurs)**. La plateforme prépare le programme de la carte et tu le charges avec [MakeCode](https://makecode.microbit.org). Pas besoin de programmer.

![Fenêtre « Enregistrer avec micro:bit »](../img/guia/fr/21-microbit-una-placa.webp)

## Avec une carte

1. Crée les classes du projet (par exemple, *Immobile*, *Marcher* et *Sauter*). Le programme les contient : si tu les changes ensuite, télécharge-le à nouveau.
2. Appuie sur l'icône de la carte, **Enregistrer avec micro:bit**, choisis les capteurs et appuie sur **Télécharger le programme**.
3. Sur makecode.microbit.org, appuie sur **Importer**, **Importer un fichier** et choisis le fichier `.mkcd`. Ensuite, charge le programme sur la carte avec **Télécharger**.
4. Sur la carte :

   | Bouton | Ce qu'elle fait |
   | --- | --- |
   | **B** | Change de classe. L'écran affiche son numéro |
   | **A** | Enregistre 10 lignes, une par seconde. S'il enregistre déjà, il s'arrête |
   | **A+B**, deux fois de suite | Efface tout ce qui est enregistré. La première fois, affiche « ? » |

   La LED du coin clignote à chaque ligne. La coche indique que c'est fini, et la tête de mort, que la mémoire est pleine.
5. Débranche la carte et rebranche-la. Dans le lecteur **MICROBIT**, ouvre **MY_DATA.HTM** et télécharge le CSV.
6. Dans le projet, appuie sur **Importer** et choisis le CSV. Chaque ligne va dans sa classe.

**Télécharge le CSV avant de charger un autre programme :** charger un programme efface les données enregistrées.

## Avec deux cartes

Une carte mesure et l'autre, branchée à l'ordinateur, enregistre. Celle qui mesure peut être sur un vêtement ou un objet, et ses boutons restent libres pour servir de capteurs.

1. Choisis **Deux cartes** et un groupe radio différent pour chaque paire de la classe.
2. Télécharge les deux programmes et charge chacun sur sa carte.
3. Enregistre avec les boutons de la carte qui garde les données. Une croix sur son écran indique que rien n'arrive de l'autre.
4. Télécharge le CSV de la carte qui enregistre, comme dans le cas précédent. Les lignes sortent aussi par USB : dans MakeCode, **Afficher les données de l'appareil** et le bouton pour enregistrer le texte brut. Ce fichier `.txt` peut aussi être importé.

![Enregistrer avec deux micro:bit par radio](../img/guia/fr/22-microbit-dos-placas.webp)

## Ce que mesure chaque capteur

Chaque ligne résume une seconde avec 50 lectures, en nombres entiers.

| Capteur | Colonnes |
| --- | --- |
| Accéléromètre | Pour chaque axe : moyenne, variation, minimum et maximum (`media_x`, `var_x`, `min_x`, `max_x`…). Et la force totale : `fuerza_media` et `fuerza_var`. En millièmes de g : la carte immobile indique environ 1000 de force |
| Micro | `sonido_media` et `sonido_max` (volume, de 0 à 255) et `golpes` (nombre de fois où le volume monte d'un coup). Il ne reconnaît pas les mots : pour cela, il y a le [mot d'activation](#le-mot-dactivation) |
| Lumière | `luz` (de 0 à 255), mesurée avec l'écran. Ne remarque que la lumière forte : avec l'éclairage normal d'une pièce, elle peut indiquer 0 |
| Température | `temperatura` du processeur, en °C. En général un peu plus élevée que celle de l'air |
| Boussole | `campo_x`, `campo_y` et `campo_z` (champ magnétique, en µT). La carte peut demander un calibrage : incline-la jusqu'à remplir l'écran |
| Boutons | `boton_a` et `boton_b` : 1 si on a appuyé dessus pendant cette seconde |
| Logo | `logo` : 1 si on l'a touché pendant cette seconde |

## Entraîner un modèle pour la carte

L'algorithme **Arbre pour micro:bit V2** est un module expérimental à part : l'administrateur l'installe avec son `.zip` dans *Administration > Modules*. Il apparaît ensuite dans **2. Générer le modèle** des projets de nombres.

- **Un arbre** est dessiné dans la fiche et peut être lu. **Une petite forêt** réunit 10 arbres qui votent et réussit souvent mieux avec les gestes.
- Le modèle utilise des nombres entiers, comme la carte, pour que les deux répondent la même chose.

Avant d'apprendre, il vérifie les lignes et note le résultat dans la fiche du modèle, dans **Vérifications** :

| Ce qu'il regarde | Avertit | S'arrête |
| --- | --- | --- |
| Taille | Plus de 45 Ko | Plus de 100 Ko (le programme vide laisse environ 173 Ko libres) |
| Lignes par classe | Moins de 20, ou une classe avec plus du triple d'une autre | Moins de 5 |
| Colonnes | Plus de 18, ou une qui ne change jamais | Si ce ne sont pas celles d'une micro:bit |
| Valeurs | | Avec des décimales ou impossibles pour le capteur |
| Lieu | Si le modèle s'appuie sur la lumière, la température ou la boussole et qu'il y a d'autres capteurs | |

La taille est une estimation, ajustée avec le compilateur officiel. Le modèle peut être utilisé dans **Tests** et téléchargé aussi pour TurboWarp, App Inventor, Python et HTML.

## Mettre le modèle sur la carte

L'exportateur **micro:bit V2 (MakeCode)** est un autre module expérimental : l'administrateur l'installe avec son `.zip` dans *Administration > Modules*. Il n'apparaît que pour les modèles de l'algorithme précédent.

1. Dans **4. Téléchargements**, choisis le modèle et télécharge **micro:bit V2 (MakeCode)**.
2. Sur makecode.microbit.org, appuie sur **Importer**, **Importer un fichier** et choisis le `.mkcd`. Branche la carte et appuie sur **Télécharger**.
3. Utilise la carte comme lors de l'enregistrement des lignes. L'écran affiche le numéro de la classe, ou « ? » si le modèle n'est pas sûr.

![Le projet ouvert dans MakeCode](../img/microbit-makecode.png)

La carte mesure une seconde, décide et mesure à nouveau, sans ordinateur ni internet. Les blocs sont dans le groupe **Mon modèle** :

| Bloc | À quoi il sert |
| --- | --- |
| **quand** une classe **commence** | Faire quelque chose quand la carte commence à la reconnaître |
| **quand** une classe **se termine** | Faire quelque chose quand elle cesse de la reconnaître. Donne la **durée** en millisecondes |
| une classe **est détectée** | À utiliser dans un « si » |
| **classe reconnue** et **votes** | Les afficher, les envoyer par radio ou les enregistrer |
| **confiance minimale** | Avec moins de votes, la réponse est **je ne sais pas**. Elle commence à 60 sur 100 |
| **changer de classe après 2 mesures égales** | Éviter les changements dus à une seule seconde. La carte met plus de temps à répondre |
| **écrire chaque mesure par USB** | Voir la classe, la confiance et les colonnes, et comparer la réponse avec celle de **Tests** |

- « Je ne sais pas » apparaît quand les votes sont partagés. Devant quelque chose qu'il n'a jamais vu, le modèle peut se tromper avec beaucoup d'assurance : enregistre aussi une classe avec autre chose.
- Si tu entraînes à nouveau, télécharge encore une fois le projet. Les blocs que tu as ajoutés ne sont pas copiés dans le nouveau.
- Si le modèle utilise le micro, la carte s'entend elle-même quand le programme joue un son.

### Le mot d'activation

En téléchargeant **micro:bit V2 (MakeCode)**, tu peux choisir le **mot d'activation** « música », en espagnol. Le projet contient alors le bloc **en entendant « música »**, dans le groupe **Mot**. Il marche en même temps que ton modèle et sans internet.

- Le mot est déjà entraîné et ne peut pas être remplacé par un autre. Pour utiliser les vôtres, voir [Vos propres mots](#vos-propres-mots).
- **Il ne réussit pas toujours.** Lors du test avec une carte, il a entendu 18 fois sur 20. Avec des enregistrements d'autres voix, il a entendu entre 80 et 85 fois sur 100, et a cru l'entendre environ une fois par heure de parole. Ne l'utilise pour rien d'important.
- S'il ne l'entend pas, baisse la confiance minimale ou approche-toi de la carte. S'il s'active tout seul, monte-la à 80.
- La carte écoute tout le temps, mais n'enregistre pas le son et ne l'envoie pas.
- Il utilise environ un tiers du processeur et 50 Ko. Le premier téléchargement est plus long, car MakeCode doit compiler cette partie par internet.
- Dans le simulateur, le bloc ne fait rien : il faut l'essayer sur la carte.

Le réseau a été entraîné avec [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), de MLCommons (CC-BY 4.0).

### Vos propres mots

La carte peut écouter **d'un à trois mots enregistrés par le groupe**. Il faut deux autres modules expérimentaux, que l'administrateur installe dans *Administration > Modules* : **Mots pour micro:bit V2** (`audio_palabras`) et **Mots sur micro:bit V2 (MakeCode)** (`microbit_palabras`). Le premier a besoin de TensorFlow, comme les autres algorithmes avec réseaux.

1. Crée un projet de **sons** avec une classe par mot et une autre appelée **Autres mots**.
2. Dans la classe du mot, ouvre le **Micro** et appuie sur **Enregistrer des mots**. Dis-le plusieurs fois, avec une seconde de silence entre chaque. Chaque fois sera un exemple. Si tu as déjà un long enregistrement, coche **Garder chaque mot de l'enregistrement comme un exemple** avant de l'envoyer.
3. Dans **Autres mots**, enregistre avec **Enregistrer** des conversations, d'autres mots et le bruit de la classe : une demi-minute ou plus.
4. Entraîne avec **Mots pour micro:bit V2** et lis les avertissements de la fiche.
5. Dans **4. Téléchargements**, télécharge **Mots sur micro:bit V2 (MakeCode)** et importe-le dans MakeCode comme les autres.

Ce qui aide à bien marcher :

- **Des mots de trois syllabes ou plus**, qui ne se ressemblent pas.
- **Que les personnes qui utiliseront la carte enregistrent**, au moins 3 fois. Les voix non enregistrées sont beaucoup moins bien reconnues.
- **24 enregistrements ou plus** de chaque mot, en changeant un peu la distance et le volume.

| Bloc | À quoi il sert |
| --- | --- |
| **en entendant** un mot | Faire quelque chose quand la carte le reconnaît |
| **confiance minimale** | Commence à 70 sur 100. Monte-la si elle se déclenche toute seule et baisse-la si elle n'entend pas le mot |
| **confiance de** un mot **maintenant** | Voir comment elle change pendant que tu parles |

Pour mesurer ce que ça donne sur ta carte, fais en sorte que « en entendant » ajoute un à une variable et affiche le nombre. Dis le mot 20 fois et regarde combien elle en compte. Ensuite, laisse la carte 10 minutes dans une conversation sans le dire : tout ce qu'elle compte est une fausse alerte.

Le réseau de départ et les mots de comparaison sont en espagnol. Avec des mots d'autres langues, il peut y avoir plus de fausses alertes.

Il y a [cinq activités toutes prêtes](activities/microbit/README.md), adaptées de celles de CreateAI, avec leur programme prêt à coller.

## Conseils

- Ne choisis que les capteurs nécessaires. Avec moins de colonnes, plus de lignes tiennent et le modèle est plus facile à comprendre.
- Utilise toujours les mêmes capteurs dans un projet : toutes les lignes doivent avoir les mêmes colonnes.
- La plateforme écarte les lignes répétées. Avec des capteurs qui changent peu, comme la température seule, il en restera peu.
- Enregistre chaque classe plusieurs fois, avec des personnes différentes et la carte placée de la même façon.
- La micro:bit V1 ne convient pas : elle n'a ni journal de données, ni micro, ni logo tactile.

## Ton propre CSV avec une colonne « clase »

**Importer** accepte tout CSV avec un en-tête et une colonne appelée `clase` (ou `class`, `classe`, `Klasse`, `klasea`, `etiqueta` ou `label`), à n'importe quelle position. Les classes qui n'existent pas sont créées.
