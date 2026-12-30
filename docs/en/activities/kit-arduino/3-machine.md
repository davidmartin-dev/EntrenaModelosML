# Arduino kit 3. Is the machine all right?

> English version of [3-maquina.md](../../../actividades/kit-arduino/3-maquina.md). If the two differ, the Spanish version is the reference.

**Level:** ages 15-18 · **Duration:** 3 sessions of 50 minutes · **Groups:** 3 · **Sensors:** accelerometer and sound by pitch

Factories stick sensors on motors to know that something is wrong before they break. Here we do the same with a small motor.

Read the [common steps](README.md#common-steps) and [Recognising sounds](../../arduino-kit.md#recognising-sounds) first.

## Equipment and safety

A toy motor of 3 to 5 V with its batteries, a cardboard disc about 6 cm wide, modelling clay and a board of wood.

- Fix the motor to the wood and stick the accelerometer next to it. The sound module goes about 20 cm away.
- **Stop the motor before touching the disc** and use just one ball of clay the size of a pea, pressed on firmly.
- Wear safety glasses and stay out of the plane of the disc. Do not do this with a fan or any other real machine.
- The motor has its own batteries: do not connect it to the board.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Stopped** | Motor off. One round in silence, one with people talking and one tapping the table |
| **Normal** | Disc without clay. Take the disc off and put it back between rounds |
| **Unbalanced** | Clay on the edge. One round with less, one with more and one halfway along the radius |

Worn batteries change the speed. Alternate the classes instead of recording all the normal rows first: otherwise the model may learn how worn the batteries are.

## Program

```cpp
int inARow = 0;                 // seconds in a row with something wrong

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  inARow = clase == CLASE_UNBALANCED ? inARow + 1 : 0;
  led(inARow >= 3);
}
```

The LED waits for three seconds in a row. That way a knock on the table does not set off the alarm.

## Check

One person prepares the motor without the group seeing it and covers it with a box. The group says how it is by looking only at the board. Repeat it 12 times and write down the hits.

Count the two mistakes separately: warning when all is well, and staying quiet when something is wrong.

## Model or rule?

On the chart, look for a limit for `eje_total_var` that separates “Normal” from “Unbalanced”. Is it right as often as the model? Does it still work if the wood is moved?

## Think about it

- Which of the two mistakes is worse in a lift? And in a printer?
- The model only knows one fault. What will it say with a broken disc?

## Going further

- Change the three seconds to one and to ten. What do you gain and what do you lose?
- Train one model with movement only and another with sound only. Which one copes better with classroom noise?
