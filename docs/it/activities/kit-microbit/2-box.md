# Kit micro:bit 2. La scatola che sente chi la tocca

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/2-caja.md).

**Livello:** 12-15 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro della scheda, vibrazione e luce LDR · **Uscite:** semaforo e cicalino

La scatola distingue se la muovono, la colpiscono o la aprono, e fa scattare l'allarme solo quando serve. Continua la situazione 5 del kit, *Sistema de alarma para una caja secreta*, che avvisa con un magnete e un sensore Reed.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Usa una scatola opaca con coperchio. Dentro vanno la scheda con le sue pile, il sensore di vibrazione attaccato al fondo e la LDR rivolta verso il coperchio. Il semaforo spunta da un foro.

| Classe | Come registrarla |
| --- | --- |
| **A riposo** | Chiusa e ferma. Una serie con qualcuno che cammina vicino o si appoggia al tavolo |
| **La muovono** | Chiusa e in mano: sollevarla, girarla e portarla da un posto all'altro senza fermarsi |
| **La colpiscono** | Chiusa, con colpi leggeri delle nocche, uno o più al secondo |
| **Aperta** | Coperchio tolto. Una serie con molta luce, una con poca e una infilando la mano |

Registra dal lettore, con il cavo da un foro: con la scatola chiusa non si arriva ai pulsanti.

## Programma

```javascript
let volte = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.ARiposo, function () {
    basic.showNumber(volte)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.LaMuovono, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.LaColpiscono, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Aperta, function () {
    volte += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Verifica

Una persona del gruppo fa 12 azioni in ordine sparso e le altre, senza guardare, dicono che cosa ha fatto dal semaforo e dai suoni. Poi lascia la scatola dieci minuti su un tavolo con gente che lavora: quanti falsi allarmi dà?

## Modello o regola?

Per sapere se è aperta bastano un sensore e un «se... allora». E per distinguere un colpo da un movimento? Guardate le due classi nel grafico e provate a scrivere la regola.

## Per riflettere

- Che cosa succede se qualcuno la apre al buio?
- Che cosa è peggio per questa scatola, un falso allarme o un furto senza avviso? Cambieresti la sicurezza minima?

## Per andare oltre

- Aggiungi il sensore Reed con il magnete sul coperchio. Controlla prima nel grafico che cambi: nelle nostre prove non sempre ha risposto.
- Muovi un chiavistello con il servo quando la scatola è «A riposo».
