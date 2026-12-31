# Kit micro:bit 1. Il vaso che avvisa

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/1-maceta.md).

**Livello:** 12-15 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** umidità della terra e luce LDR · **Uscita:** semaforo

Il vaso guarda insieme la terra e la luce e avvisa con il semaforo. Continua la situazione 6 del kit, *La maceta inteligente*, che decide quando annaffiare con una soglia.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Prepara tre bicchieri di terra: secca, umida e molto bagnata. Così non bisogna aspettare giorni. Per il sole, usa una torcia o la finestra.

| Classe | Come registrarla |
| --- | --- |
| **Bene** | Terra umida o molto bagnata, con la luce dell'aula. Una serie all'ombra |
| **Serve acqua** | Terra secca. Una serie con la luce dell'aula, una all'ombra e una con la torcia |
| **Troppo sole** | Terra umida e la torcia o il sole sulla LDR, più vicino e più lontano |

- Togli e reinfila il sensore tra una serie e l'altra, senza bagnare la parte dei cavi. Se tutto resta fermo, le righe vengono uguali e si scartano.
- Guarda nel grafico se il numero sale o scende quando si bagna la terra. Dipende dal modulo.
- Pulisci e asciuga il sensore alla fine: si rovina se resta nella terra bagnata.

## Programma

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Bene, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.ServeAcqua, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.TroppoSole, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Con **cambia classe dopo 3 misure uguali**, un'ombra di passaggio non cambia l'avviso.

## Verifica

Prepara 12 situazioni in ordine sparso: 4 di ogni classe, con un'altra terra o un'altra pianta. Annota ciò che ti aspettavi e ciò che dice il semaforo.

## Modello o regola?

Scrivete le regole con due soglie: una per la terra e una per la luce. Confrontatele con le domande dell'albero. Che cosa deve dire il vaso con terra secca e molto sole? Nell'attività l'abbiamo deciso noi. Dove è scritto nel modello?

## Per riflettere

- Va bene lo stesso modello per un cactus?
- Chi ha deciso che cosa è «troppo» sole, il modello o chi ha registrato le righe?

## Per andare oltre

- Usa il servo per girare un ombrellone di cartone con «Troppo sole».
- Guarda nella scheda del modello quale sensore pesa di più e prova a togliere l'altro.
