# CyberPi 4. Befehle mit einem farbigen Gegenstand

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/cyberpi/4-ordenes-color.md).

**Stufe:** Klasse 9 bis Oberstufe · **Dauer:** 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Smart Camera

Die Kamera verfolgt einen kräftig farbigen Gegenstand, und die Platine versteht, wo du ihn hinhältst: links, rechts oder nah. So gibt man Befehle, ohne etwas zu berühren.

> **Nicht mit einer echten Kamera getestet.** Probiere es aus, bevor du es im Unterricht einsetzt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Die Kamera sendet kein Bild. Sie sagt nur, ob sie die Farbe sieht (`cam_visto`), wo (`cam_x`, `cam_y`) und wie groß (`cam_ancho`, `cam_alto`). Das genügt für diese Aktivität, und es wird von niemandem ein Foto gespeichert.

Halte vor dem Aufnehmen auf dem Sensorbildschirm den Gegenstand vor die Kamera und drücke **B**, damit sie die Farbe lernt. Nimm immer denselben Gegenstand und lass die Kamera fest stehen.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Links** | Der Gegenstand links im Bild, in verschiedenen Höhen und Abständen |
| **Rechts** | Dasselbe, rechts |
| **Nah** | Der Gegenstand in der Mitte und sehr nah an der Kamera |
| **Nichts** | Ohne Gegenstand, und der Gegenstand in der Mitte, aber weit weg |

## Programm in Python

Nimm bei diesem Arbeitsblatt Python: Auf dem Sensorbildschirm lässt sich die Farbe neu lernen. Halte **A** gedrückt, bis er erscheint, drücke **B** mit dem Gegenstand davor und verlasse ihn mit **A**.

```python
def al_empezar(clase):
    if clase == "Links":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Rechts":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Nah":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Überprüfung

Gib jeden Befehl 5-mal, durcheinander. Wiederhole es bei anderem Licht und vor anderem Hintergrund. Was versagt zuerst, das Modell oder die Kamera? Sieh dazu auf dem Sensorbildschirm auf `cam_visto`.

## Zum Nachdenken

- Könntest du die Regeln mit `cam_x` von Hand schreiben? Was gewinnt man mit einem trainierten Modell?
- Was passiert, wenn jemand ein T-Shirt in derselben Farbe trägt?
- Diese Kamera unterscheidet keinen Hund von einer Katze. Welche Daten bräuchte man dafür?

## Zum Weitermachen

- Lass bei einem mBot2 jeden Befehl die Räder bewegen. Stell den Roboter beim ersten Mal auf eine Kiste, damit er nicht herunterfällt.
- Ergänze „Oben“ und „Unten“.
