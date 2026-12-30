# Kit de micro:bit 5. Sonidos del aula

**Nivel:** 3º de ESO a Bachillerato · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 3 · **Sensores:** micrófono de la placa, por tonos · **Salida:** tira de ledes (opcional)

Una lámpara que se enciende y se apaga con palmadas, y que no se confunde con el ruido de la clase.

Lee antes los [pasos comunes](README.md#pasos-comunes) y [Reconocer sonidos](../../kit-microbit.md#reconocer-sonidos).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Palmada** | Palmadas seguidas, al menos una por segundo. Una tanda cerca, otra a dos metros y otra con otra persona |
| **Silbato** | Soplar sin parar, con pausas cortas para respirar. Vale una flauta |
| **Voz** | Hablar normal. Una voz distinta en cada tanda |
| **Silencio** | Sin hablar, con el ruido de fondo del aula |
| **Ruido de clase** | Mover sillas, abrir la mochila, andar y varias personas hablando lejos |

Turnaos con otros grupos para grabar: el micrófono oye a toda la clase.

## Programa

```javascript
let encendida = false
function lampara() {
    if (encendida) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    encendida = !(encendida)
    lampara()
})
miModelo.alEmpezar(ClaseML.Silbato, function () {
    encendida = false
    lampara()
})
```

El programa no pita ni mueve el servo: el micrófono los oiría.

## Comprobación

1. Haced 20 veces cada sonido, en desorden, y mirad en el lector lo que responde la placa. Esperad dos segundos entre uno y otro.
2. Dejad la placa diez minutos con la clase trabajando. ¿Cuántas veces se enciende sola?

## ¿Modelo o regla?

Un interruptor por palmadas de los de siempre solo mira si el sonido es fuerte. ¿Qué pasa con él cuando se cae un libro? Mirad en la gráfica qué bandas suben con el silbato y con la voz.

## Para pensar

- Si quitas la clase «Ruido de clase» y vuelves a entrenar, ¿qué responde la placa cuando alguien arrastra una silla?
- La placa no guarda lo que se dice. ¿Cómo se lo demostrarías a alguien que no se fía?

## Para ir más allá

- Sube la seguridad mínima a 80. ¿Falla menos? ¿Contesta menos?
- Compara estas palmadas con las del [interruptor de luz](../microbit/4-interruptor-luz.md), que usa el acelerómetro en la muñeca.
