# micro:bit 5. Sportprotokoll

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/5-registro-deportivo.md).

**Stufe:** ab Klasse 9 bis Oberstufe · **Dauer:** 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor

Die Platine notiert jede Sekunde, was die Person tut, die sie trägt. Danach werden die Daten in einer Tabellenkalkulation ausgewertet. Nach [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/) der Micro:bit Foundation.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Ruhig** | Stehend, sitzend und mit dem Arm in verschiedenen Haltungen |
| **Gehen** | Ein Durchgang langsam, einer normal und einer schnell |
| **Rennen** | Geradeaus und mit Kurven, auf dem Schulhof oder in der Turnhalle |

Platine am linken Handgelenk wie eine Uhr, Logo nach oben.

## Programm

Füge vor dem Einfügen des Programms die Erweiterung zum Aufzeichnen hinzu: in MakeCode **Erweiterungen** und **datalogger**. Ohne sie meldet das Programm einen Fehler.

```javascript
let aufnahme = false
let aktivitaet = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("aktivitaet")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    aufnahme = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    aufnahme = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    aufnahme = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("aktivitaet")
})
loops.everyInterval(1000, function () {
    if (aufnahme) {
        aktivitaet = -1
        if (miModelo.seDetecta(ClaseML.Ruhig)) {
            aktivitaet = 0
        } else if (miModelo.seDetecta(ClaseML.Gehen)) {
            aktivitaet = 1
        } else if (miModelo.seDetecta(ClaseML.Rennen)) {
            aktivitaet = 2
        }
        datalogger.log(datalogger.createCV("aktivitaet", aktivitaet))
    }
})
```

- **A** beginnt zu notieren, **B** hält an und **A+B** löscht die Daten. In der Tabelle steht 0 für ruhig, 1 für gehen, 2 für rennen und -1 für „weiß nicht“.
- Beim Laden des Programms werden die Zeilen auf der Platine gelöscht: Lade vorher die CSV-Datei herunter, mit der du trainiert hast.

## Die Daten auswerten

1. Schließe die Platine an, öffne **MY_DATA.HTM** auf dem Laufwerk **MICROBIT** und lade die CSV-Datei herunter.
2. Öffne sie in einer Tabellenkalkulation. Stehen die Aktivitäten in Spalte B, ergibt `=ZÄHLENWENN(B:B;1)` die Sekunden mit Gehen.
3. Zeichne ein Diagramm der Aktivität im Zeitverlauf.

## Überprüfung

Folge einem Plan mit Stoppuhr: 30 Sekunden ruhig, 60 gehen und 30 rennen. Vergleiche die Sekunden der Tabelle mit dem Plan.

## Zum Nachdenken

- Welche Sekunden erscheinen als „weiß nicht“? Fallen sie mit den Wechseln der Aktivität zusammen?
- Wem würden diese Daten nützen? Wer sollte sie sehen dürfen?

## Zum Weitermachen

- Zeichne bei einem Spiel eine Torhüterin und eine Mittelfeldspielerin auf, mit ihrer Erlaubnis, und vergleiche ihre Diagramme.
- Ergänze eine eigene Klasse aus einer Sportart, etwa **Werfen**.
