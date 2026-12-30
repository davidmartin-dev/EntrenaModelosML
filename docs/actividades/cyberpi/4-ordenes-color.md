# CyberPi 4. Órdenes con un objeto de color

**Nivel:** 3º de ESO a Bachillerato · **Duración:** 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** Smart Camera

La cámara sigue un objeto de un color vivo y la placa entiende dónde lo pones: a la izquierda, a la derecha o cerca. Sirve para dar órdenes sin tocar nada.

> **Sin probar con una cámara real.** Pruébala antes de llevarla a clase.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

La cámara no manda la imagen. Solo dice si ve el color (`cam_visto`), dónde (`cam_x`, `cam_y`) y su tamaño (`cam_ancho`, `cam_alto`). Con eso basta para esta actividad y no se guarda ninguna foto de nadie.

Antes de grabar, en la pantalla de sensores, pon el objeto delante de la cámara y pulsa **B** para que aprenda el color. Usa siempre el mismo objeto y deja la cámara fija.

| Clase | Cómo grabarla |
| --- | --- |
| **Izquierda** | El objeto a la izquierda de la imagen, a varias alturas y distancias |
| **Derecha** | Lo mismo, a la derecha |
| **Cerca** | El objeto en el centro y muy cerca de la cámara |
| **Nada** | Sin objeto, y el objeto en el centro pero lejos |

## Programa en Python

En esta ficha usa Python: la pantalla de sensores permite volver a enseñar el color. Mantén pulsado **A** hasta que aparezca, pulsa **B** con el objeto delante y sal con **A**.

```python
def al_empezar(clase):
    if clase == "Izquierda":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Derecha":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Cerca":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Comprobación

Haz 5 veces cada orden, en desorden. Repítelo con otra luz y con otro fondo. ¿Qué falla antes, el modelo o la cámara? Mira `cam_visto` en la pantalla de sensores para saberlo.

## Para pensar

- ¿Podrías escribir las reglas a mano con `cam_x`? ¿Qué se gana entrenando un modelo?
- Si alguien lleva una camiseta del mismo color, ¿qué pasa?
- Esta cámara no distingue un perro de un gato. ¿Qué datos harían falta para eso?

## Para ir más allá

- Con un mBot2, haz que cada orden mueva las ruedas. Pon el robot sobre una caja la primera vez, para que no se caiga.
- Añade «Arriba» y «Abajo».
