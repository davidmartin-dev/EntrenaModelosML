# CyberPi 4. Des ordres avec un objet de couleur

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/cyberpi/4-ordenes-color.md) fait foi.

**Niveau :** de la 3e au lycée · **Durée :** 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** Smart Camera

La caméra suit un objet de couleur vive et la carte comprend où tu le places : à gauche, à droite ou près. Cela sert à donner des ordres sans rien toucher.

> **Non testé avec une vraie caméra.** Essaie-la avant de l'emmener en classe.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

La caméra n'envoie pas l'image. Elle dit seulement si elle voit la couleur (`cam_visto`), où (`cam_x`, `cam_y`) et sa taille (`cam_ancho`, `cam_alto`). Cela suffit pour cette activité et aucune photo de personne n'est conservée.

Avant d'enregistrer, dans l'écran des capteurs, place l'objet devant la caméra et appuie sur **B** pour qu'elle apprenne la couleur. Utilise toujours le même objet et laisse la caméra fixe.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Gauche** | L'objet à gauche de l'image, à plusieurs hauteurs et distances |
| **Droite** | La même chose, à droite |
| **Près** | L'objet au centre et très près de la caméra |
| **Rien** | Sans objet, et l'objet au centre mais loin |

## Programme en Python

Pour cette fiche, utilise Python : l'écran des capteurs permet de montrer à nouveau la couleur. Garde **A** appuyé jusqu'à ce qu'il apparaisse, appuie sur **B** avec l'objet devant et sors avec **A**.

```python
def al_empezar(clase):
    if clase == "Gauche":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Droite":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Pres":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Vérification

Fais 5 fois chaque ordre, dans le désordre. Recommence avec une autre lumière et un autre fond. Qu'est-ce qui échoue en premier, le modèle ou la caméra ? Regarde `cam_visto` dans l'écran des capteurs pour le savoir.

## Pour réfléchir

- Pourrais-tu écrire les règles à la main avec `cam_x` ? Que gagne-t-on à entraîner un modèle ?
- Si quelqu'un porte un t-shirt de la même couleur, que se passe-t-il ?
- Cette caméra ne distingue pas un chien d'un chat. Quelles données faudrait-il pour cela ?

## Pour aller plus loin

- Avec un mBot2, fais que chaque ordre bouge les roues. Pose le robot sur une boîte la première fois, pour qu'il ne tombe pas.
- Ajoute « Haut » et « Bas ».
