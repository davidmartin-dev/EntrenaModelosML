# CyberPi 1. Trainingsuhr

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/cyberpi/1-temporizador-ejercicio.md).

**Stufe:** Klasse 7-8 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor (auf der Platine)

Die Platine liegt in der Hand oder ist am Arm befestigt, erkennt, ob du dich bewegst, und zählt die Sekunden mit Bewegung.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Bewegung** | Auf der Stelle laufen, Hampelmänner machen und schnell gehen: je ein Durchgang |
| **Pause** | Stehend, auf einem Stuhl und mit langsam bewegter Hand: je ein Durchgang |

Das Kabel muss beim Aufnehmen angeschlossen sein. Lass es locker, bleib nah am Computer und lass jemand anderen das Kabel halten.

## Programm mit Blöcken

```text
wenn CyberPi startet
Modell verwenden [Text aus modell.txt]
setze Variable „bewegung“ auf 0
wiederhole fortlaufend
    messen und entscheiden (1 Sekunde)
    Antwort auf dem Bildschirm zeigen
    falls <ist die Klasse [Bewegung]?> dann
        erhöhe Variable „bewegung“ um 1
    zeige „bewegung“ auf dem Bildschirm
```

## Programm in Python

```python
bewegung = 0


def al_empezar(clase):
    if clase == "Bewegung":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global bewegung
    if clase == "Bewegung":
        bewegung += 1
    cyberpi.console.println("Summe: %d s" % bewegung)
```

Jede Messung dauert eine Sekunde. Messungen zählen heißt also Sekunden zählen, mit etwas Verzögerung. Die Zählung beginnt beim Einschalten der Platine bei 0.

## Überprüfung

Schalte die Platine ein, bewege dich 30 Sekunden nach Stoppuhr und bleib dann ruhig. Notiere die Summe und wiederhole es dreimal. Wie weit liegt sie von 30 entfernt?

## Zum Nachdenken

- Welche Frage stellt der Baum im Steckbrief des Modells zuerst? Könntest du diese Regel ohne maschinelles Lernen selbst schreiben?
- Gib die Platine einer anderen Person. Klappt es noch?
- Was passiert bei Kniebeugen, wenn du sie nicht aufgenommen hast?

## Zum Weitermachen

- Trenne „Gehen“ und „Springen“ in zwei Klassen und zähle beide.
- Schalte die Lichter nach mehr als 60 Sekunden auf Rot.
