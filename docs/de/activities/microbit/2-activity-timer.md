# micro:bit 2. Aktivitätsuhr

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/2-temporizador-actividades.md).

**Stufe:** Klasse 7-9 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor

Die Platine sitzt am Knöchel und zählt, wie lange du gehst, springst und ruhig bist. Nach [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/) der Micro:bit Foundation.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Gehen** | Ein Durchgang langsam, einer normal und einer schnell |
| **Springen** | 10 Sekunden lang ohne Unterbrechung springen. Zwischen den Durchgängen ausruhen |
| **Ruhig** | Stehend, sitzend und mit leicht bewegtem Fuß |

Platine an der Innenseite des rechten Knöchels, Taste B nach oben.

## Programm

```javascript
let gehen = 0
let springen = 0
let ruhig = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Gehen, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Gehen, function (dauer) {
    basic.clearScreen()
    gehen += dauer
})
miModelo.alEmpezar(ClaseML.Springen, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Springen, function (dauer) {
    basic.clearScreen()
    springen += dauer
})
miModelo.alEmpezar(ClaseML.Ruhig, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Ruhig, function (dauer) {
    basic.clearScreen()
    ruhig += dauer
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(gehen / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(springen / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(ruhig / 1000))
})
```

- **A** zeigt die Sekunden mit Gehen, **B** die mit Springen und **A+B** die in Ruhe.
- Die Zeit, in der die Platine „weiß nicht“ antwortet, zählt für keine Klasse.

## Überprüfung

Setze die Platine zurück, spring 30 Sekunden, bleib 5 ruhig und drücke B. Wiederhole es im Gehen, mit A. Bei welcher Aktivität irrt sie sich häufiger? Vergleiche mit der Konfusionsmatrix im Steckbrief.

## Zum Nachdenken

- Welche Zeilen ähneln einander mehr, die vom Gehen oder die vom Springen? Sieh in den Spalten `var_x`, `var_y` und `var_z` nach.
- Versuche, das Modell zu täuschen: Spring mit dem anderen Fuß, bewege im Sitzen das Bein. Welche Beispiele fehlen ihm?

## Zum Weitermachen

- Ergänze die Klasse **Treppen steigen**, trainiere neu und zeige ihre Zeit beim Berühren des Logos.
- Trainiere einen Baum und einen kleinen Wald und vergleiche sie unter **3. Testen** mit denselben Zeilen.
