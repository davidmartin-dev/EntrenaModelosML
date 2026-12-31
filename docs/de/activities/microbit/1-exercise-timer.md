# micro:bit 1. Trainingsuhr

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/1-temporizador-ejercicio.md).

**Stufe:** Klasse 7-8 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor

Die Platine sitzt am Handgelenk, erkennt, ob du dich bewegst, und zählt die Sekunden mit Bewegung und mit Pause. Nach [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/) der Micro:bit Foundation.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Bewegung** | Auf der Stelle laufen, Hampelmänner machen und schnell gehen: je ein Durchgang mit 10 Zeilen |
| **Ohne Bewegung** | Still stehen, mit aufgelegtem Arm und mit der Hand nach oben: je Haltung ein Durchgang |

Platine am Handgelenk, immer am selben und mit dem Logo zur selben Seite.

## Programm

```javascript
let bewegung = 0
let ruhe = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Bewegung, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Bewegung, function (dauer) {
    basic.clearScreen()
    bewegung += dauer
})
miModelo.alEmpezar(ClaseML.OhneBewegung, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.OhneBewegung, function (dauer) {
    basic.clearScreen()
    ruhe += dauer
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(bewegung / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(ruhe / 1000))
})
```

- Taste **A** zeigt die Sekunden mit Bewegung, Taste **B** die mit Pause. Die Reset-Taste auf der Rückseite setzt sie auf null.
- Die Zeit wird **am Ende** jeder Klasse addiert. Um die Bewegungszeit zu sehen, halte still, bevor du A drückst.
- Mit zwei Klassen und Mindestsicherheit 50 antwortet die Platine nie „weiß nicht“, und es geht keine Zeit verloren.
- Mit 2 gleichen Messungen unterbricht eine einzelne Sekunde die Zählung nicht. Die Platine braucht etwa zwei Sekunden, bis sie das Gesicht wechselt.

## Überprüfung

Setze die Platine zurück, bewege dich 30 Sekunden nach Stoppuhr, bleib 5 Sekunden ruhig und drücke A. Notiere die Zahl und wiederhole es dreimal. Wie weit liegt sie von 30 entfernt?

## Zum Nachdenken

- Welche Frage stellt der Baum im Steckbrief des Modells zuerst? Könntest du diese Regel ohne maschinelles Lernen selbst schreiben?
- Gib die Platine einer anderen Person. Klappt es noch? Und am Knöchel?
- Was passiert bei Kniebeugen, wenn du sie nicht aufgenommen hast?

## Zum Weitermachen

- Nimm Zeilen einer anderen Person der Gruppe auf, trainiere neu und wiederhole die Überprüfung.
- Lass bei 60 Sekunden eine Melodie erklingen.
