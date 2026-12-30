# micro:bit kit 2. The box that knows who touches it

> English version of [2-caja.md](../../../actividades/kit-microbit/2-caja.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-15 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** the board's accelerometer, vibration and LDR light · **Outputs:** traffic light and buzzer

The box can tell whether it is moved, knocked or opened, and only sets off the alarm when it should. It follows on from the kit's situation 5, *Sistema de alarma para una caja secreta*, which warns with a magnet and a Reed sensor.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Use a box you cannot see through, with a lid. Inside go the board with its batteries, the vibration sensor stuck to the bottom and the LDR facing the lid. The traffic light sticks out through a hole.

| Class | How to record it |
| --- | --- |
| **At rest** | Closed and still. One round with someone walking nearby or leaning on the table |
| **Moved** | Closed and in the hand: lift it, turn it and carry it around without stopping |
| **Knocked** | Closed, with soft knocks of the knuckles, one or more per second |
| **Open** | Lid off. One round with a lot of light, one with little and one putting a hand in |

Record from the reader, with the cable through a hole: with the box closed you cannot reach the buttons.

## Program

```javascript
let times = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.AtRest, function () {
    basic.showNumber(times)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.Moved, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.Knocked, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Open, function () {
    times += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Check

One person does 12 actions in random order and the others, without looking, say what it was from the traffic light and the beeps. Then leave it for ten minutes on a table with people working: how many false alarms does it give?

## Model or rule?

To know whether it is open, one sensor and an “if... then” are enough. What about telling a knock from a movement? Look at both classes on the chart and try to write the rule.

## Think about it

- What happens if someone opens it in the dark?
- Which is worse for this box, a false alarm or a theft without a warning? Would you change the minimum confidence?

## Going further

- Add the Reed sensor with the magnet on the lid. First check on the chart that it changes: in our tests it did not always respond.
- Move a latch with the servo when the box is “At rest”.
