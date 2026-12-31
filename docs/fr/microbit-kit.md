# Kit micro:bit V2 (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../kit-microbit.md) fait foi.

La micro:bit V2, avec sa carte d'extension et les modules du kit scolaire, peut mesurer et créer les lignes d'un projet de **Nombres (capteurs)**. Pas besoin de programmer. On peut mélanger les modules du kit et les capteurs déjà présents sur la carte.

![Fenêtre « Enregistrer avec le kit micro:bit »](../img/guia/fr/26-kit-microbit.webp)

Il te faut un ordinateur avec Chrome ou Edge, un câble USB de données et les piles de la carte d'extension. Si tu n'utilises que les capteurs de la carte elle-même, [Enregistrer avec micro:bit](microbit.md) convient aussi.

Il y a [cinq activités toutes prêtes](activities/kit-microbit/README.md) pour le collège et le lycée.

## Enregistrer les données

1. Crée les classes du projet. Le programme les contient : si tu les changes ensuite, télécharge-le à nouveau.
2. Appuie sur l'icône de la carte avec « +kit », **Enregistrer avec le kit micro:bit**, coche les modules et les capteurs, et télécharge le `.zip`. Décompresse-le.
3. Ouvre `conexiones.html` et branche chaque module comme l'indique le tableau, la carte d'extension éteinte et sans le câble USB. On peut l'imprimer.
4. Allume la carte d'extension avec ses piles.
5. Sur [makecode.microbit.org](https://makecode.microbit.org), appuie sur **Importer > Importer un fichier**, choisis le `.mkcd` et télécharge-le sur la carte. Ensuite, **ferme cet onglet** : s'il reste ouvert, il garde les données du câble.
6. Ouvre `lector.html` d'un double-clic et appuie sur **Connecter**. Utilise chaque capteur et regarde s'il change sur le graphique.
7. Choisis la classe et enregistre. Chaque enregistrement fait 10 lignes, une par seconde. On peut le faire depuis la page ou avec les boutons :

   | Bouton | Ce qu'elle fait |
   | --- | --- |
   | **B** | Change de classe. L'écran affiche son numéro |
   | **A** | Enregistre 10 lignes. Si tu appuies à nouveau, il s'arrête |
   | **A+B**, deux fois de suite | Efface ce qui est enregistré sur la carte |

8. Appuie sur **Enregistrer le CSV**. Dans le projet, appuie sur **Importer** et choisis ce fichier. Chaque ligne va dans sa classe.

## Mesurer loin de l'ordinateur

Les piles suffisent. Les lignes sont enregistrées sur la carte et y restent même si on l'éteint. Au retour, branche le câble et ouvre `lector.html` : elles apparaissent toutes seules. Elles sont aussi dans le fichier `MY_DATA.HTM` du lecteur MICROBIT.

- La fenêtre de téléchargement dit combien de lignes tiennent, à peu près : environ 1 900 avec neuf colonnes.
- **Charger un autre programme sur la carte efface les lignes.** Garde-les avant.

## Où va chaque module

Avec l'écran allumé, la micro:bit laisse libres trois broches analogiques (P0, P1 et P2) et cinq numériques (P16, P15, P14, P13 et P8). Le programme les répartit dans l'ordre. Si tout ne tient pas, la fenêtre le dit.

- Le signal va à la broche du tableau, **VCC à 3V3** et **GND à GND**. N'utilise pas 5 V : cela peut abîmer la micro:bit.
- **Mets les piles** même quand la carte est branchée en USB. Lors des tests, les modules ne mesuraient bien qu'avec elles.
- Utilise la même alimentation pour enregistrer et pour reconnaître.

## Ce que mesure chaque module

Chaque ligne résume une seconde, avec 50 lectures (10 pour les ultrasons).

| Module | Broches | Colonnes |
| --- | --- | --- |
| Joystick (sans son bouton) | 2 analogiques | Pour chaque axe : moyenne, variation, minimum et maximum (`joystick_x_media`…) |
| Humidité de la terre, lumière LDR, température NTC, lumière ambiante, ultraviolets, niveau d'eau, vapeur, potentiomètre | 1 analogique | `_media` et `_var`, de 0 à 1023 (`tierra_media`, `ldr_var`…) |
| Vibration et force | 1 analogique | `_media`, `_var` et `_max`, de 0 à 1023 (`vibracion_max`, `apriete_media`…) |
| Ultrasons | 2 numériques | `eco_media`, `eco_min` et `eco_max`, en centimètres, et `eco_cambio` : négatif si quelque chose s'approche. Sans écho, 400 |
| Reed, barrière, tactile, Hall, suiveur de ligne, obstacle, présence, fin de course | 1 numérique | `_si` : pourcentage de la seconde avec signal. `_cambios` : combien de fois il a changé |

Les capteurs de la carte donnent les mêmes colonnes que dans [Enregistrer avec micro:bit](microbit.md).

- **La carte ne sait pas si un module est branché.** Une broche libre donne des nombres qui dansent. Vérifie-les sur le graphique avant d'enregistrer.
- **Pour certains modules oui/non, le signal est inversé** (100 quand il ne se passe rien). Pour le modèle, c'est pareil.
- **Un module oui/non, tout seul, n'a pas besoin d'un modèle :** un « si… alors » suffit. Utilise-le avec d'autres capteurs.
- **Il manque exprès** la température LM35 et le gaz MQ-2, qui demandent plus de 3,3 V, la flamme, par sécurité, et le micro du kit, car celui de la carte est meilleur.

## Reconnaître des sons

**Microphone, par hauteur (grave ou aigu)** fait partie des capteurs de la carte elle-même et n'utilise pas de broches. Chaque seconde, il mesure quelle part de ce qui sonne est grave et quelle part est aiguë. Il n'enregistre pas et ne garde pas le son : sur la carte et dans le CSV, il ne reste que ces nombres, de 0 à 100.

| Colonnes | Ce qu'elles disent |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Pourcentage du son dans chaque zone. Les coupures sont proches de 400, 750, 1400, 2200 et 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Force moyenne, maximale et variation, en décibels de la carte (ce ne sont pas ceux d'un sonomètre) |
| `tonos_sonando` | Pourcentage de la seconde qui sonne presque aussi fort que le maximum : peu pour un claquement de mains, beaucoup pour un long coup de sifflet |

