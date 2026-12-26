# micro:bit 3. Storytelling friend

> English version of [3-amigo-cuentacuentos.md](../../../actividades/microbit/3-amigo-cuentacuentos.md). If the two differ, the Spanish version is the reference.

**Level:** 1st-2nd ESO (ages 12-14) · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** of 3 or 4 · **Sensors:** accelerometer

A soft toy wears the board around its neck and reacts with faces and sounds to what happens in the story: it jumps, rolls or sleeps. Adapted from [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), by the Micro:bit Educational Foundation.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Jumping** | The toy bounces without stopping for the 10 seconds |
| **Rolling** | Continuous somersaults, some forwards and some sideways |
| **Sleeping** | Lying on its back, on its front and on its side, without moving it |

Board around the toy's neck, facing forward. Use **only the accelerometer**: with the microphone, the board would hear its own sounds.

## Program

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Jumping, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Jumping, function (duration) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rolling, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rolling, function (duration) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Sleeping, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Sleeping, function (duration) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

The board answers one to two seconds after the movement. In the story, repeat each movement until the toy reacts.

## Check

One person moves the toy and another, without looking, says what it is doing from the sound. Do 10 movements in random order and count the hits.

## To think about

- When does the screen go blank? Is it better for the toy to do nothing or to be wrong?
- Change the minimum confidence to 40 and to 90. What does the story gain and lose with each value?

## Going further

- Change the classes to scenes from a story of your own and record again.
- Draw the faces with the **show LEDs** block.
