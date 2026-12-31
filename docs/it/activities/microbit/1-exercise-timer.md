# micro:bit 1. Timer di esercizio

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/1-temporizador-ejercicio.md).

**Livello:** 12-14 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro

La scheda sta al polso, capisce se ti stai muovendo e conta i secondi di esercizio e di riposo. Adattata da [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), della Fondazione Micro:bit.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Esercizio** | Correre sul posto, fare salti a gambe aperte e camminare in fretta: una serie di 10 righe per ogni cosa |
| **Senza esercizio** | Senza muoversi, in piedi, con il braccio appoggiato e con la mano in alto: una serie per ogni postura |

Scheda al polso, sempre lo stesso e con il logo verso lo stesso lato.

## Programma

```javascript
let esercizio = 0
let riposo = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Esercizio, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Esercizio, function (durata) {
    basic.clearScreen()
    esercizio += durata
})
miModelo.alEmpezar(ClaseML.SenzaEsercizio, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SenzaEsercizio, function (durata) {
    basic.clearScreen()
    riposo += durata
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(esercizio / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(riposo / 1000))
})
```

- Il pulsante **A** mostra i secondi di esercizio e il **B** quelli di riposo. Il pulsante di reset, dietro la scheda, li azzera.
- Il tempo si somma **alla fine** di ogni classe. Per vedere quello di esercizio, fermati prima di premere A.
- Con due classi e sicurezza minima 50, la scheda non risponde mai «non lo so» e non si perde tempo.
- Con 2 misure uguali, un secondo isolato non interrompe il conteggio. La scheda impiega circa due secondi a cambiare faccina.

## Verifica

Riavvia la scheda, fai esercizio per 30 secondi con un cronometro, resta fermo 5 secondi e premi A. Annota il numero e ripeti tre volte. Quanto si allontana da 30?

## Per riflettere

- Nella scheda del modello, quale domanda fa per prima l'albero? Potresti scrivere tu quella regola senza apprendimento automatico?
- Passa la scheda a un'altra persona. Funziona ancora? E alla caviglia?
- Che cosa succede se fai dei piegamenti sulle gambe e non li hai registrati?

## Per andare oltre

- Registra righe di un'altra persona del gruppo, addestra di nuovo e ripeti la verifica.
- Fai suonare una melodia quando si arriva a 60 secondi.
