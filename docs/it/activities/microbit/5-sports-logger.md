# micro:bit 5. Diario sportivo

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/5-registro-deportivo.md).

**Livello:** 14-18 anni · **Durata:** 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro

La scheda annota ogni secondo che cosa sta facendo chi la porta. Poi i dati si analizzano in un foglio di calcolo. Adattata da [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), della Fondazione Micro:bit.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Fermo** | In piedi, seduto e con il braccio in diverse posture |
| **Camminare** | Una serie piano, una normale e una in fretta |
| **Correre** | In linea retta e con curve, in cortile o in palestra |

Scheda al polso sinistro, come un orologio, con il logo verso l'alto.

## Programma

Prima di incollarlo, aggiungi l'estensione di registrazione: in MakeCode, **Estensioni** e **datalogger**. Senza, il programma dà errore.

```javascript
let registrando = false
let attivita = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("attivita")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    registrando = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    registrando = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    registrando = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("attivita")
})
loops.everyInterval(1000, function () {
    if (registrando) {
        attivita = -1
        if (miModelo.seDetecta(ClaseML.Fermo)) {
            attivita = 0
        } else if (miModelo.seDetecta(ClaseML.Camminare)) {
            attivita = 1
        } else if (miModelo.seDetecta(ClaseML.Correre)) {
            attivita = 2
        }
        datalogger.log(datalogger.createCV("attivita", attivita))
    }
})
```

- **A** comincia ad annotare, **B** ferma e **A+B** cancella i dati. Nella tabella, 0 è fermo, 1 camminare, 2 correre e -1 «non lo so».
- Caricare il programma cancella le righe presenti sulla scheda: scarica prima il CSV con cui hai addestrato.

## Analizzare i dati

1. Collega la scheda, apri **MY_DATA.HTM** nell'unità **MICROBIT** e scarica il CSV.
2. Aprilo in un foglio di calcolo. Se le attività sono nella colonna B, `=CONTA.SE(B:B;1)` dà i secondi di camminata.
3. Disegna un grafico dell'attività nel tempo.

## Verifica

Segui un piano con il cronometro: 30 secondi fermo, 60 camminando e 30 correndo. Confronta i secondi della tabella con il piano.

## Per riflettere

- Quali secondi risultano «non lo so»? Coincidono con i cambi di attività?
- A chi servirebbero questi dati? Chi dovrebbe poterli vedere?

## Per andare oltre

- Registra una portiera e una centrocampista durante una partita, con il loro permesso, e confronta i loro grafici.
- Aggiungi una classe tua, presa da uno sport, come **Lanciare**.
