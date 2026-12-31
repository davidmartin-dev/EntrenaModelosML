# micro:bit-Kit 4. Gesten mit dem Joystick

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-microbit/4-joystick.md).

**Stufe:** Klasse 7-10 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 · **Sensoren:** Joystick · **Ausgang:** LED-Streifen (optional)

Jede Geste mit dem Joystick schaltet eine Farbe ein, wie die Tricks in einem Videospiel. Baut auf Lernsituation 10 des Kits auf, *Atrapa la moneda*, in der der Joystick die Figur bewegt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Ruhig** | Ohne ihn zu berühren, und auch mit dem Finger darauf, ohne ihn zu bewegen |
| **Kreis** | Ganze Runden am Rand entlang, eine oder mehr pro Sekunde. Einige Durchgänge in die eine Richtung, andere in die andere |
| **Zickzack** | Hin und her, links und rechts, ohne Pause |
| **Rütteln** | Kurze, schnelle Stöße nach oben und unten |

Wer aufnimmt, macht die Geste schon, bevor jemand anderes **A** drückt. Halte den Joystick immer in derselben Lage.

## Programm

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Ruhig, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Kreis, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zickzack, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Rutteln, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Überprüfung

Eine Person macht 12 Gesten durcheinander, eine andere errät sie an der Farbe, ohne auf die Hand zu sehen. Tauscht dann die Person: Klappt es bei jemandem, der nicht aufgenommen hat, genauso gut?

## Modell oder Regel?

Ob der Joystick links steht, erkennt man mit einer Regel. Für einen Kreis muss man sehen, wie sich beide Achsen eine Sekunde lang ändern. Seht euch im Steckbrief die Spalten der Schwankung an, `joystick_x_var` und `joystick_y_var`: Wie sind sie bei jeder Geste?

## Zum Nachdenken

- Das Modell kennt die Reihenfolge der Positionen nicht, nur Mittelwert, Schwankung, Minimum und Maximum. Kann es einen Kreis nach rechts von einem nach links unterscheiden?
- Welche deiner Gesten würde mit „Kreis“ verwechselt?

## Zum Weitermachen

- Erfinde eine eigene Geste und füge sie als neue Klasse hinzu.
- Mach ein Passwort: Zwei Gesten hintereinander in der richtigen Reihenfolge öffnen mit dem Servo eine Tür.
