# CyberPi 2. La caja vigilada

**Nivel:** 1º-3º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** distancia y luz

Los sensores van dentro de una caja con tapa y la placa, fuera. Sabe si la caja está cerrada, abierta o si alguien ha metido la mano, y cuenta cuántas veces la han abierto.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Pega los dos sensores en el fondo de la caja, mirando hacia la tapa, y saca el cable por un agujero.

| Clase | Cómo grabarla |
| --- | --- |
| **Cerrada** | Tapa puesta. Una tanda con la luz del aula encendida, otra apagada y otra con un objeto pequeño dentro |
| **Abierta** | Sin tapa. Una tanda junto a la ventana, otra lejos y otra con la persiana bajada |
| **Mano dentro** | La mano entrando y moviéndose a distintas alturas, sin tocar los sensores |

Con la tapa puesta los valores casi no cambian y muchas filas serán iguales. Mueve un poco la tapa o la caja entre una fila y otra.

## Programa con bloques

```text
cuando se inicie CyberPi
usar el modelo [texto de modelo.txt]
poner la variable «veces» a 0
por siempre
    medir y decidir (1 segundo)
    mostrar la respuesta en la pantalla
    si <¿acaba de empezar [Mano dentro] ?> entonces
        encender las luces en rojo
        sumar 1 a la variable «veces»
    si <¿la clase es [Cerrada] ?> entonces
        apagar las luces
    mostrar «veces» en la pantalla
```

## Programa en Python

```python
veces = 0


def al_empezar(clase):
    global veces
    if clase == "Mano dentro":
        veces += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Abierta":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Manos: %d" % veces)
```

`al_empezar` y **¿acaba de empezar…?** solo actúan al cambiar de clase. Por eso una mano que está diez segundos dentro cuenta una vez.

## Comprobación

Escribe una lista desordenada con 5 veces cada situación. Una persona la lee, otra la hace y otra apunta lo que dice la placa. Después, cambia la caja de sitio y repítela.

## Para pensar

- ¿Bastaría con un solo sensor? Entrena otro proyecto solo con la luz y compara los aciertos.
- ¿Qué pasa de noche, con la luz apagada? ¿Lo habías grabado?
- ¿En qué casos sería injusto vigilar a alguien así, sin avisar?

## Para ir más allá

- Añade la clase «Caja vacía» para avisar si se han llevado el objeto.
- Enseña en la pantalla la distancia medida: `valores["distancia"]` o **valor medido de [distancia]**.
