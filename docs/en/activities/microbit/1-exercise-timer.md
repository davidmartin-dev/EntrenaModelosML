# micro:bit 1. Exercise timer

> English version of [1-temporizador-ejercicio.md](../../../actividades/microbit/1-temporizador-ejercicio.md). If the two differ, the Spanish version is the reference.

**Level:** 1st-2nd ESO (ages 12-14) · **Duration:** 2 sessions of 50 minutes · **Groups:** of 2 or 3 · **Sensors:** accelerometer

The board goes on the wrist, knows whether you are moving and counts the seconds of exercise and rest. Adapted from [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), by the Micro:bit Educational Foundation.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Exercise** | Running on the spot, star jumps and brisk walking: one run of 10 rows of each |
| **No exercise** | Without moving: standing, with the arm resting and with the palm up. One run of each position |

Board on the wrist, always the same one and with the logo facing the same way.

## Program

```javascript
let exercise = 0
let rest = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Exercise, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Exercise, function (duration) {
    basic.clearScreen()
    exercise += duration
})
miModelo.alEmpezar(ClaseML.NoExercise, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.NoExercise, function (duration) {
    basic.clearScreen()
    rest += duration
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(exercise / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(rest / 1000))
})
```

- Button **A** shows the seconds of exercise and **B** the seconds of rest. The reset button, on the back of the board, sets them to zero.
- Time is added **when each class ends**. To see the exercise time, stop before pressing A.
- With two classes and a minimum confidence of 50, the board never answers “I don't know” and no time is lost.
- With 2 equal measurements, a single second does not break the count. The board takes about two seconds to change face.

## Check

Reset the board, exercise for 30 seconds with a stopwatch, keep still for 5 seconds and press A. Write down the number and repeat three times. How far is it from 30?

## To think about

- On the model card, what does the tree ask first? Could you write that rule yourself without machine learning?
- Give the board to someone else. Does it still work? And on the ankle?
- What happens if you do squats and have not recorded them?

## Going further

- Record rows from another person in the group, train again and repeat the check.
- Play a melody when it reaches 60 seconds.
