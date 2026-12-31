# CyberPi 1. Temporizador de exercicio

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/cyberpi/1-temporizador-ejercicio.md), vale o orixinal.

**Nivel:** 1º-2º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro (na placa)

A placa vai na man ou suxeita ao brazo, sabe se te estás movendo e conta os segundos de exercicio.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Exercicio** | Correr no sitio, dar saltos abertos e camiñar á présa: unha quenda de cada cousa |
| **Descanso** | De pé, nunha cadeira e movendo a man amodo: unha quenda de cada cousa |

O cable ten que estar conectado mentres gravas. Déixao folgado, móvete preto do ordenador e que outra persoa o suxeite.

## Programa con bloques

```text
cando se inicie CyberPi
usar o modelo [texto de modelo.txt]
poñer a variable «exercicio» a 0
por sempre
    medir e decidir (1 segundo)
    mostrar a resposta na pantalla
    se <a clase é [Exercicio]?> entón
        sumar 1 á variable «exercicio»
    mostrar «exercicio» na pantalla
```

## Programa en Python

```python
exercicio = 0


def al_empezar(clase):
    if clase == "Exercicio":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global exercicio
    if clase == "Exercicio":
        exercicio += 1
    cyberpi.console.println("Total: %d s" % exercicio)
```

Cada medida dura un segundo, así que contar medidas é contar segundos, cun pequeno atraso. A conta empeza en 0 ao acender a placa.

## Comprobación

Acende a placa, fai exercicio 30 segundos cun cronómetro e queda quieto. Apunta o total e repíteo tres veces. Canto se afasta de 30?

## Para pensar

- Na ficha do modelo, que pregunta fai primeiro a árbore? Poderías escribir ti esa regra sen aprendizaxe automática?
- Pásalle a placa a outra persoa. Segue funcionando?
- Que pasa se fas agachadas e non as gravaches?

## Para ir máis alá

- Separa «Camiñar» e «Saltar» en dúas clases e conta cada unha.
- Acende as luces en vermello ao pasar de 60 segundos.
