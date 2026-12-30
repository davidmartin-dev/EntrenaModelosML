# micro:bit kit 3. Better parking

> English version of [3-aparcar.md](../../../actividades/kit-microbit/3-aparcar.md). If the two differ, the Spanish version is the reference.

**Level:** ages 13-16 · **Duration:** 2 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** ultrasonic · **Outputs:** traffic light and buzzer

The assistant does not only look at how far away the car is, but also at how it moves. It follows on from the kit's situation 9, *Aparcar con el oído*, which beeps faster the closer you get.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Stick the sensor on the “wall”, at the height of a shoe box that acts as the car. Mark 20, 100 and 200 cm on the floor.

| Class | How to record it |
| --- | --- |
| **Still** | Car stopped. One round at 20 cm, one at 100 and one at 200 |
| **Coming slowly** | From 200 to 50 cm in 10 seconds |
| **Coming fast** | From 200 to 20 cm in 3 seconds. Stop the recording when you arrive and repeat 10 times |
| **Going away** | From 20 to 200 cm, sometimes slowly and sometimes fast |

- Start moving the car before pressing **A**. When you arrive, press **A** again to stop: a row with the car already still would be in the wrong class.
- With the car still, almost all the rows are the same. Move it a few centimetres between rounds.
- Keep the box facing the sensor: if it turns, the echo is lost and the sensor reads 400.

## Program

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Still, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.ComingSlowly, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.ComingFast, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.GoingAway, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

It mixes both ideas: the model says how the car moves and a rule checks whether it is close.

## Check

Do each movement 5 times, in random order, and write down the answer. The warning takes one to two seconds. How far does the car travel in that time?

## Model or rule?

Here the rule is a tough rival. Try `eco_cambio`: if it is very negative, the car is coming fast. Write the limits by hand and compare the hits with the same test CSV. Is the model worth it?

## Think about it

- What happens if a person crosses? And with a car covered in cloth?
- Would you let a real car brake on its own with this model? What else would you ask of it?

## Going further

- Lower a barrier with the servo when the car is “Coming fast”.
- Record a person walking too and add a class for them.
