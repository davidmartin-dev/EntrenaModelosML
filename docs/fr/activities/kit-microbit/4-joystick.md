# Kit micro:bit 4. Des gestes avec le joystick

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/4-joystick.md) fait foi.

**Niveau :** 5e-2de · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 · **Capteurs :** joystick · **Sortie :** ruban de leds (facultatif)

Chaque geste avec le joystick allume une couleur, comme les combos d'un jeu vidéo. Il prolonge la situation 10 du kit, *Atrapa la moneda*, où le joystick déplace le personnage.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Immobile** | Sans le toucher, et aussi avec le doigt posé dessus sans le bouger |
| **Cercle** | Des tours complets par le bord, un ou plus par seconde. Certaines séries dans un sens et d'autres dans l'autre |
| **Zigzag** | D'un côté à l'autre, gauche et droite, sans arrêt |
| **Secousse** | Des coups courts et rapides vers le haut et vers le bas |

La personne qui enregistre fait déjà le geste avant que quelqu'un d'autre appuie sur **A**. Tiens toujours le joystick dans la même position.

## Programme

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Immobile, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Cercle, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zigzag, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Secousse, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Vérification

Une personne fait 12 gestes dans le désordre et une autre, sans regarder la main, les devine à la couleur. Ensuite, changez de personne : réussit-il aussi bien avec quelqu'un qui n'a pas enregistré ?

## Modèle ou règle ?

Pour savoir si le joystick est à gauche, une règle suffit. Pour reconnaître un cercle, il faut voir comment changent les deux axes pendant une seconde. Regardez dans la fiche les colonnes de variation, `joystick_x_var` et `joystick_y_var` : comment sont-elles pour chaque geste ?

## Pour réfléchir

- Le modèle ne connaît pas l'ordre des positions, seulement la moyenne, la variation, le minimum et le maximum. Peut-il distinguer un cercle vers la droite d'un cercle vers la gauche ?
- Lequel de tes gestes se confondrait avec « Cercle » ?

## Pour aller plus loin

- Invente un geste à toi et ajoute-le comme nouvelle classe.
- Fais un mot de passe : deux gestes de suite, dans l'ordre, ouvrent une porte avec le servo.
