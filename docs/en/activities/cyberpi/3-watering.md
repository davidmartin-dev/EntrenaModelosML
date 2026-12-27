# CyberPi 3. Do I water the plant?

> English version of [3-riego.md](../../../actividades/cyberpi/3-riego.md). If the two differ, the Spanish version is the reference.

**Level:** ages 13-16 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** soil moisture and light

The board looks at the soil and the light and advises whether to water. If the soil is dry but the sun is strong, it is better to wait until it goes down, because part of the water evaporates.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Prepare two pots, one with dry soil and one just watered, and a lamp to act as the sun. Push only the prongs of the sensor into the soil: the electronics must not get wet.

| Class | How to record it |
| --- | --- |
| **Water** | Dry soil and little light. One round in each area of the pot |
| **Wait** | Dry soil and the lamp near the light sensor, at different distances |
| **Do not water** | Damp soil, some rounds with the lamp and some without it |

Take the sensor out and push it in again between rounds. To get values in between, add a little water to the dry pot and record another round: the group decides whether it still needs watering.

## Program with blocks

```text
when CyberPi starts up
use the model [text of model.txt]
minimum confidence [70] %
forever
    measure and decide (1 second)
    show the answer on the screen
    if <is the class [Water] ?> then
        turn the lights blue
    else
        turn the lights off
```

## Program in Python

Also change `SEGURIDAD = 60` to `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Water":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Wait":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Do not water":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Soil: %d" % valores["suelo"])
```

## Check

Try a pot you did not use when recording. Before looking at the board, each person in the group says whether they would water it. Do you agree with each other? And with the board?

## Think about it

- Draw the model's tree. Does it ask about the soil or the light first? Why?
- The model has learned your criterion. What would happen if someone who knows nothing about plants had recorded it?
- A cactus and a fern do not need the same. Does the same model work?

## Going further

- Add the temperature and air sensor (Humiture) and record on different days.
- Leave the board with a battery and write down its advice for a week.
