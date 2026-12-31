# CyberPi (expérimental)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../cyberpi.md) fait foi.

Une CyberPi de Makeblock peut mesurer avec ses capteurs et créer les lignes d'un projet de **Nombres (capteurs)**. Elle convient seule ou avec n'importe quelle combinaison de modules : tu choisis ceux que tu as. La plateforme prépare le programme et tu le charges avec [mBlock](https://ide.mblock.cc). Pas besoin de programmer. Ensuite, [tu mets le modèle entraîné sur la carte](#mettre-le-modèle-sur-la-carte).

![Fenêtre « Enregistrer avec CyberPi »](../img/guia/fr/23-cyberpi.webp)

Il te faut Chrome ou Edge sur un ordinateur et le câble USB, qui doit rester branché pendant l'enregistrement.

Il y a [quatre activités toutes prêtes](activities/cyberpi/README.md) : une avec la carte seule, deux avec les capteurs des kits et une avec la Smart Camera.

## Enregistrer les données

1. Crée les classes du projet. Le programme les contient : si tu les changes ensuite, télécharge-le à nouveau.
2. Appuie sur l'icône de la carte, **Enregistrer avec CyberPi**, coche tes capteurs et écris combien tu en as de chaque.
3. Télécharge le **programme** (`.mblock`) et le **lecteur** (`lector.html`). Le lecteur sert pour tous les projets.
4. Sur ide.mblock.cc, ouvre le `.mblock` depuis l'ordinateur et envoie-le sur la carte en mode **Téléverser**.
5. Dans mBlock, déconnecte la carte ou ferme l'onglet, sans enlever le câble.
6. **Avant d'enregistrer**, ouvre `lector.html` d'un double-clic, appuie sur **Connecter** et choisis le port. La carte peut redémarrer à la connexion, et elle perd alors les lignes qu'elle avait.
7. Sur la carte :

   | Commande | Ce qu'elle fait |
   | --- | --- |
   | **A** | Change de page dans l'écran des capteurs et passe à celui d'enregistrement. De là, revient aux capteurs |
   | **Joystick**, vers le haut ou le bas | Change de classe |
   | **B** | Enregistre 10 lignes, une par seconde. Garde-le appuyé pour arrêter |
   | **Joystick**, vers la droite | Envoie à nouveau toutes les lignes, si le lecteur signale qu'il en manque |

8. Dans le lecteur, appuie sur **Enregistrer le CSV**. Dans le projet, appuie sur **Importer** et choisis ce fichier. Chaque ligne va dans sa classe.

**Vérifie les capteurs avant d'enregistrer.** Un capteur non branché indique 0, comme un capteur qui mesure 0, et la carte ne peut pas les distinguer. Touche-les ou couvre-les et regarde si leur valeur change. Si elle affiche `FALLA`, cette carte ne peut pas lire le capteur : télécharge le programme sans lui.

**Les lignes répétées sont écartées à l'importation.** Avec des capteurs qui ne changent presque pas (température, humidité), il peut en rester peu. Varie un peu la situation pendant l'enregistrement.

## Ce que mesure chaque capteur

Chaque ligne résume une seconde. Les capteurs rapides sont lus 50 fois, et les autres se partagent le temps restant.

| Capteur | Colonnes |
| --- | --- |
| Accéléromètre | Pour chaque axe : moyenne, variation, minimum et maximum (`acel_x_media`, `acel_x_var`…), en m/s². Et la force totale : `acel_fuerza_media` et `acel_fuerza_var` |
| Gyroscope | Pour chaque axe : `giro_x_media` et `giro_x_var`… |
| Inclinaison | `cabeceo` et `balanceo`, en degrés |
| Lumière et volume de la carte | `luz_placa`, `volumen_media` et `volumen_max` (de 0 à 100) |
| Distance, ultrasons, lumière, température, humidité du sol, flamme, curseur | Une colonne avec la moyenne |
| Humiture | `aire_temp` y `aire_humedad` |
| Gaz (MQ2), aimant, présence, bouton, tactile | 1 s'il s'est passé quelque chose pendant cette seconde |
| Son | `sonido_media` y `sonido_max` |
| Joystick, angle, couleur, ligne, mouvement et capteur de sciences | Une colonne par donnée |
| Smart Camera | Si elle voit la couleur apprise (`cam_visto`), où (`cam_x`, `cam_y`) et sa taille (`cam_ancho`, `cam_alto`). Elle n'enregistre pas de photos |
| mBot2 | Vitesse de chaque roue |

Avec deux modules identiques, les colonnes du second finissent par `_2`. Le maximum est de 60 colonnes.

Avec la Smart Camera, dans l'écran des capteurs, place devant elle un objet de couleur vive et appuie sur **B** pour qu'elle l'apprenne.

## Mettre le modèle sur la carte

La carte mesure avec ses capteurs et répond toute seule, sans ordinateur ni internet. Il faut le module expérimental **CyberPi (mBlock)** (`cyberpi_mblock`), que l'administration installe dans *Administration > Modules*.

1. Entraîne avec n'importe quel algorithme de nombres. **Arbre de décision** et **Forêt aléatoire** sont ceux qui prennent le moins de place.
2. Dans **4. Téléchargements**, cherche **CyberPi (mBlock)**, choisis **Python** et télécharge le `.mblock`. Pour programmer avec des blocs, va à [Avec des blocs](#avec-des-blocs).
3. Ouvre-le sur ide.mblock.cc et envoie-le sur la carte en mode **Téléverser**. Les capteurs doivent être les mêmes que pendant l'enregistrement.
4. Chaque seconde, l'écran affiche la classe et les pourcentages, et les lumières changent de couleur avec la classe. Si le pourcentage n'atteint pas 60 %, il affiche `NO LO SE`.

Garde **A** appuyé pour voir les capteurs en direct, et appuie à nouveau sur **A** pour continuer. Avec la Smart Camera, montre-lui la couleur à ce moment-là avec **B**.

### Changer ce qu'il fait

Au début du programme se trouve la partie que les élèves peuvent modifier :

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] est ce qui vient d'être mesuré
```

`al_empezar` s'exécute au changement de classe, et `en_cada_medida`, chaque seconde. `"?"` veut dire « je ne sais pas ». S'il y a une erreur dans cette partie, l'écran l'affiche et le programme recommence au bout de cinq secondes.

### Avec des blocs

Choisis **Blocs** au téléchargement. Le `.zip` contient l'extension (`emml_modelo.mext`), le modèle sous forme de texte (`modele.txt`), un programme d'exemple et un LEEME avec les noms des classes et des colonnes.

1. **Une fois par compte Makeblock :** sur [ext.mblock.cc](https://ext.mblock.cc), appuie sur **Import data**, choisis `emml_modelo.mext` et appuie sur **Preview**. L'extension est la même pour tous les modèles.
2. Choisis la CyberPi et le mode **Téléverser**. Au début, place **utiliser le modèle** et colle dedans tout le texte de `modele.txt`. Le bloc devient très large : c'est normal.
3. Dans un **répéter indéfiniment**, place **mesurer et décider** et **montrer la réponse à l'écran**. Téléverse-le.

| Bloc | À quoi il sert |
| --- | --- |
| **utiliser le modèle** | Lit le modèle et attend que ses capteurs répondent |
| **mesurer et décider** | Mesure pendant une seconde et choisit la classe |
| **classe reconnue**, **la classe est… ?** | La réponse. `?` veut dire « je ne sais pas » |
| **… vient de commencer ?** | Vrai seulement pour la mesure où la classe change |
| **certitude**, **pourcentage de…** | De 0 à 100 |
| **valeur mesurée de…** | Ce que cette colonne a mesuré |
| **confiance minimale** | En dessous, la réponse est « je ne sais pas ». Commence à 60 |
| **montrer la réponse**, **envoyer la mesure par le câble** | À l'écran, ou vers `lector.html` |

Si tu entraînes à nouveau, colle le nouveau texte : le reste du programme convient toujours. Tant que l'extension n'est pas publiée, il faut la charger dans chaque projet et elle ne marche pas sans le compte où elle a été installée. `exemple.mblock` s'ouvre bien dans la fenêtre de **Preview**. Le texte peut occuper 24 Ko au maximum. Un arbre occupe moins de 1 Ko.

### Vérifier qu'elle répond comme la plateforme

Ouvre `lector.html`, connecte la carte et laisse-la mesurer. Le CSV contient la classe choisie par la carte, sans tenir compte de la certitude minimale. Avec les blocs, il faut **envoyer la mesure par le câble**. Envoie-le dans **3. Tests** : le modèle doit réussir 100 % des lignes, car la « clase » est la réponse de la carte.

### Limites

- Le programme entier occupe 60 Ko au maximum. S'il ne tient pas, le téléchargement le dit. Une forêt de 50 arbres avec 450 lignes très mélangées occupe environ 50 Ko. **Plus proches voisins** garde toutes les lignes et c'est celui qui se remplit le plus vite.
- Si tu changes les noms ou l'ordre des colonnes, le téléchargement est impossible.
- Elle répond une à deux secondes après ce qui se passe.

## Ce qui a été testé sur une vraie carte

Avec le firmware 44.01.016 : le câble, et les modules de distance, lumière, température, Humiture, humidité du sol, flamme, aimant, joystick, curseur et MQ2. Les autres sont lus comme l'indique la documentation de Makeblock, mais restent à tester. Le programme Python avec le modèle a aussi été testé sur la carte. Les blocs également, dans mBlock sur le web.
