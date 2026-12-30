# micro:bit 3. Amigo cuentacuentos

**Nivel:** 1º-2º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 3 o 4 · **Sensores:** acelerómetro

Un peluche lleva la placa al cuello y reacciona con caras y sonidos a lo que le pasa en el cuento: salta, rueda o duerme. Adaptada de [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), de la Fundación Micro:bit.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Saltar** | El peluche da botes seguidos durante los 10 segundos |
| **Rodar** | Volteretas seguidas, unas hacia delante y otras hacia un lado |
| **Dormir** | Tumbado boca arriba, boca abajo y de lado, sin moverlo |

Placa en el cuello del peluche, mirando hacia delante. Usa **solo el acelerómetro**: con el micrófono, la placa oiría sus propios sonidos.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Saltar, function (duracion) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rodar, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rodar, function (duracion) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Dormir, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Dormir, function (duracion) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

La placa responde entre uno y dos segundos después del movimiento. En el cuento, repite cada movimiento hasta que el peluche reaccione.

## Comprobación

Una persona mueve el peluche y otra, sin mirarlo, dice qué está haciendo por el sonido. Haced 10 movimientos en desorden y contad los aciertos.

## Para pensar

- ¿Cuándo aparece la pantalla vacía? ¿Es mejor que el peluche no haga nada o que se equivoque?
- Cambia la seguridad mínima a 40 y a 90. ¿Qué gana y qué pierde el cuento con cada valor?

## Para ir más allá

- Cambia las clases por las escenas de un cuento vuestro y vuelve a grabar.
- Dibuja las caras con el bloque **mostrar LEDs**.