Pour que ça marche bien :

- **Choisis des sons bien différents**, comme claquement de mains, sifflet, voix et silence. Pour les mots, il y a [vos propres mots](microbit.md#vos-propres-mots), un autre type de projet.
- **Répète le son pendant tout l'enregistrement.** Ce sont 10 lignes, une par seconde : tape dans tes mains une fois ou plus à chaque seconde.
- **Enregistre 30 lignes ou plus par classe**, de près et de loin, et avec plus d'une personne.
- **Ajoute une classe « bruit de classe »** avec ce qu'on entend d'habitude : chaises, pas et gens qui parlent. Sans elle, la carte confond le bruit avec l'un des sons.
- **La réponse arrive une à deux secondes plus tard.** Un son très court peut être coupé entre deux mesures.
- **Le simulateur de MakeCode donne 0 dans ces colonnes.** Essaie-le sur la carte.

## Mettre le modèle sur la carte

La carte mesure, décide et actionne les sorties du kit toute seule, sans ordinateur ni internet. Il faut deux modules expérimentaux, que l'administration installe dans *Administration > Modules* : **Arbre pour le kit micro:bit** (`numeros_kit_microbit`) et **Kit micro:bit V2** (`kit_microbit`).

1. Dans **2. Générer le modèle**, entraîne avec **Arbre pour le kit micro:bit**. La fiche dit combien il occupe sur la carte et signale les problèmes des données. Les autres algorithmes utilisent des décimales et ne conviennent pas à ce téléchargement.
2. Dans **4. Téléchargements**, télécharge **Kit scolaire micro:bit** et décompresse-le.
3. Ouvre `conexiones.html`. Laisse les capteurs sur les mêmes broches et ajoute les sorties que tu veux.
4. Importe le `.mkcd` dans MakeCode, télécharge-le sur la carte et allume les piles.
5. Appuie sur le bouton **A** : la carte teste les sorties une par une.

L'écran affiche le numéro de la classe, ou « ? » si la confiance est inférieure à 60 %. Les trois premières classes allument aussi le rouge, le jaune et le vert du feu tricolore.

### Les sorties

Elles utilisent les broches laissées libres par les capteurs, elles changent donc d'un projet à l'autre. Le tableau de `conexiones.html` dit lesquelles.

| Sortie | Broches | Courant (fil rouge) | Bloc |
| --- | --- | --- | --- |
| Servo | Connecteurs S1 à S8 de la carte d'extension | VIN | **déplacer le servo** à un certain nombre de degrés |
| Feu tricolore | 3 | Aucun | **feu tricolore** : une lumière |
| Ruban de 30 leds | 1 | VIN | **ruban** : allumer des leds d'une couleur |
| Buzzer passif | 1 | 3V3 | **biper**, et les blocs de musique de MakeCode |

- On réserve d'abord la place du feu tricolore, puis celle du buzzer et enfin celle du ruban. Si l'une ne tient pas, son bloc n'apparaît pas : utilise moins de capteurs.
- **biper** sonne aussi dans le haut-parleur de la carte, même sans buzzer.
- Si le modèle utilise le micro, la carte entend ses propres bips et le bruit du servo.

### Les blocs du modèle

Dans **Mon modèle**, il y a **quand commence** et **quand se termine** une classe, **est détecté**, **classe reconnue**, **votes**, **mesure de** une colonne, **confiance minimale** et **changer de classe après 2 mesures égales**. Par exemple, pour ouvrir une porte : **quand commence** « près », **déplacer le servo** S8 à 90 degrés.

### Vérifier qu'elle répond comme la plateforme

![Page qui montre ce que reconnaît la carte](../img/guia/fr/65-placa-reconoce.webp)

1. Ferme l'onglet de MakeCode, ouvre le `lector.html` de ce téléchargement et connecte la carte. Tu verras la classe, les pourcentages et les mesures.
2. Change ce que mesurent les capteurs pendant une minute et enregistre le CSV. Il contient la classe choisie par la carte.
3. Envoie-le dans **3. Tests** : le total doit être de 100 %. Ce pourcentage dit que les deux calculs sont identiques, pas que le modèle a raison.

## Si quelque chose ne marche pas

| Ce qui se passe | Que faire |
| --- | --- |
| La carte ne répond pas | Vérifie que tu as chargé le programme du projet et choisi son port |
| Impossible d'ouvrir le port, ou il manque beaucoup de lignes | Ferme l'onglet de MakeCode et les autres onglets avec le lecteur |
| Un module ne change pas sur le graphique | Vérifie les piles de la carte d'extension et les trois fils du module |
| L'écran affiche une tête de mort | La mémoire est pleine : enregistre le CSV et efface la carte |
| Il manque des lignes | Appuie sur **Relire** |
| Le servo ou le ruban ne font rien avec le bouton A | Leur fil rouge va à VIN, et les piles doivent être allumées |
| La carte répond toujours la même chose | Vérifie sur le graphique que les mesures changent et que chaque capteur est sur sa broche |

## Ce qui a été testé

L'enregistrement des données, le programme avec le modèle et les sorties sont validés sur une vraie micro:bit. L'humidité de la terre, la LDR, la vibration, la force, les ultrasons et le joystick y ont bien mesuré. Avec le programme de test précédent, le Reed n'a pas donné de signal et la NTC a à peine changé : il n'est pas confirmé qu'ils marchent maintenant. Les autres modules n'ont pas été testés un par un.

Le micro par hauteur est aussi validé sur une vraie micro:bit. Sur l'ordinateur, avec des enregistrements d'internet que le modèle n'avait pas entendus, il a réussi en moyenne environ 9 fois sur 10 entre quatre sons (coups ou claquements de mains, alarme ou sirène, rires et silence).
