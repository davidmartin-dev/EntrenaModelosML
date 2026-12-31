# micro:bit-Kit 1. Der Blumentopf, der Bescheid sagt

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-microbit/1-maceta.md).

**Stufe:** Klasse 7-9 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Bodenfeuchte und Licht (LDR) · **Ausgang:** Ampel

Der Blumentopf achtet zugleich auf Erde und Licht und meldet sich mit der Ampel. Baut auf Lernsituation 6 des Kits auf, *La maceta inteligente*, die mit einem Schwellenwert über das Wässern entscheidet.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Bereite drei Becher mit Erde vor: trocken, feucht und sehr nass. So muss man nicht tagelang warten. Als Sonne dient eine Taschenlampe oder das Fenster.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Gut** | Feuchte oder sehr nasse Erde bei Raumlicht. Ein Durchgang im Schatten |
| **Braucht Wasser** | Trockene Erde. Ein Durchgang bei Raumlicht, einer im Schatten und einer mit der Taschenlampe |
| **Zu viel Sonne** | Feuchte Erde und Taschenlampe oder Sonne auf dem LDR, mal näher, mal weiter weg |

- Zieh den Sensor zwischen den Durchgängen heraus und stecke ihn wieder hinein, ohne dass die Kabel nass werden. Bewegt sich nichts, sind die Zeilen gleich und werden verworfen.
- Sieh im Diagramm nach, ob die Zahl steigt oder fällt, wenn die Erde nass wird. Das hängt vom Modul ab.
- Reinige und trockne den Sensor am Ende: Er geht kaputt, wenn er in nasser Erde bleibt.

## Programm

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Gut, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.BrauchtWasser, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.ZuVielSonne, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Mit **Klasse nach 3 gleichen Messungen wechseln** ändert ein vorbeiziehender Schatten die Meldung nicht.

## Überprüfung

Bereite 12 Situationen durcheinander vor: 4 von jeder Klasse, mit anderer Erde oder einer anderen Pflanze. Notiere, was du erwartet hast und was die Ampel sagt.

## Modell oder Regel?

Schreibt die Regeln mit zwei Schwellenwerten: einem für die Erde und einem für das Licht. Vergleicht sie mit den Fragen des Baums. Was soll der Blumentopf bei trockener Erde und viel Sonne sagen? Im Arbeitsblatt haben wir das entschieden. Wo steht es im Modell?

## Zum Nachdenken

- Taugt dasselbe Modell für einen Kaktus?
- Wer hat entschieden, was „zu viel“ Sonne ist, das Modell oder die Person, die die Zeilen aufgenommen hat?

## Zum Weitermachen

- Drehe bei „Zu viel Sonne“ mit dem Servo einen Sonnenschirm aus Pappe.
- Sieh im Steckbrief nach, welcher Sensor mehr zählt, und lass probeweise den anderen weg.
