# Kit de Arduino 4. ¿Qué suena?

**Nivel:** 3º de ESO a Bachillerato · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 3 · **Sensores:** sonido por tonos

Una luz que se enciende y se apaga con palmadas, y que no se confunde con el ruido de la clase.

Lee antes los [pasos comunes](README.md#pasos-comunes) y [Reconocer sonidos](../../kit-arduino.md#reconocer-sonidos).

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

```cpp
bool encendida = false;

void alEmpezar(int clase) {
  if (clase == CLASE_PALMADA) encendida = !encendida;
  if (clase == CLASE_SILBATO) encendida = false;
  led(encendida);
}

void enCadaMedida(int clase, int seguridad) {
}
```

El programa no pita: el micrófono lo oiría.

## Comprobación

1. Haced 20 veces cada sonido, en desorden, y apuntad lo que responde la placa. Esperad dos segundos entre uno y otro.
2. Dejad la placa diez minutos con la clase trabajando. ¿Cuántas veces se enciende sola?

## ¿Modelo o regla?

Un interruptor por palmadas de los de siempre solo mira si el sonido es fuerte. ¿Qué pasa con él cuando se cae un libro? Mirad en la gráfica qué bandas suben con el silbato y con la voz.

## Para pensar

- Si quitas la clase «Ruido de clase» y vuelves a entrenar, ¿qué responde la placa cuando alguien arrastra una silla?
- La placa no guarda lo que se dice. ¿Cómo se lo demostrarías a alguien que no se fía?

## Para ir más allá

- Sube `SEGURIDAD` a 80. ¿Falla menos? ¿Contesta menos?
- Cambia la voz por un instrumento y comprueba en qué banda suena.
