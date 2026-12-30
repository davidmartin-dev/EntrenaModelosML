# micro:bit 2. Activity timer

> English version of [2-temporizador-actividades.md](../../../actividades/microbit/2-temporizador-actividades.md). If the two differ, the Spanish version is the reference.

**Level:** 1st-3rd ESO (ages 12-15) · **Duration:** 2 sessions of 50 minutes · **Groups:** of 2 or 3 · **Sensors:** accelerometer

The board goes on the ankle and counts how long you walk, jump and keep still. Adapted from [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), by the Micro:bit Educational Foundation.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Walking** | One run slowly, one at normal speed and one fast |
| **Jumping** | Jump without stopping for the 10 seconds. Rest between runs |
| **Still** | Standing, sitting and moving the foot a little |

Board on the inside of the right ankle, with button B on top.

## Program

```javascript
let walking = 0
let jumping = 0
let still = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Walking, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Walking, function (duration) {
    basic.clearScreen()
    walking += duration
})
miModelo.alEmpezar(ClaseML.Jumping, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Jumping, function (duration) {
    basic.clearScreen()
    jumping += duration
})
miModelo.alEmpezar(ClaseML.Still, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Still, function (duration) {
    basic.clearScreen()
    still += duration
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(walking / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(jumping / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(still / 1000))
})
```

- **A** shows the seconds walking, **B** the seconds jumping and **A+B** the seconds still.
- The time the board answers “I don't know” is not added to any class.

## Check

Reset the board, jump for 30 seconds, keep still for 5 and press B. Repeat walking, with A. Which activity does it get wrong most often? Compare it with the confusion matrix on the model card.

## To think about

- Which rows look more alike, the walking ones or the jumping ones? Look at the columns `var_x`, `var_y` and `var_z`.
- Try to fool the model: jump on the other foot, move your leg while sitting. Which examples are missing?

## Going further

- Add the class **Climbing stairs**, train again and show its time when the logo is touched.
- Train a tree and a small forest, and compare them in **3. Tests** with the same rows.
