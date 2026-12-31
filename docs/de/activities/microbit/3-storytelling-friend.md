# micro:bit 3. Geschichtenfreund

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/3-amigo-cuentacuentos.md).

**Stufe:** Klasse 7-8 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 3 oder 4 · **Sensoren:** Beschleunigungssensor

Ein Kuscheltier trägt die Platine um den Hals und reagiert mit Gesichtern und Klängen auf das, was ihm in der Geschichte passiert: Es springt, rollt oder schläft. Nach [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/) der Micro:bit Foundation.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Springen** | Das Kuscheltier hüpft 10 Sekunden lang ohne Unterbrechung |
| **Rollen** | Purzelbäume hintereinander, teils nach vorn, teils zur Seite |
| **Schlafen** | Auf dem Rücken, auf dem Bauch und auf der Seite liegend, ohne Bewegung |

Platine am Hals des Kuscheltiers, nach vorn gerichtet. Nimm **nur den Beschleunigungssensor**: Mit dem Mikrofon würde die Platine ihre eigenen Klänge hören.

## Programm

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Springen, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Springen, function (dauer) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rollen, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rollen, function (dauer) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Schlafen, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Schlafen, function (dauer) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

Die Platine antwortet ein bis zwei Sekunden nach der Bewegung. Wiederhole in der Geschichte jede Bewegung, bis das Kuscheltier reagiert.

## Überprüfung

Eine Person bewegt das Kuscheltier, eine andere sagt, ohne hinzusehen, am Klang, was es tut. Macht 10 Bewegungen durcheinander und zählt die Treffer.

## Zum Nachdenken

- Wann bleibt die Anzeige leer? Ist es besser, wenn das Kuscheltier nichts tut oder wenn es sich irrt?
- Stelle die Mindestsicherheit auf 40 und auf 90. Was gewinnt und was verliert die Geschichte bei jedem Wert?

## Zum Weitermachen

- Ersetze die Klassen durch Szenen einer eigenen Geschichte und nimm neu auf.
- Zeichne die Gesichter mit dem Block **zeige LEDs**.
