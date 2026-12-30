# Arduino kit 2. How is the classroom?

> English version of [2-aula.md](../../../actividades/kit-arduino/2-aula.md). If the two differ, the Spanish version is the reference.

**Level:** ages 13-16 · **Duration:** 2 or 3 sessions of 50 minutes, recording at several times of the day · **Groups:** 3 or 4 · **Sensors:** light and sound by pitch

The board recognises what is going on in the classroom and turns the LED on if the noise lasts too long. It extends the kit's situation 2, *Medidor de luz del aula*, which sorts light with thresholds.

Read the [common steps](README.md#common-steps) and [Recognising sounds](../../arduino-kit.md#recognising-sounds) first.

## Before you start

The board does not record the sound: it only keeps how much is low and high, and how strong it is. Even so, tell everyone in the classroom that you are measuring and what for.

## Classes and recording

Always leave the board in the same place, away from whoever talks the most and out of the sun.

| Class | How to record it |
| --- | --- |
| **Empty** | Nobody there. One round with the lights on, one with them off and one with the blind down |
| **Quiet work** | The class reading or doing an exam |
| **Group work** | Working in groups, with normal conversation |
| **Break** | Coming in, leaving or changing lessons, with chairs and loud voices |

Record each class on two days or at two different times. If “Break” is always recorded in the morning and “Empty” in the afternoon, the model may learn the sunlight instead of the noise.

## Program

```cpp
int inARow = 0;                 // seconds of noise without stopping

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  inARow = clase == CLASE_BREAK ? inARow + 1 : 0;
  led(inARow >= 10);
}
```

## Check

Leave the board running for 20 minutes. Every minute, one person writes down what is happening in the classroom and another what the board says. In how many do they agree?

## Model or rule?

Try this rule: “if `bandas_fuerza` goes above a number, it is noisy”. Find the best number on the reader's chart. Does it tell the four cases apart? What about “Empty” and “Quiet work”?

## Think about it

- The model card may warn that it depends on the place. Would it work in another classroom?
- Is it fair to use this board to punish someone? Who decides what is too much noise?

## Going further

- Train another project with sound only and compare the hits.
- Add temperature and humidity. That module is untested on a real board and changes slowly.
