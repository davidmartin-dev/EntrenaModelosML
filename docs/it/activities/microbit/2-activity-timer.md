# micro:bit 2. Timer di attività

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/2-temporizador-actividades.md).

**Livello:** 12-15 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro

La scheda sta alla caviglia e conta quanto tempo cammini, salti e stai fermo. Adattata da [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), della Fondazione Micro:bit.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Camminare** | Una serie piano, una normale e una in fretta |
| **Saltare** | Salti di seguito per tutti i 10 secondi. Riposa tra una serie e l'altra |
| **Fermo** | In piedi, seduto e muovendo un po' il piede |

Scheda all'interno della caviglia destra, con il pulsante B verso l'alto.

## Programma

```javascript
let camminare = 0
let saltare = 0
let fermo = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Camminare, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Camminare, function (durata) {
    basic.clearScreen()
    camminare += durata
})
miModelo.alEmpezar(ClaseML.Saltare, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltare, function (durata) {
    basic.clearScreen()
    saltare += durata
})
miModelo.alEmpezar(ClaseML.Fermo, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Fermo, function (durata) {
    basic.clearScreen()
    fermo += durata
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(camminare / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltare / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(fermo / 1000))
})
```

- **A** mostra i secondi di camminata, **B** quelli di salti e **A+B** quelli da fermo.
- Il tempo in cui la scheda risponde «non lo so» non si somma a nessuna classe.

## Verifica

Riavvia la scheda, salta per 30 secondi, resta fermo 5 e premi B. Ripeti camminando, con A. Con quale attività sbaglia di più? Confronta con la matrice di confusione della scheda.

## Per riflettere

- Quali righe si somigliano di più tra loro, quelle di camminare o quelle di saltare? Guardalo nelle colonne `var_x`, `var_y` e `var_z`.
- Prova a ingannare il modello: salta con l'altro piede, muovi la gamba da seduto. Quali esempi gli mancano?

## Per andare oltre

- Aggiungi la classe **Salire le scale**, addestra di nuovo e mostra il suo tempo quando si tocca il logo.
- Addestra un albero e una piccola foresta, e confrontali in **3. Prove** con le stesse righe.
