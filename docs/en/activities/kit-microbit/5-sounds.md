# micro:bit kit 5. Classroom sounds

> English version of [5-sonidos.md](../../../actividades/kit-microbit/5-sonidos.md). If the two differ, the Spanish version is the reference.

**Level:** ages 14-18 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 3 · **Sensors:** the board's microphone, by pitch · **Output:** LED strip (optional)

A lamp that turns on and off with claps and is not fooled by classroom noise.

Read the [common steps](README.md#common-steps) and [Recognising sounds](../../microbit-kit.md#recognising-sounds) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Clap** | Clap without stopping, at least once per second. One round nearby, one two metres away and one with another person |
| **Whistle** | Blow without stopping, with short pauses to breathe. A recorder works too |
| **Voice** | Speak normally. A different voice in each round |
| **Silence** | No talking, with the classroom's background noise |
| **Classroom noise** | Move chairs, open a bag, walk, and several people talking far away |

Take turns with other groups to record: the microphone hears the whole class.

## Program

```javascript
let lit = false
function lamp() {
    if (lit) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clap, function () {
    lit = !(lit)
    lamp()
})
miModelo.alEmpezar(ClaseML.Whistle, function () {
    lit = false
    lamp()
})
```

The program does not beep or move the servo: the microphone would hear them.

## Check

1. Make each sound 20 times, in random order, and look at the reader to see what the board answers. Wait two seconds between sounds.
2. Leave the board for ten minutes while the class works. How many times does it turn on by itself?

## Model or rule?

An ordinary clap switch only checks whether the sound is loud. What does it do when a book falls? On the chart, see which bands rise with the whistle and with the voice.

## Think about it

- If you remove the “Classroom noise” class and train again, what does the board answer when someone drags a chair?
- The board does not keep what is said. How would you prove it to someone who does not trust it?

## Going further

- Raise the minimum confidence to 80. Does it make fewer mistakes? Does it answer less often?
- Compare these claps with the ones in the [light switch](../microbit/4-light-switch.md), which uses the accelerometer on the wrist.
