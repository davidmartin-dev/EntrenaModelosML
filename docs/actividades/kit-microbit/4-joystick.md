# Kit de micro:bit 4. Gestos con el joystick

**Nivel:** 1º-4º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 · **Sensores:** joystick · **Salida:** tira de ledes (opcional)

Cada gesto con el joystick enciende un color, como los trucos de un videojuego. Continúa la situación 10 del kit, *Atrapa la moneda*, donde el joystick mueve al personaje.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Quieto** | Sin tocarlo, y también con el dedo encima sin moverlo |
| **Círculo** | Vueltas completas por el borde, una o más por segundo. Unas tandas en un sentido y otras en el otro |
| **Zigzag** | De lado a lado, izquierda y derecha, sin parar |
| **Sacudida** | Golpes cortos y rápidos hacia arriba y hacia abajo |

Quien graba tiene el gesto en marcha antes de que otra persona pulse **A**. Sujeta el joystick siempre en la misma posición.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Quieto, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Circulo, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zigzag, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Sacudida, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Comprobación

Una persona hace 12 gestos en desorden y otra, sin mirar la mano, los adivina por el color. Después, cambiad de persona: ¿acierta igual con quien no grabó?

## ¿Modelo o regla?

Para saber si el joystick está a la izquierda basta una regla. Para reconocer un círculo hay que ver cómo cambian los dos ejes durante un segundo. Mirad en la ficha las columnas de variación, `joystick_x_var` y `joystick_y_var`: ¿cómo son en cada gesto?

## Para pensar

- El modelo no sabe el orden de las posiciones, solo la media, la variación, el mínimo y el máximo. ¿Puede distinguir un círculo a la derecha de otro a la izquierda?
- ¿Qué gesto de los tuyos se confundiría con «Círculo»?

## Para ir más allá

- Inventa un gesto propio y añádelo como clase nueva.
- Haz una contraseña: dos gestos seguidos, en orden, abren una puerta con el servo.
