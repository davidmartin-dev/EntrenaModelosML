# micro:bit 3. Amigo contador de histórias

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/3-amigo-cuentacuentos.md).

**Nível:** 7.º-8.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 3 ou 4 · **Sensores:** acelerómetro

Um peluche leva a placa ao pescoço e reage com caras e sons ao que lhe acontece na história: salta, rebola ou dorme. Adaptada de [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), da Fundação Micro:bit.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Saltar** | O peluche dá pulos seguidos durante os 10 segundos |
| **Rebolar** | Cambalhotas seguidas, umas para a frente e outras para o lado |
| **Dormir** | Deitado de barriga para cima, de barriga para baixo e de lado, sem o mexer |

Placa no pescoço do peluche, virada para a frente. Usa **só o acelerómetro**: com o microfone, a placa ouviria os seus próprios sons.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Saltar, function (duracao) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rebolar, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rebolar, function (duracao) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Dormir, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Dormir, function (duracao) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

A placa responde entre um e dois segundos depois do movimento. Na história, repete cada movimento até o peluche reagir.

## Verificação

Uma pessoa mexe o peluche e outra, sem olhar, diz pelo som o que ele está a fazer. Façam 10 movimentos em desordem e contem os acertos.

## Para pensar

- Quando aparece o ecrã vazio? É melhor que o peluche não faça nada ou que se engane?
- Muda a segurança mínima para 40 e para 90. O que ganha e o que perde a história com cada valor?

## Para ir mais longe

- Troca as classes pelas cenas de uma história vossa e volta a gravar.
- Desenha as caras com o bloco **mostrar LEDs**.
