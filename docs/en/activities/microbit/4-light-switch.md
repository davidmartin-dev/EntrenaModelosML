# micro:bit 4. Light switch

> English version of [4-interruptor-luz.md](../../../actividades/microbit/4-interruptor-luz.md). If the two differ, the Spanish version is the reference.

**Level:** 2nd-4th ESO (ages 13-16) · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** of 2 or 3 · **Sensors:** accelerometer and microphone

With the board on the wrist, clapping turns the light on and waving turns it off. Adapted from [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), by the Micro:bit Educational Foundation. The original only uses the accelerometer: here the microphone is added, because claps can also be heard.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Clapping** | Clap without stopping for the 10 seconds, some runs loudly and others softly |
| **Waving** | Wave the hand from side to side without stopping |
| **Still** | Hand still, palm up and palm down. Record one run with people talking nearby |

Board on the wrist, like a watch. Each row summarises one second: if there is no clap in that second, the row is wrong. That is why the gesture must be repeated while recording and also when using it.

## Program with one board

The screen of the board itself is the light.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clapping, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Waving, function () {
    basic.clearScreen()
})
```

## Program with two boards

The board on the wrist recognises the gesture and sends it by radio. Choose a different radio group for each pair.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clapping, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("on")
})
miModelo.alEmpezar(ClaseML.Waving, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("off")
})
miModelo.alEmpezar(ClaseML.Still, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

The other board is the lamp. Its program goes in a new MakeCode project, without a model:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "on") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "off") {
        basic.clearScreen()
    }
})
```

## Check

Do each gesture 10 times, in random order, and write down whether the light does what it should. Then wear the board for 2 minutes behaving normally. How many times does it turn on by itself?

## To think about

- A wall switch is always right. Who might this one be better for?
- Which columns does the model use most, the movement ones or the sound ones? Look at their importance on the model card.
- What happens if someone else claps next to you?

## Going further

- Train another project with only the accelerometer and compare the hits.
- Add a gesture that halves the brightness.
- Download the project with the [wake word](../../microbit.md#the-wake-word) and turn the light on by saying “música”. Which fails less, the word or the clap?
