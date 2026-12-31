# CyberPi 4. Ordes cun obxecto de cor

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/cyberpi/4-ordenes-color.md), vale o orixinal.

**Nivel:** 3º de ESO a Bacharelato · **Duración:** 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** Smart Camera

A cámara segue un obxecto dunha cor viva e a placa entende onde o pos: á esquerda, á dereita ou preto. Serve para dar ordes sen tocar nada.

> **Sen probar cunha cámara real.** Próbaa antes de levala á clase.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

A cámara non manda a imaxe. Só di se ve a cor (`cam_visto`), onde (`cam_x`, `cam_y`) e o seu tamaño (`cam_ancho`, `cam_alto`). Con iso abonda para esta actividade e non se garda ningunha foto de ninguén.

Antes de gravar, na pantalla de sensores, pon o obxecto diante da cámara e preme **B** para que aprenda a cor. Usa sempre o mesmo obxecto e deixa a cámara fixa.

| Clase | Como gravala |
| --- | --- |
| **Esquerda** | O obxecto á esquerda da imaxe, a varias alturas e distancias |
| **Dereita** | O mesmo, á dereita |
| **Preto** | O obxecto no centro e moi preto da cámara |
| **Nada** | Sen obxecto, e o obxecto no centro pero lonxe |

## Programa en Python

Nesta ficha usa Python: a pantalla de sensores permite volver ensinar a cor. Mantén premido **A** ata que apareza, preme **B** co obxecto diante e sae con **A**.

```python
def al_empezar(clase):
    if clase == "Esquerda":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Dereita":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Preto":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Comprobación

Fai 5 veces cada orde, en desorde. Repíteo con outra luz e con outro fondo. Que falla antes, o modelo ou a cámara? Mira `cam_visto` na pantalla de sensores para sabelo.

## Para pensar

- Poderías escribir as regras á man con `cam_x`? Que se gaña adestrando un modelo?
- Se alguén leva unha camiseta da mesma cor, que pasa?
- Esta cámara non distingue un can dun gato. Que datos farían falta para iso?

## Para ir máis alá

- Cun mBot2, fai que cada orde mova as rodas. Pon o robot sobre unha caixa a primeira vez, para que non caia.
- Engade «Arriba» e «Abaixo».
