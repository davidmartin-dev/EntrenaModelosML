# micro:bit 3. Amigo contacontos

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/3-amigo-cuentacuentos.md), vale o orixinal.

**Nivel:** 1º-2º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 3 ou 4 · **Sensores:** acelerómetro

Un peluche leva a placa no pescozo e reacciona con caras e sons ao que lle pasa no conto: salta, roda ou dorme. Adaptada de [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), da Fundación Micro:bit.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Saltar** | O peluche dá botes seguidos durante os 10 segundos |
| **Rodar** | Viravoltas seguidas, unhas cara a adiante e outras cara a un lado |
| **Durmir** | Deitado boca arriba, boca abaixo e de lado, sen movelo |

Placa no pescozo do peluche, mirando cara a adiante. Usa **só o acelerómetro**: co micrófono, a placa oiría os seus propios sons.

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
miModelo.alEmpezar(ClaseML.Durmir, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Durmir, function (duracion) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

A placa responde entre un e dous segundos despois do movemento. No conto, repite cada movemento ata que o peluche reaccione.

## Comprobación

Unha persoa move o peluche e outra, sen miralo, di que está facendo polo son. Facede 10 movementos en desorde e contade os acertos.

## Para pensar

- Cando aparece a pantalla baleira? É mellor que o peluche non faga nada ou que se equivoque?
- Cambia a seguridade mínima a 40 e a 90. Que gaña e que perde o conto con cada valor?

## Para ir máis alá

- Cambia as clases polas escenas dun conto voso e volve gravar.
- Debuxa as caras co bloque **mostrar LEDs**.
