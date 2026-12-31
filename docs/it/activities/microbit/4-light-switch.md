# micro:bit 4. Interruttore della luce

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/4-interruptor-luz.md).

**Livello:** 13-16 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro e microfono

Con la scheda al polso, un battito di mani accende la luce e un saluto la spegne. Adattata da [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), della Fondazione Micro:bit. L'originale usa solo l'accelerometro: qui si aggiunge il microfono, perché i battiti di mani si sentono anche.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Battito** | Battiti di mani di seguito per tutti i 10 secondi, alcune serie forti e altre deboli |
| **Saluto** | Agitare la mano da un lato all'altro senza fermarsi |
| **Fermo** | Mano ferma, verso l'alto e verso il basso. Registra una serie con gente che parla vicino |

Scheda al polso, come un orologio. Ogni riga riassume un secondo: se in quel secondo non c'è nessun battito, la riga è sbagliata. Per questo bisogna ripetere il gesto mentre si registra e anche quando la si usa.

## Programma con una scheda

È lo schermo stesso della scheda a fare da luce.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Battito, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Saluto, function () {
    basic.clearScreen()
})
```

## Programma con due schede

La scheda al polso riconosce il gesto e lo invia via radio. Scegli un gruppo radio diverso per ogni coppia.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Battito, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("accendi")
})
miModelo.alEmpezar(ClaseML.Saluto, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("spegni")
})
miModelo.alEmpezar(ClaseML.Fermo, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

L'altra scheda fa da lampada. Il suo programma va in un nuovo progetto MakeCode, senza modello:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "accendi") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "spegni") {
        basic.clearScreen()
    }
})
```

## Verifica

Fai 10 volte ogni gesto, in ordine sparso, e annota se la luce fa ciò che deve. Poi tieni la scheda 2 minuti facendo vita normale. Quante volte si accende da sola?

## Per riflettere

- Un interruttore a parete non sbaglia mai. Per chi può essere meglio questo?
- Quali colonne usa di più il modello, quelle del movimento o quelle del suono? Guarda la loro importanza nella scheda.
- Che cosa succede se batte le mani un'altra persona lì accanto?

## Per andare oltre

- Addestra un altro progetto solo con l'accelerometro e confronta le risposte giuste.
- Aggiungi un gesto che dimezzi la luminosità.
- Scarica il progetto con la [parola di attivazione](../../microbit.md#la-parola-di-attivazione) e accendi la luce dicendo «música». Che cosa sbaglia meno, la parola o il battito?
