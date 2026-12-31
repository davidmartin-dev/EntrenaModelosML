# Kit micro:bit 3. Parcheggiare meglio

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/3-aparcar.md).

**Livello:** 13-16 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** ultrasuoni · **Uscite:** semaforo e cicalino

L'assistente non guarda solo a che distanza è l'auto, ma anche come si muove. Continua la situazione 9 del kit, *Aparcar con el oído*, che suona tanto più in fretta quanto più è vicina.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Attacca il sensore alla «parete», all'altezza di una scatola da scarpe che fa da auto. Segna sul pavimento 20, 100 e 200 cm.

| Classe | Come registrarla |
| --- | --- |
| **Fermo** | Auto ferma. Una serie a 20 cm, una a 100 e una a 200 |
| **Arriva piano** | Da 200 a 50 cm in 10 secondi |
| **Arriva veloce** | Da 200 a 20 cm in 3 secondi. Ferma la registrazione all'arrivo e ripeti 10 volte |
| **Si allontana** | Da 20 a 200 cm, a volte piano e a volte in fretta |

- Comincia a muovere l'auto prima di premere **A**. All'arrivo, premi di nuovo **A** per fermare: una riga con l'auto già ferma sarebbe nella classe sbagliata.
- Con l'auto ferma quasi tutte le righe sono uguali. Spostala di qualche centimetro tra una serie e l'altra.
- Tieni la scatola di fronte: se si storta, l'eco si perde e il sensore segna 400.

## Programma

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Fermo, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.ArrivaPiano, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.ArrivaVeloce, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.SiAllontana, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Unisci le due idee: il modello dice come si muove e una regola guarda se è vicina.

## Verifica

Fate 5 volte ogni movimento, in ordine sparso, e annotate la risposta. L'avviso impiega da uno a due secondi. Quanto avanza l'auto in quel tempo?

## Modello o regola?

Qui la regola è una buona rivale. Prova con `eco_cambio`: se è molto negativo, arriva veloce. Scrivete i limiti a mano e confrontate le risposte giuste con lo stesso CSV di prova. Vale la pena il modello?

## Per riflettere

- Che cosa succede se passa davanti una persona? E con un'auto coperta di stoffa?
- Lasceresti che un'auto vera frenasse da sola con questo modello? Che cos'altro le chiederesti?

## Per andare oltre

- Abbassa una sbarra con il servo quando l'auto «Arriva veloce».
- Registra anche una persona che cammina e aggiungi una classe per lei.
