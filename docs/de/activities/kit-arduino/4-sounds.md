# Arduino-Kit 4. Was klingt da?

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-arduino/4-que-suena.md).

**Stufe:** Klasse 9 bis Oberstufe · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 3 · **Sensoren:** Klang nach Tonhöhe

Ein Licht, das auf Klatschen an- und ausgeht und sich vom Lärm der Klasse nicht täuschen lässt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte) und [Klänge erkennen](../../arduino-kit.md#klänge-erkennen).

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Klatschen** | Durchgehend klatschen, mindestens einmal pro Sekunde. Ein Durchgang nah, einer aus zwei Metern und einer mit einer anderen Person |
| **Pfeife** | Ohne Unterbrechung blasen, mit kurzen Atempausen. Eine Flöte geht auch |
| **Stimme** | Normal sprechen. In jedem Durchgang eine andere Stimme |
| **Stille** | Ohne zu sprechen, mit dem Grundgeräusch des Raums |
| **Klassenlärm** | Stühle rücken, Rucksack öffnen, gehen und mehrere Personen, die weiter weg sprechen |

Wechselt euch beim Aufnehmen mit den anderen Gruppen ab: Das Mikrofon hört die ganze Klasse.

## Programm

```cpp
bool an = false;

void alEmpezar(int clase) {
  if (clase == CLASE_KLATSCHEN) an = !an;
  if (clase == CLASE_PFEIFE) an = false;
  led(an);
}

void enCadaMedida(int clase, int seguridad) {
}
```

Das Programm piept nicht: Das Mikrofon würde es hören.

## Überprüfung

1. Macht jedes Geräusch 20-mal, durcheinander, und notiert, was die Platine antwortet. Wartet dazwischen jeweils zwei Sekunden.
2. Lasst die Platine zehn Minuten laufen, während die Klasse arbeitet. Wie oft geht sie von selbst an?

## Modell oder Regel?

Ein gewöhnlicher Klatschschalter achtet nur darauf, ob es laut ist. Was tut er, wenn ein Buch herunterfällt? Seht im Diagramm nach, welche Bänder bei der Pfeife und bei der Stimme steigen.

## Zum Nachdenken

- Was antwortet die Platine, wenn jemand einen Stuhl rückt und du vorher ohne die Klasse „Klassenlärm“ neu trainiert hast?
- Die Platine speichert nicht, was gesagt wird. Wie würdest du das jemandem beweisen, der misstrauisch ist?

## Zum Weitermachen

- Erhöhe `SEGURIDAD` auf 80. Irrt sie sich seltener? Antwortet sie seltener?
- Ersetze die Stimme durch ein Instrument und prüfe, in welchem Band es klingt.
