# CyberPi 1. Temporizador de ejercicio

**Nivel:** 1º-2º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro (en la placa)

La placa va en la mano o sujeta al brazo, sabe si te estás moviendo y cuenta los segundos de ejercicio.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Ejercicio** | Correr en el sitio, dar saltos abiertos y andar deprisa: una tanda de cada cosa |
| **Descanso** | De pie, en una silla y moviendo la mano despacio: una tanda de cada cosa |

El cable tiene que estar conectado mientras grabas. Deja holgura, muévete cerca del ordenador y que otra persona lo sujete.

## Programa con bloques

```text
cuando se inicie CyberPi
usar el modelo [texto de modelo.txt]
poner la variable «ejercicio» a 0
por siempre
    medir y decidir (1 segundo)
    mostrar la respuesta en la pantalla
    si <¿la clase es [Ejercicio] ?> entonces
        sumar 1 a la variable «ejercicio»
    mostrar «ejercicio» en la pantalla
```

## Programa en Python

```python
ejercicio = 0


def al_empezar(clase):
    if clase == "Ejercicio":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global ejercicio
    if clase == "Ejercicio":
        ejercicio += 1
    cyberpi.console.println("Total: %d s" % ejercicio)
```

Cada medida dura un segundo, así que contar medidas es contar segundos, con un pequeño retraso. La cuenta empieza en 0 al encender la placa.

## Comprobación

Enciende la placa, haz ejercicio 30 segundos con un cronómetro y quédate quieto. Apunta el total y repítelo tres veces. ¿Cuánto se aleja de 30?

## Para pensar

- En la ficha del modelo, ¿qué pregunta hace primero el árbol? ¿Podrías escribir tú esa regla sin aprendizaje automático?
- Pásale la placa a otra persona. ¿Sigue funcionando?
- ¿Qué pasa si haces sentadillas y no las has grabado?

## Para ir más allá

- Separa «Andar» y «Saltar» en dos clases y cuenta cada una.
- Enciende las luces en rojo al pasar de 60 segundos.
