# CyberPi 4. Comandi con un oggetto colorato

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/cyberpi/4-ordenes-color.md).

**Livello:** 14-18 anni · **Durata:** 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** Smart Camera

La telecamera segue un oggetto di un colore vivace e la scheda capisce dove lo metti: a sinistra, a destra o vicino. Serve per dare comandi senza toccare nulla.

> **Non provata con una telecamera reale.** Provala prima di portarla in classe.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

La telecamera non invia l'immagine. Dice solo se vede il colore (`cam_visto`), dove (`cam_x`, `cam_y`) e la sua grandezza (`cam_ancho`, `cam_alto`). Tanto basta per questa attività e non si salva nessuna foto di nessuno.

Prima di registrare, nella schermata dei sensori, metti l'oggetto davanti alla telecamera e premi **B** perché impari il colore. Usa sempre lo stesso oggetto e lascia ferma la telecamera.

| Classe | Come registrarla |
| --- | --- |
| **Sinistra** | L'oggetto a sinistra dell'immagine, a varie altezze e distanze |
| **Destra** | Lo stesso, a destra |
| **Vicino** | L'oggetto al centro e molto vicino alla telecamera |
| **Niente** | Senza oggetto, e l'oggetto al centro ma lontano |

## Programma in Python

In questa attività usa Python: la schermata dei sensori permette di mostrare di nuovo il colore. Tieni premuto **A** finché compare, premi **B** con l'oggetto davanti ed esci con **A**.

```python
def al_empezar(clase):
    if clase == "Sinistra":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Destra":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Vicino":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Verifica

Fai 5 volte ogni comando, in ordine sparso. Ripeti con un'altra luce e un altro sfondo. Che cosa sbaglia prima, il modello o la telecamera? Guarda `cam_visto` nella schermata dei sensori per saperlo.

## Per riflettere

- Potresti scrivere le regole a mano con `cam_x`? Che cosa si guadagna addestrando un modello?
- Se qualcuno ha una maglietta dello stesso colore, che cosa succede?
- Questa telecamera non distingue un cane da un gatto. Quali dati servirebbero per farlo?

## Per andare oltre

- Con un mBot2, fai in modo che ogni comando muova le ruote. La prima volta metti il robot sopra una scatola, perché non cada.
- Aggiungi «Su» e «Giù».
