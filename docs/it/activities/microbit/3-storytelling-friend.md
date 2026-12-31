# micro:bit 3. L'amico cantastorie

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/3-amigo-cuentacuentos.md).

**Livello:** 12-14 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 3 o 4 · **Sensori:** accelerometro

Un peluche porta la scheda al collo e reagisce con faccine e suoni a ciò che gli succede nella storia: salta, rotola o dorme. Adattata da [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), della Fondazione Micro:bit.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Saltare** | Il peluche rimbalza di continuo per tutti i 10 secondi |
| **Rotolare** | Capriole di seguito, alcune in avanti e altre di lato |
| **Dormire** | Sdraiato a pancia in su, a pancia in giù e di lato, senza muoverlo |

Scheda al collo del peluche, rivolta in avanti. Usa **solo l'accelerometro**: con il microfono, la scheda sentirebbe i propri suoni.

## Programma

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Saltare, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Saltare, function (durata) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rotolare, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rotolare, function (durata) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Dormire, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Dormire, function (durata) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

La scheda risponde da uno a due secondi dopo il movimento. Nella storia, ripeti ogni movimento finché il peluche reagisce.

## Verifica

Una persona muove il peluche e un'altra, senza guardarlo, dice dal suono che cosa sta facendo. Fate 10 movimenti in ordine sparso e contate le risposte giuste.

## Per riflettere

- Quando resta vuoto lo schermo? È meglio che il peluche non faccia nulla o che sbagli?
- Porta la sicurezza minima a 40 e a 90. Che cosa guadagna e che cosa perde la storia con ogni valore?

## Per andare oltre

- Sostituisci le classi con le scene di una storia vostra e registra di nuovo.
- Disegna le faccine con il blocco **mostra LED**.
