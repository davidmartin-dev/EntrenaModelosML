# CyberPi 2. Die bewachte Kiste

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/cyberpi/2-caja-vigilada.md).

**Stufe:** Klasse 7-9 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Abstand und Licht

Die Sensoren liegen in einer Kiste mit Deckel, die Platine ist draußen. Sie erkennt, ob die Kiste geschlossen oder offen ist oder ob jemand hineingegriffen hat, und zählt, wie oft sie geöffnet wurde.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Klebe beide Sensoren mit Blick zum Deckel auf den Boden der Kiste und führe das Kabel durch ein Loch nach draußen.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Geschlossen** | Deckel drauf. Ein Durchgang mit Licht im Raum, einer ohne und einer mit einem kleinen Gegenstand darin |
| **Offen** | Ohne Deckel. Ein Durchgang am Fenster, einer weiter weg und einer bei heruntergelassenem Rollladen |
| **Hand drin** | Die Hand greift hinein und bewegt sich in verschiedenen Höhen, ohne die Sensoren zu berühren |

Mit Deckel ändern sich die Werte kaum, und viele Zeilen sind gleich. Bewege Deckel oder Kiste zwischen den Zeilen ein wenig.

## Programm mit Blöcken

```text
wenn CyberPi startet
Modell verwenden [Text aus modell.txt]
setze Variable „anzahl“ auf 0
wiederhole fortlaufend
    messen und entscheiden (1 Sekunde)
    Antwort auf dem Bildschirm zeigen
    falls <hat [Hand drin] gerade begonnen?> dann
        schalte die Lichter auf Rot
        erhöhe Variable „anzahl“ um 1
    falls <ist die Klasse [Geschlossen]?> dann
        schalte die Lichter aus
    zeige „anzahl“ auf dem Bildschirm
```

## Programm in Python

```python
anzahl = 0


def al_empezar(clase):
    global anzahl
    if clase == "Hand drin":
        anzahl += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Offen":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Haende: %d" % anzahl)
```

`al_empezar` und **hat … gerade begonnen?** reagieren nur beim Wechsel der Klasse. Darum zählt eine Hand, die zehn Sekunden drin ist, nur einmal.

## Überprüfung

Schreib eine ungeordnete Liste, in der jede Situation 5-mal vorkommt. Eine Person liest vor, eine andere führt sie aus, und eine dritte notiert, was die Platine sagt. Stell die Kiste danach woanders hin und wiederhole es.

## Zum Nachdenken

- Würde ein einziger Sensor genügen? Trainiere ein weiteres Projekt nur mit dem Licht und vergleiche die Treffer.
- Was passiert nachts bei ausgeschaltetem Licht? Hattest du das aufgenommen?
- In welchen Fällen wäre es unfair, jemanden so ohne Hinweis zu überwachen?

## Zum Weitermachen

- Ergänze die Klasse „Kiste leer“, die meldet, wenn der Gegenstand weg ist.
- Zeige den gemessenen Abstand auf dem Bildschirm: `valores["distancia"]` oder **Messwert von [Abstand]**.
