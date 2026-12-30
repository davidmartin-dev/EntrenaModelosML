# micro:bit kit 1. The plant pot that warns you

> English version of [1-maceta.md](../../../actividades/kit-microbit/1-maceta.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-15 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** soil moisture and LDR light · **Output:** traffic light

The plant pot looks at the soil and the light at the same time and warns you with the traffic light. It follows on from the kit's situation 6, *La maceta inteligente*, which uses a threshold to decide when to water.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Prepare three cups of soil: dry, damp and very wet. That way you do not have to wait for days. For the sun, use a torch or the window.

| Class | How to record it |
| --- | --- |
| **Fine** | Damp or very wet soil, with the classroom light. One round in the shade |
| **Needs water** | Dry soil. One round with the classroom light, one in the shade and one with the torch |
| **Too much sun** | Damp soil and the torch or the sun on the LDR, nearer and further away |

- Take the sensor out and push it in again between rounds, without wetting the end with the cables. If everything stays still, the rows are the same and are discarded.
- On the chart, see whether the number goes up or down when the soil gets wet. It depends on the module.
- Clean and dry the sensor when you finish: it wears out if it lives in wet soil.

## Program

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Fine, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.NeedsWater, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.TooMuchSun, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

With **change class after 3 equal measurements**, a passing shadow does not change the warning.

## Check

Prepare 12 situations in random order: 4 of each class, with other soil or another plant. Write down what you expected and what the traffic light says.

## Model or rule?

Write the rules with two thresholds: one for the soil and one for the light. Compare them with the tree's questions. What should the pot say with dry soil and lots of sun? On this sheet we decided it. Where is that written in the model?

## Think about it

- Does the same model work for a cactus?
- Who decided what “too much” sun is, the model or the person who recorded the rows?

## Going further

- Use the servo to turn a cardboard sunshade when there is “Too much sun”.
- On the model card, see which sensor matters most and try removing the other one.
