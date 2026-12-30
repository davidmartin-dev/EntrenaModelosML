# micro:bit kit 4. Joystick gestures

> English version of [4-joystick.md](../../../actividades/kit-microbit/4-joystick.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-16 · **Duration:** 2 sessions of 50 minutes · **Groups:** 2 · **Sensors:** joystick · **Output:** LED strip (optional)

Each joystick gesture turns on a colour, like the special moves in a video game. It follows on from the kit's situation 10, *Atrapa la moneda*, where the joystick moves the character.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Still** | Without touching it, and also with a finger on it without moving |
| **Circle** | Full turns along the edge, one or more per second. Some rounds in one direction and others in the other |
| **Zigzag** | From side to side, left and right, without stopping |
| **Shake** | Short, quick pushes up and down |

The person making the gesture starts it before someone else presses **A**. Always hold the joystick the same way round.

## Program

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Still, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Circle, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zigzag, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Shake, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Check

One person makes 12 gestures in random order and another, without looking at the hand, guesses them from the colour. Then swap: is it right as often with someone who did not record?

## Model or rule?

To know whether the joystick is to the left, one rule is enough. To recognise a circle you have to see how both axes change over a second. On the model card, look at the variation columns, `joystick_x_var` and `joystick_y_var`: what are they like for each gesture?

## Think about it

- The model does not know the order of the positions, only the mean, the variation, the minimum and the maximum. Can it tell a clockwise circle from an anticlockwise one?
- Which gesture of yours would be confused with “Circle”?

## Going further

- Invent your own gesture and add it as a new class.
- Make a password: two gestures in a row, in order, open a door with the servo.
