# Kit Arduino UNO R4 WiFi (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../kit-arduino.md) fait foi.

L'Arduino UNO R4 WiFi, avec la carte d'extension et les modules du kit scolaire, peut mesurer et créer les lignes d'un projet de **Nombres (capteurs)**. Pas besoin de programmer. Les lignes sont enregistrées sur la carte, on peut donc mesurer loin de l'ordinateur.

![Fenêtre « Enregistrer avec le kit Arduino »](../img/guia/fr/24-kit-arduino.webp)

Il te faut un ordinateur avec l'[IDE Arduino](https://www.arduino.cc/en/software), Chrome ou Edge et un câble USB de données.

Il y a [quatre activités toutes prêtes](activities/kit-arduino/README.md) pour le collège et le lycée.

## Enregistrer les données

1. Crée les classes du projet. Le programme les contient : si tu les changes ensuite, télécharge-le à nouveau.
2. Appuie sur l'icône de la carte avec « +kit », **Enregistrer avec le kit Arduino**, coche les capteurs que tu as et télécharge le `.zip`. Décompresse-le.
3. Ouvre `conexiones.html` et branche chaque module sur son port, la carte sans courant. On peut l'imprimer.
4. Installe les bibliothèques de la liste, ouvre `datos_kit_arduino.ino` et téléverse-le sur la carte. Ferme le moniteur série.
5. Ouvre `lector.html` d'un double-clic et appuie sur **Connecter**. Touche ou couvre chaque capteur et regarde s'il change sur le graphique.
6. Choisis la classe et enregistre. Chaque enregistrement fait 10 lignes, une par seconde. On peut le faire depuis la page ou sur la carte :

   | Module | Ce qu'elle fait |
   | --- | --- |
   | **Potentiomètre** (A1) | Choisit la classe |
   | **Bouton-poussoir** (D2) | Enregistre 10 lignes. Si tu appuies à nouveau, il s'arrête |
   | **Écran OLED** (I2C) | Affiche la classe, les lignes enregistrées et les mesures |
   | **Led** (D3) et **buzzer** (D5) | Signalent le début et la fin |

7. Appuie sur **Enregistrer le CSV**. Dans le projet, appuie sur **Importer** et choisis ce fichier. Chaque ligne va dans sa classe.

Les modules du tableau sont facultatifs. Si tu n'as pas le potentiomètre ou le bouton-poussoir, **décoche-les** au téléchargement : un bouton non branché peut donner de fausses pressions. La matrice de la carte affiche le numéro de la classe, et une croix s'il manque un capteur.

![Lecteur de données de la carte](../img/guia/fr/25-lector-placa.webp)

## Mesurer loin de l'ordinateur

Alimente la carte avec une batterie USB et enregistre avec le potentiomètre et le bouton-poussoir. Au retour, branche le câble et ouvre `lector.html` : les lignes apparaissent toutes seules. Après avoir enregistré le CSV, appuie sur **Effacer la carte** pour faire de la place.

- Les lignes restent sur la carte même si on l'éteint ou si on enlève le câble.
- Avec l'accéléromètre, il en tient 272. Avec les cinq capteurs, 177. La fenêtre de téléchargement dit combien il en tient avec ceux que tu choisis.
- Si tu téléverses un programme avec d'autres capteurs ou d'autres classes, les lignes précédentes sont effacées au début de l'enregistrement. Garde-les avant.

## Ce que mesure chaque capteur

Chaque ligne résume une seconde, avec 50 lectures.

| Capteur | Port | Colonnes |
| --- | --- | --- |
| Accéléromètre | I2C | Pour chaque axe : moyenne, variation, minimum et maximum (`eje_x_media`, `eje_x_var`…), en m/s². Et la force totale : `eje_total_media` et `eje_total_var` |
| Son | A2 | `ruido_media`, `ruido_var` et `ruido_max`, de 0 à 1023 : de combien le signal monte et descend toutes les 20 millisecondes |
| Son par hauteur | A2 | Dix colonnes `bandas_`, expliquées [plus bas](#reconnaître-des-sons) |
| Lumière | A0 | `brillo_media` et `brillo_var`, de 0 à 1023 |
| Température et humidité | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Pression | I2C | `presion_aire` (hPa) |

- **Le son (bruit) n'est que le niveau.** Il dit s'il y a du silence ou du vacarme. Pour savoir ce qui sonne, utilise le son par hauteur.
- **Si l'accéléromètre, la pression ou la température ne répondent pas,** la carte le dit et n'enregistre pas. Pour la lumière et le son, elle ne peut pas le savoir : vérifie-les sur le graphique.
- **Les lignes répétées sont écartées à l'importation.** La température, l'humidité et la pression changent lentement : utilise-les avec d'autres capteurs.

## Reconnaître des sons

**Son par hauteur (grave ou aigu)** utilise le même module de son, sur A2. Chaque seconde, il mesure quelle part de ce qui sonne est grave et quelle part est aiguë. Il n'enregistre pas et ne garde pas le son : sur la carte et dans le CSV, il ne reste que ces nombres.

| Colonnes | Ce qu'elles disent |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Pourcentage du son dans chaque zone. Leur somme est 100. Les coupures sont proches de 400, 750, 1400, 2300 et 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Force moyenne, maximale et variation, en décibels de la carte (ce ne sont pas ceux d'un sonomètre) |
| `bandas_sonando` | Pourcentage de la seconde qui sonne presque aussi fort que le maximum : peu pour un claquement de mains, beaucoup pour un long coup de sifflet |

