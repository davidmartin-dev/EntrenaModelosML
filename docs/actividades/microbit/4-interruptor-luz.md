# micro:bit 4. Interruptor de luz

**Nivel:** 2º-4º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro y micrófono

Con la placa en la muñeca, unas palmadas encienden la luz y un saludo la apaga. Adaptada de [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), de la Fundación Micro:bit. La original solo usa el acelerómetro: aquí se añade el micrófono, porque las palmadas también se oyen.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Palmada** | Palmadas seguidas durante los 10 segundos, unas tandas fuertes y otras flojas |
| **Saludo** | Agitar la mano de lado a lado sin parar |
| **Quieto** | Mano quieta, hacia arriba y hacia abajo. Graba una tanda con gente hablando cerca |

Placa en la muñeca, como un reloj. Cada fila resume un segundo: si en ese segundo no hay ninguna palmada, la fila está mal. Por eso hay que repetir el gesto mientras se graba y también al usarla.

## Programa con una placa

La propia pantalla de la placa hace de luz.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Saludo, function () {
    basic.clearScreen()
})
```

## Programa con dos placas

La placa de la muñeca reconoce el gesto y lo envía por radio. Elige un grupo de radio distinto para cada pareja.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("encender")
})
miModelo.alEmpezar(ClaseML.Saludo, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("apagar")
})
miModelo.alEmpezar(ClaseML.Quieto, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

La otra placa hace de lámpara. Su programa va en un proyecto nuevo de MakeCode, sin modelo:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "encender") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "apagar") {
        basic.clearScreen()
    }
})
```

## Comprobación

Haz 10 veces cada gesto, en desorden, y apunta si la luz hace lo que debe. Después, usa la placa 2 minutos haciendo vida normal. ¿Cuántas veces se enciende sola?

## Para pensar

- Un interruptor de pared acierta siempre. ¿Para quién puede ser mejor este?
- ¿Qué columnas usa más el modelo, las del movimiento o las del sonido? Mira su importancia en la ficha.
- ¿Qué pasa si da palmadas otra persona que está al lado?

## Para ir más allá

- Entrena otro proyecto solo con el acelerómetro y compara los aciertos.
- Añade un gesto que baje el brillo a la mitad.
- Descarga el proyecto con la [palabra de activación](../../microbit.md#la-palabra-de-activación) y enciende la luz al decir «música». ¿Cuál falla menos, la palabra o la palmada?
