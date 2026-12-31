# CyberPi 3. Annaffio la pianta?

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/cyberpi/3-riego.md).

**Livello:** 13-16 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** umidità del suolo e luce

La scheda guarda la terra e la luce e consiglia se annaffiare. Se la terra è secca ma c'è molto sole, è meglio aspettare che cali, perché una parte dell'acqua evapora.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Prepara due vasi, uno con terra secca e uno appena annaffiato, e una lampada che faccia da sole. Infila nella terra solo le punte del sensore: la parte elettronica non si può bagnare.

| Classe | Come registrarla |
| --- | --- |
| **Annaffiare** | Terra secca e poca luce. Una serie in ogni zona del vaso |
| **Aspettare** | Terra secca e la lampada vicino al sensore di luce, a diverse distanze |
| **Non annaffiare** | Terra umida, alcune serie con la lampada e altre senza |

Togli il sensore e reinfilalo tra una serie e l'altra. Per avere valori intermedi, versa un po' d'acqua nel vaso secco e registra un'altra serie: il gruppo decide se bisogna ancora annaffiare.

## Programma con i blocchi

```text
quando si avvia CyberPi
usa il modello [testo di modello.txt]
sicurezza minima [70] %
per sempre
    misura e decidi (1 secondo)
    mostra la risposta sullo schermo
    se <la classe è [Annaffiare]?> allora
        accendi le luci in blu
    altrimenti
        spegni le luci
```

## Programma in Python

Cambia anche `SEGURIDAD = 60` in `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Annaffiare":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Aspettare":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Non annaffiare":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Suolo: %d" % valores["suelo"])
```

## Verifica

Prova con un vaso che non hai usato per registrare. Prima di guardare la scheda, ogni persona del gruppo dice se lo annaffierebbe. Siete d'accordo tra voi? E con la scheda?

## Per riflettere

- Disegna l'albero del modello. Chiede prima della terra o della luce? Perché?
- Il modello ha imparato il vostro criterio. Che cosa succederebbe se l'avesse registrato qualcuno che non sa nulla di piante?
- Un cactus e una felce non hanno bisogno della stessa cosa. Va bene lo stesso modello?

## Per andare oltre

- Aggiungi il sensore di temperatura e dell'aria (Humiture) e registra in giorni diversi.
- Lascia la scheda con una batteria e annota per una settimana ciò che consiglia.
