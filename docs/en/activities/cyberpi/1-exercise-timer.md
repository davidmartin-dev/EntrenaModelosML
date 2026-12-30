# CyberPi 1. Exercise timer

> English version of [1-temporizador-ejercicio.md](../../../actividades/cyberpi/1-temporizador-ejercicio.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-14 · **Duration:** 2 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** accelerometer (on the board)

The board is held in the hand or strapped to the arm, knows whether you are moving and counts the seconds of exercise.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Exercise** | Running on the spot, jumping jacks and brisk walking: one round of each |
| **Rest** | Standing, sitting on a chair and moving the hand slowly: one round of each |

The cable must be connected while you record. Leave some slack, move near the computer and have someone else hold it.

## Program with blocks

```text
when CyberPi starts up
use the model [text of model.txt]
set variable “exercise” to 0
forever
    measure and decide (1 second)
    show the answer on the screen
    if <is the class [Exercise] ?> then
        change variable “exercise” by 1
    print “exercise” on the screen
```

## Program in Python

```python
exercise = 0


def al_empezar(clase):
    if clase == "Exercise":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global exercise
    if clase == "Exercise":
        exercise += 1
    cyberpi.console.println("Total: %d s" % exercise)
```

Each measurement lasts one second, so counting measurements is counting seconds, with a small delay. The count starts at 0 when the board is switched on.

## Check

Switch the board on, exercise for 30 seconds with a stopwatch and then keep still. Write down the total and repeat it three times. How far is it from 30?

## Think about it

- On the model card, what does the tree ask first? Could you write that rule yourself without machine learning?
- Give the board to another person. Does it still work?
- What happens if you do squats and you have not recorded them?

## Going further

- Split “Walk” and “Jump” into two classes and count each one.
- Turn the lights red after 60 seconds.
