# CyberPi 2. The guarded box

> English version of [2-caja-vigilada.md](../../../actividades/cyberpi/2-caja-vigilada.md). If the two differ, the Spanish version is the reference.

**Level:** ages 12-15 · **Duration:** 2 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** distance and light

The sensors go inside a box with a lid, and the board outside. It knows whether the box is closed, open or someone has put a hand in, and counts how many times it happens.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

Stick both sensors to the bottom of the box, facing the lid, and take the cable out through a hole.

| Class | How to record it |
| --- | --- |
| **Closed** | Lid on. One round with the classroom light on, one with it off and one with a small object inside |
| **Open** | No lid. One round by the window, one far from it and one with the blind down |
| **Hand inside** | The hand going in and moving at different heights, without touching the sensors |

With the lid on, the values hardly change and many rows will be the same. Move the lid or the box a little between rows.

## Program with blocks

```text
when CyberPi starts up
use the model [text of model.txt]
set variable “times” to 0
forever
    measure and decide (1 second)
    show the answer on the screen
    if <has [Hand inside] just started?> then
        turn the lights red
        change variable “times” by 1
    if <is the class [Closed] ?> then
        turn the lights off
    print “times” on the screen
```

## Program in Python

```python
times = 0


def al_empezar(clase):
    global times
    if clase == "Hand inside":
        times += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Open":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Hands: %d" % times)
```

`al_empezar` and **has … just started?** only act when the class changes. That is why a hand that stays in for ten seconds counts once.

## Check

Write a shuffled list with each situation 5 times. One person reads it, another does it and another writes down what the board says. Then move the box somewhere else and repeat it.

## Think about it

- Would one sensor be enough? Train another project with light only and compare the hits.
- What happens at night, with the light off? Had you recorded it?
- When would it be unfair to watch someone like this, without telling them?

## Going further

- Add an “Empty box” class to warn that the object has been taken.
- Show the measured distance on the screen: `valores["distancia"]` or **measured value of [distancia]**.