Pour que ça marche bien :

- **Choisis des sons bien différents**, comme claquement de mains, sifflet, voix et silence. Deux mots ne se distinguent pas.
- **Répète le son pendant tout l'enregistrement.** Ce sont 10 lignes, une par seconde : tape dans tes mains une fois ou plus à chaque seconde.
- **Enregistre 30 lignes ou plus par classe**, de près et de loin, et avec plus d'une personne.
- **Ajoute une classe « bruit de classe »** avec ce qu'on entend d'habitude : chaises, pas et gens qui parlent. Sans elle, la carte confond le bruit avec l'un des sons.
- **La réponse arrive une à deux secondes plus tard.** Un son très court peut être coupé entre deux mesures.

Avec ce capteur, le programme du modèle ne bipe pas au changement de classe, car il s'entendrait lui-même. Utilise la led.

## Mettre le modèle sur la carte

La carte mesure et répond toute seule, sans ordinateur ni internet. Il faut deux modules expérimentaux, que l'administration installe dans *Administration > Modules* : **Arbre pour le kit Arduino** (`numeros_kit_arduino`) et **Kit Arduino UNO R4 WiFi** (`kit_arduino`).

1. Dans **2. Générer le modèle**, entraîne avec **Arbre pour le kit Arduino**. La fiche dit combien il occupe sur la carte et signale les problèmes des données. Les autres algorithmes de nombres conviennent aussi.
2. Dans **4. Téléchargements**, télécharge **Kit Arduino UNO R4 WiFi** et décompresse-le.
3. Avec les mêmes modules branchés, téléverse sur la carte le programme `kit_….ino`. Il utilise les mêmes bibliothèques que l'enregistrement.

Chaque seconde, la matrice affiche le numéro de la classe, ou un point d'interrogation si la certitude est inférieure à 60 %. L'écran affiche le nom et les pourcentages. Quand la classe change, la led s'allume et le buzzer sonne.

### Changer ce qu'il fait

Au début du programme se trouve **ta partie** :

| Quoi | À quoi ça sert |
| --- | --- |
| `SEGURIDAD` | Pourcentage au-dessous duquel la réponse est « je ne sais pas » |
| `alEmpezar(clase)` | S'exécute une fois quand la classe change. Chaque classe a sa place : `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | S'exécute chaque seconde. `valorDe("brillo_media")` donne ce qu'a mesuré un capteur |

### Vérifier qu'elle répond comme la plateforme

![Page qui montre ce que reconnaît la carte](../img/guia/fr/65-placa-reconoce.webp)

1. Ouvre le `lector.html` de ce téléchargement et connecte la carte. Tu verras la classe, les pourcentages et les mesures.
2. Bouge la carte ou change ce qu'elle mesure pendant une minute et enregistre le CSV. Il contient la classe choisie par la carte.
3. Envoie-le dans **3. Tests** : le total doit être de 100 %. Ce pourcentage dit que les deux calculs sont identiques, pas que le modèle a raison.

## Si quelque chose ne marche pas

| Ce qui se passe | Que faire |
| --- | --- |
| La carte ne répond pas | Vérifie que tu as téléversé le programme du projet et choisi son port |
| Impossible d'ouvrir le port | Ferme le moniteur série et les autres onglets avec le lecteur |
| Il manque une bibliothèque au téléversement | Installe-la depuis *Outils > Gérer les bibliothèques*, avec ses dépendances |
| La matrice affiche une croix | Un capteur ne répond pas. L'écran et le lecteur disent lequel |
| La carte répond toujours la même chose | Vérifie sur le graphique que les mesures changent et que chaque module est sur son port |
| Il manque des lignes | Appuie sur **Relire** |

## Ce qui a été testé

L'enregistrement des données et le programme avec le modèle sont validés sur une vraie Arduino. Sur une carte simulée, le modèle donne les mêmes réponses que la plateforme avec les cinq algorithmes. Sur la carte, la lumière, le son, le potentiomètre, le bouton-poussoir, l'accéléromètre et l'écran répondent, et la mémoire est conservée. La température et l'humidité ainsi que la pression restent à tester.

Le son par hauteur est validé sur une vraie Arduino, et sur la carte simulée il reconnaît la même chose que la plateforme. Sur l'ordinateur, avec des enregistrements d'internet que le modèle n'avait pas entendus et le micro imité, il a réussi en moyenne environ 9 fois sur 10 entre quatre sons (coups ou claquements de mains, alarme ou sirène, rires et silence).
