# micro:bit-Kit 2. Die Kiste, die merkt, wer sie anfasst

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-microbit/2-caja.md).

**Stufe:** Klasse 7-9 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor der Platine, Erschütterung und Licht (LDR) · **Ausgänge:** Ampel und Summer

Die Kiste unterscheidet, ob sie bewegt, angeklopft oder geöffnet wird, und löst nur im richtigen Fall Alarm aus. Baut auf Lernsituation 5 des Kits auf, *Sistema de alarma para una caja secreta*, die mit einem Magneten und einem Reed-Sensor warnt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Nimm eine undurchsichtige Kiste mit Deckel. Hinein kommen die Platine mit ihren Batterien, der Erschütterungssensor, auf den Boden geklebt, und der LDR mit Blick zum Deckel. Die Ampel schaut aus einem Loch heraus.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **In Ruhe** | Geschlossen und still. Ein Durchgang, während jemand in der Nähe geht oder sich auf den Tisch stützt |
| **Wird bewegt** | Geschlossen in der Hand: ohne Pause anheben, drehen und herumtragen |
| **Wird geklopft** | Geschlossen, sanft mit den Knöcheln klopfen, einmal oder öfter pro Sekunde |
| **Offen** | Deckel ab. Ein Durchgang mit viel Licht, einer mit wenig und einer mit hineingreifender Hand |

Nimm vom Leseprogramm aus auf, mit dem Kabel durch ein Loch: Bei geschlossener Kiste kommt man nicht an die Tasten.

## Programm

```javascript
let anzahl = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.InRuhe, function () {
    basic.showNumber(anzahl)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.WirdBewegt, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.WirdGeklopft, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Offen, function () {
    anzahl += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Überprüfung

Eine Person der Gruppe macht 12 Aktionen durcheinander, und die anderen sagen, ohne hinzusehen, anhand von Ampel und Piepen, was sie getan hat. Lass die Kiste danach zehn Minuten auf einem Tisch stehen, an dem gearbeitet wird: Wie viele Fehlalarme gibt es?

## Modell oder Regel?

Um zu wissen, ob sie offen ist, genügen ein Sensor und ein „falls ... dann“. Und um Klopfen von Bewegen zu unterscheiden? Seht euch beide Klassen im Diagramm an und versucht, die Regel zu schreiben.

## Zum Nachdenken

- Was passiert, wenn jemand sie im Dunkeln öffnet?
- Was ist bei dieser Kiste schlimmer, ein Fehlalarm oder ein Diebstahl ohne Warnung? Würdest du die Mindestsicherheit ändern?

## Zum Weitermachen

- Ergänze den Reed-Sensor mit dem Magneten am Deckel. Prüfe vorher im Diagramm, ob er sich ändert: In unseren Tests hat er nicht immer reagiert.
- Bewege mit dem Servo einen Riegel, wenn die Kiste „In Ruhe“ ist.
