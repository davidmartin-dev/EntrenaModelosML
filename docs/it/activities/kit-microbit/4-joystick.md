# Kit micro:bit 4. Gesti con il joystick

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/4-joystick.md).

**Livello:** 12-16 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 · **Sensori:** joystick · **Uscita:** striscia di led (facoltativa)

Ogni gesto con il joystick accende un colore, come le mosse di un videogioco. Continua la situazione 10 del kit, *Atrapa la moneda*, dove il joystick muove il personaggio.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Fermo** | Senza toccarlo, e anche con il dito sopra senza muoverlo |
| **Cerchio** | Giri completi lungo il bordo, uno o più al secondo. Alcune serie in un senso e altre nell'altro |
| **Zigzag** | Da un lato all'altro, sinistra e destra, senza fermarsi |
| **Scossa** | Colpi brevi e rapidi verso l'alto e verso il basso |

Chi registra ha già il gesto in corso prima che un'altra persona prema **A**. Tieni il joystick sempre nella stessa posizione.

## Programma

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Fermo, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Cerchio, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zigzag, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Scossa, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Verifica

Una persona fa 12 gesti in ordine sparso e un'altra, senza guardare la mano, li indovina dal colore. Poi cambiate persona: indovina ugualmente con chi non ha registrato?

## Modello o regola?

Per sapere se il joystick è a sinistra basta una regola. Per riconoscere un cerchio bisogna vedere come cambiano i due assi per un secondo. Guardate nella scheda del modello le colonne di variazione, `joystick_x_var` e `joystick_y_var`: come sono in ogni gesto?

## Per riflettere

- Il modello non conosce l'ordine delle posizioni, solo la media, la variazione, il minimo e il massimo. Può distinguere un cerchio verso destra da uno verso sinistra?
- Quale dei tuoi gesti si confonderebbe con «Cerchio»?

## Per andare oltre

- Inventa un gesto tuo e aggiungilo come nuova classe.
- Fai una password: due gesti di seguito, in ordine, aprono una porta con il servo.
