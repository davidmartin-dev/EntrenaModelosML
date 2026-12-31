# CyberPi 2. La scatola sorvegliata

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/cyberpi/2-caja-vigilada.md).

**Livello:** 12-15 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** distanza e luce

I sensori stanno dentro una scatola con coperchio e la scheda, fuori. Capisce se la scatola è chiusa, aperta o se qualcuno ci ha messo la mano, e conta quante volte l'hanno aperta.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Attacca i due sensori sul fondo della scatola, rivolti verso il coperchio, e fai uscire il cavo da un foro.

| Classe | Come registrarla |
| --- | --- |
| **Chiusa** | Coperchio chiuso. Una serie con la luce dell'aula accesa, una spenta e una con un piccolo oggetto dentro |
| **Aperta** | Senza coperchio. Una serie vicino alla finestra, una lontano e una con la tapparella abbassata |
| **Mano dentro** | La mano che entra e si muove a diverse altezze, senza toccare i sensori |

Con il coperchio chiuso i valori quasi non cambiano e molte righe saranno uguali. Muovi un po' il coperchio o la scatola tra una riga e l'altra.

## Programma con i blocchi

```text
quando si avvia CyberPi
usa il modello [testo di modello.txt]
porta la variabile «volte» a 0
per sempre
    misura e decidi (1 secondo)
    mostra la risposta sullo schermo
    se <è appena iniziata [Mano dentro]?> allora
        accendi le luci in rosso
        aggiungi 1 alla variabile «volte»
    se <la classe è [Chiusa]?> allora
        spegni le luci
    mostra «volte» sullo schermo
```

## Programma in Python

```python
volte = 0


def al_empezar(clase):
    global volte
    if clase == "Mano dentro":
        volte += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Aperta":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Mani: %d" % volte)
```

`al_empezar` e **è appena iniziata …?** agiscono solo al cambio di classe. Per questo una mano che resta dentro dieci secondi conta una volta.

## Verifica

Scrivi un elenco disordinato con 5 volte ogni situazione. Una persona lo legge, un'altra esegue e un'altra annota ciò che dice la scheda. Poi sposta la scatola e ripeti.

## Per riflettere

- Basterebbe un solo sensore? Addestra un altro progetto solo con la luce e confronta le risposte giuste.
- Che cosa succede di notte, con la luce spenta? L'avevi registrato?
- In quali casi sarebbe ingiusto sorvegliare qualcuno così, senza avvisare?

## Per andare oltre

- Aggiungi la classe «Scatola vuota» per avvisare se hanno preso l'oggetto.
- Mostra sullo schermo la distanza misurata: `valores["distancia"]` o **valore misurato di [distanza]**.
