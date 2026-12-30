# CyberPi 4. Commands with a coloured object

> English version of [4-ordenes-color.md](../../../actividades/cyberpi/4-ordenes-color.md). If the two differ, the Spanish version is the reference.

**Level:** ages 14-18 · **Duration:** 3 sessions of 50 minutes · **Groups:** 2 or 3 · **Sensors:** Smart Camera

The camera follows a brightly coloured object and the board understands where you put it: left, right or near. It lets you give commands without touching anything.

> **Untested with a real camera.** Try it before taking it to class.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

The camera does not send the picture. It only says whether it sees the colour (`cam_visto`), where (`cam_x`, `cam_y`) and its size (`cam_ancho`, `cam_alto`). That is enough for this activity and no photo of anyone is stored.

Before recording, on the sensors screen, hold the object in front of the camera and press **B** so that it learns the colour. Always use the same object and keep the camera still.

| Class | How to record it |
| --- | --- |
| **Left** | The object on the left of the image, at several heights and distances |
| **Right** | The same, on the right |
| **Near** | The object in the centre and very close to the camera |
| **Nothing** | No object, and the object in the centre but far away |

## Program in Python

Use Python for this sheet: its sensors screen lets you teach the colour again. Hold **A** until it appears, press **B** with the object in front and leave with **A**.

```python
def al_empezar(clase):
    if clase == "Left":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Right":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Near":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Check

Do each command 5 times, in random order. Repeat it with different light and a different background. What fails first, the model or the camera? Look at `cam_visto` on the sensors screen to find out.

## Think about it

- Could you write the rules by hand with `cam_x`? What do you gain by training a model?
- What happens if someone wears a T-shirt of the same colour?
- This camera cannot tell a dog from a cat. What data would that need?

## Going further

- With an mBot2, make each command move the wheels. Put the robot on a box the first time, so that it does not fall.
- Add “Up” and “Down”.
