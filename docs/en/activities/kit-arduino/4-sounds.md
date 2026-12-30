# Arduino kit 4. What is that sound?

> English version of [4-que-suena.md](../../../actividades/kit-arduino/4-que-suena.md). If the two differ, the Spanish version is the reference.

**Level:** ages 14-18 · **Duration:** 2 or 3 sessions of 50 minutes · **Groups:** 3 · **Sensors:** sound by pitch

A light that turns on and off with claps and is not fooled by classroom noise.

Read the [common steps](README.md#common-steps) and [Recognising sounds](../../arduino-kit.md#recognising-sounds) first.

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

```cpp
bool lit = false;

void alEmpezar(int clase) {
  if (clase == CLASE_CLAP) lit = !lit;
  if (clase == CLASE_WHISTLE) lit = false;
  led(lit);
}

void enCadaMedida(int clase, int seguridad) {
}
```

The program does not beep: the microphone would hear it.

## Check

1. Make each sound 20 times, in random order, and write down what the board answers. Wait two seconds between sounds.
2. Leave the board for ten minutes while the class works. How many times does it turn on by itself?

## Model or rule?

An ordinary clap switch only checks whether the sound is loud. What does it do when a book falls? On the chart, see which bands rise with the whistle and with the voice.

## Think about it

- If you remove the “Classroom noise” class and train again, what does the board answer when someone drags a chair?
- The board does not keep what is said. How would you prove it to someone who does not trust it?

## Going further

- Raise `SEGURIDAD` to 80. Does it make fewer mistakes? Does it answer less often?
- Swap the voice for a musical instrument and check which band it sounds in.
