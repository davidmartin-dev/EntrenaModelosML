# micro:bit 4. Lichtschalter

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/4-interruptor-luz.md).

**Stufe:** Klasse 8-10 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor und Mikrofon

Mit der Platine am Handgelenk schaltet Klatschen das Licht ein und Winken schaltet es aus. Nach [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/) der Micro:bit Foundation. Das Original nutzt nur den Beschleunigungssensor: Hier kommt das Mikrofon dazu, denn Klatschen hört man auch.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Klatschen** | 10 Sekunden lang durchgehend klatschen, manche Durchgänge laut, andere leise |
| **Winken** | Die Hand ohne Pause hin und her schwenken |
| **Ruhig** | Hand ruhig, nach oben und nach unten. Nimm einen Durchgang auf, während in der Nähe gesprochen wird |

Platine am Handgelenk wie eine Uhr. Jede Zeile fasst eine Sekunde zusammen: Wird in dieser Sekunde nicht geklatscht, ist die Zeile falsch. Darum muss man die Geste beim Aufnehmen und auch beim Benutzen wiederholen.

## Programm mit einer Platine

Die Anzeige der Platine selbst ist das Licht.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Klatschen, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Winken, function () {
    basic.clearScreen()
})
```

## Programm mit zwei Platinen

Die Platine am Handgelenk erkennt die Geste und sendet sie per Funk. Wähle für jedes Paar eine andere Funkgruppe.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Klatschen, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("einschalten")
})
miModelo.alEmpezar(ClaseML.Winken, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("ausschalten")
})
miModelo.alEmpezar(ClaseML.Ruhig, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

Die andere Platine ist die Lampe. Ihr Programm kommt in ein neues MakeCode-Projekt, ohne Modell:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "einschalten") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "ausschalten") {
        basic.clearScreen()
    }
})
```

## Überprüfung

Mach jede Geste 10-mal, durcheinander, und notiere, ob das Licht tut, was es soll. Trage die Platine danach 2 Minuten im Alltag. Wie oft geht sie von selbst an?

## Zum Nachdenken

- Ein Wandschalter trifft immer. Für wen kann dieser hier besser sein?
- Welche Spalten nutzt das Modell mehr, die der Bewegung oder die des Klangs? Sieh ihre Wichtigkeit im Steckbrief an.
- Was passiert, wenn eine Person daneben klatscht?

## Zum Weitermachen

- Trainiere ein weiteres Projekt nur mit dem Beschleunigungssensor und vergleiche die Treffer.
- Ergänze eine Geste, die die Helligkeit halbiert.
- Lade das Projekt mit dem [Aktivierungswort](../../microbit.md#das-aktivierungswort) herunter und schalte das Licht mit „música“ ein. Was irrt sich seltener, das Wort oder das Klatschen?
