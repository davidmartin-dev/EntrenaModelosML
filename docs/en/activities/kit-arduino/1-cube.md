# Arduino kit 1. The cube that knows itself

> English version of [1-cubo.md](../../../actividades/kit-arduino/1-cubo.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-15 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** accelerometer

A cube that knows which face is up and beeps that many times. It also notices when it is shaken. It follows on from the kit's situation 6, *El cubo inteligente*: the same printed cube works, or a cardboard box.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Number the faces from 1 to 6 and stick the accelerometer inside so that it does not move. The board can stay outside, with the long cable.

| Class | How to record it |
| --- | --- |
| **Face 1** | With 1 facing up. One round on the table, one in the hand and one slightly tilted |
| **Face 2** | The same, with 2 facing up |
| **Face 3** | The same, with 3 facing up |
| **Face 4** | The same, with 4 facing up |
| **Face 5** | The same, with 5 facing up |
| **Face 6** | The same, with 6 facing up |
| **Shake** | Shake it without stopping for the 10 seconds, in every direction |

With the cube still on the table, many rows are the same and are discarded. That is why you need the rounds in the hand. The board's memory holds 272 rows.

Create the classes in this order: that way the number on the matrix is the number of the face.

## Program

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_SHAKE);
  if (clase >= CLASE_FACE_1 && clase <= CLASE_FACE_6) pitar(clase - CLASE_FACE_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Check

Write a shuffled list with each face 3 times and “shake” 3 times. One person reads it, another places the cube and another writes down the answer. Repeat it with someone who did not record.

## Model or rule?

A face can be recognised with a rule: the axis pointing up reads about 9.8 m/s². Write the six rules on paper and compare them with the tree's questions. Which are shorter? Now try it with “Shake”.

## Think about it

- What does the cube answer when it stands on a corner? Had you recorded it?
- If you turn the accelerometer inside the cube, does it still work? Why?

## Going further

- Add a “Knock” class and see which one it is confused with.
- Make a die: it should only beep when it goes from “Shake” to a face.
