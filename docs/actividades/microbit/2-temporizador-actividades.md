# micro:bit 2. Temporizador de actividades

**Nivel:** 1º-3º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro

La placa va en el tobillo y cuenta cuánto tiempo andas, saltas y estás quieto. Adaptada de [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), de la Fundación Micro:bit.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Andar** | Una tanda despacio, otra normal y otra deprisa |
| **Saltar** | Saltos seguidos durante los 10 segundos. Descansa entre tandas |
| **Quieto** | De pie, sentado y moviendo un poco el pie |

Placa en la parte interior del tobillo derecho, con el botón B hacia arriba.

## Programa

```javascript
let andar = 0
let saltar = 0
let quieto = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Andar, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Andar, function (duracion) {
    basic.clearScreen()
    andar += duracion
})
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltar, function (duracion) {
    basic.clearScreen()
    saltar += duracion
})
miModelo.alEmpezar(ClaseML.Quieto, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Quieto, function (duracion) {
    basic.clearScreen()
    quieto += duracion
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(andar / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltar / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(quieto / 1000))
})
```

- **A** muestra los segundos andando, **B** los de saltos y **A+B** los de estar quieto.
- El tiempo que la placa responde «no lo sé» no se suma a ninguna clase.

## Comprobación

Reinicia la placa, salta 30 segundos, quédate quieto 5 y pulsa B. Repítelo andando, con A. ¿Con qué actividad se equivoca más? Compáralo con la matriz de confusión de la ficha.

## Para pensar

- ¿Qué filas se parecen más entre sí, las de andar o las de saltar? Míralo en las columnas `var_x`, `var_y` y `var_z`.
- Intenta engañar al modelo: salta con el otro pie, mueve la pierna sentado. ¿Qué ejemplos le faltan?

## Para ir más allá

- Añade la clase **Subir escaleras**, entrena otra vez y muestra su tiempo al tocar el logo.
- Entrena un árbol y un bosque pequeño, y compáralos en **3. Pruebas** con las mismas filas.
