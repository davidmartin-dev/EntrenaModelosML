# micro:bit-Kit 3. Besser einparken

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-microbit/3-aparcar.md).

**Stufe:** Klasse 8-10 · **Dauer:** 2 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Ultraschall · **Ausgänge:** Ampel und Summer

Der Assistent achtet nicht nur darauf, wie weit das Auto weg ist, sondern auch, wie es sich bewegt. Baut auf Lernsituation 9 des Kits auf, *Aparcar con el oído*, die umso schneller piept, je näher es kommt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Klebe den Sensor an die „Wand“, auf die Höhe eines Schuhkartons, der das Auto spielt. Markiere am Boden 20, 100 und 200 cm.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Ruhig** | Das Auto steht. Ein Durchgang bei 20 cm, einer bei 100 und einer bei 200 |
| **Kommt langsam** | Von 200 auf 50 cm in 10 Sekunden |
| **Kommt schnell** | Von 200 auf 20 cm in 3 Sekunden. Halte die Aufnahme beim Ankommen an und wiederhole es 10-mal |
| **Entfernt sich** | Von 20 auf 200 cm, mal langsam, mal schnell |

- Setze das Auto in Bewegung, bevor du **A** drückst. Drücke beim Ankommen noch einmal **A**, um anzuhalten: Eine Zeile mit stehendem Auto wäre in der falschen Klasse.
- Steht das Auto, sind fast alle Zeilen gleich. Verschiebe es zwischen den Durchgängen um ein paar Zentimeter.
- Halte den Karton gerade: Steht er schräg, geht das Echo verloren, und der Sensor zeigt 400.

## Programm

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Ruhig, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.KommtLangsam, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.KommtSchnell, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.EntferntSich, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Verbinde beide Ideen: Das Modell sagt, wie es sich bewegt, und eine Regel prüft, ob es nah ist.

## Überprüfung

Macht jede Bewegung 5-mal, durcheinander, und notiert die Antwort. Die Meldung braucht ein bis zwei Sekunden. Wie weit fährt das Auto in dieser Zeit?

## Modell oder Regel?

Hier ist die Regel eine starke Gegnerin. Probiere es mit `eco_cambio`: Ist der Wert stark negativ, kommt es schnell. Schreibt die Grenzen von Hand und vergleicht die Treffer mit derselben Test-CSV. Lohnt sich das Modell?

## Zum Nachdenken

- Was passiert, wenn eine Person dazwischengeht? Und bei einem mit Stoff bedeckten Auto?
- Würdest du ein echtes Auto mit diesem Modell allein bremsen lassen? Was würdest du noch verlangen?

## Zum Weitermachen

- Senke mit dem Servo eine Schranke, wenn das Auto „Kommt schnell“ meldet.
- Nimm auch eine gehende Person auf und füge dafür eine Klasse hinzu.
