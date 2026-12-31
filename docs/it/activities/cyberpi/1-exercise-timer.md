# CyberPi 1. Timer di esercizio

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/cyberpi/1-temporizador-ejercicio.md).

**Livello:** 12-14 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro (nella scheda)

La scheda si tiene in mano o si fissa al braccio, capisce se ti stai muovendo e conta i secondi di esercizio.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Esercizio** | Correre sul posto, fare salti a gambe aperte e camminare in fretta: una serie per ogni cosa |
| **Riposo** | In piedi, su una sedia e muovendo piano la mano: una serie per ogni cosa |

Il cavo deve restare collegato mentre registri. Lascialo lento, muoviti vicino al computer e fallo tenere a un'altra persona.

## Programma con i blocchi

```text
quando si avvia CyberPi
usa il modello [testo di modello.txt]
porta la variabile «esercizio» a 0
per sempre
    misura e decidi (1 secondo)
    mostra la risposta sullo schermo
    se <la classe è [Esercizio]?> allora
        aggiungi 1 alla variabile «esercizio»
    mostra «esercizio» sullo schermo
```

## Programma in Python

```python
esercizio = 0


def al_empezar(clase):
    if clase == "Esercizio":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global esercizio
    if clase == "Esercizio":
        esercizio += 1
    cyberpi.console.println("Totale: %d s" % esercizio)
```

Ogni misura dura un secondo, quindi contare le misure è contare i secondi, con un piccolo ritardo. Il conteggio parte da 0 quando si accende la scheda.

## Verifica

Accendi la scheda, fai esercizio per 30 secondi con un cronometro e resta fermo. Annota il totale e ripeti tre volte. Quanto si allontana da 30?

## Per riflettere

- Nella scheda del modello, quale domanda fa per prima l'albero? Potresti scrivere tu quella regola senza apprendimento automatico?
- Passa la scheda a un'altra persona. Funziona ancora?
- Che cosa succede se fai dei piegamenti sulle gambe e non li hai registrati?

## Per andare oltre

- Separa «Camminare» e «Saltare» in due classi e conta ciascuna.
- Accendi le luci in rosso dopo 60 secondi.
