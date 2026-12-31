# Kit micro:bit 5. Suoni dell'aula

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/5-sonidos.md).

**Livello:** 14-18 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 3 · **Sensori:** microfono della scheda, per altezza · **Uscita:** striscia di led (facoltativa)

Una lampada che si accende e si spegne battendo le mani, e che non si confonde con il rumore della classe.

Leggi prima i [passi comuni](README.md#passi-comuni) e [Riconoscere i suoni](../../microbit-kit.md#riconoscere-suoni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Battito** | Battiti di mani di seguito, almeno uno al secondo. Una serie da vicino, una a due metri e una con un'altra persona |
| **Fischietto** | Soffiare senza fermarsi, con brevi pause per respirare. Va bene un flauto |
| **Voce** | Parlare normalmente. Una voce diversa in ogni serie |
| **Silenzio** | Senza parlare, con il rumore di fondo dell'aula |
| **Rumore di classe** | Spostare sedie, aprire lo zaino, camminare e varie persone che parlano lontano |

Fate a turno con gli altri gruppi per registrare: il microfono sente tutta la classe.

## Programma

```javascript
let accesa = false
function lampara() {
    if (accesa) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Battito, function () {
    accesa = !(accesa)
    lampara()
})
miModelo.alEmpezar(ClaseML.Fischietto, function () {
    accesa = false
    lampara()
})
```

Il programma non suona e non muove il servo: il microfono li sentirebbe.

## Verifica

1. Fate 20 volte ogni suono, in ordine sparso, e guardate nel lettore ciò che risponde la scheda. Aspettate due secondi tra l'uno e l'altro.
2. Lasciate la scheda dieci minuti con la classe che lavora. Quante volte si accende da sola?

## Modello o regola?

Un normale interruttore a battito guarda solo se il suono è forte. Che cosa gli succede quando cade un libro? Guardate nel grafico quali bande salgono con il fischietto e con la voce.

## Per riflettere

- Se togli la classe «Rumore di classe» e addestri di nuovo, che cosa risponde la scheda quando qualcuno trascina una sedia?
- La scheda non salva ciò che si dice. Come lo dimostreresti a qualcuno che non si fida?

## Per andare oltre

- Porta la sicurezza minima a 80. Sbaglia meno? Risponde meno?
- Confronta questi battiti con quelli dell'[interruttore della luce](../microbit/4-light-switch.md), che usa l'accelerometro al polso.
