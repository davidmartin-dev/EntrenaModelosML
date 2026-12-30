# micro:bit 1. Temporizador de ejercicio

**Nivel:** 1º-2º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro

La placa va en la muñeca, sabe si te estás moviendo y cuenta los segundos de ejercicio y de descanso. Adaptada de [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), de la Fundación Micro:bit.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Ejercicio** | Correr en el sitio, dar saltos abiertos y andar deprisa: una tanda de 10 filas de cada cosa |
| **Sin ejercicio** | Sin moverse, de pie, con el brazo apoyado y con la mano hacia arriba: una tanda de cada postura |

Placa en la muñeca, siempre la misma y con el logo hacia el mismo lado.

## Programa

```javascript
let ejercicio = 0
let descanso = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Ejercicio, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Ejercicio, function (duracion) {
    basic.clearScreen()
    ejercicio += duracion
})
miModelo.alEmpezar(ClaseML.SinEjercicio, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SinEjercicio, function (duracion) {
    basic.clearScreen()
    descanso += duracion
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(ejercicio / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(descanso / 1000))
})
```

- El botón **A** muestra los segundos de ejercicio y el **B**, los de descanso. El botón de reinicio, detrás de la placa, los pone a cero.
- El tiempo se suma **al terminar** cada clase. Para ver el de ejercicio, para antes de pulsar A.
- Con dos clases y seguridad mínima 50, la placa nunca responde «no lo sé» y no se pierde tiempo.
- Con 2 medidas iguales, un segundo suelto no corta la cuenta. La placa tarda unos dos segundos en cambiar de cara.

## Comprobación

Reinicia la placa, haz ejercicio 30 segundos con un cronómetro, quédate quieto 5 segundos y pulsa A. Apunta el número y repítelo tres veces. ¿Cuánto se aleja de 30?

## Para pensar

- En la ficha del modelo, ¿qué pregunta hace primero el árbol? ¿Podrías escribir tú esa regla sin aprendizaje automático?
- Pásale la placa a otra persona. ¿Sigue funcionando? ¿Y en el tobillo?
- ¿Qué pasa si haces sentadillas y no las has grabado?

## Para ir más allá

- Graba filas de otra persona del grupo, vuelve a entrenar y repite la comprobación.
- Haz que suene una melodía al llegar a 60 segundos.
