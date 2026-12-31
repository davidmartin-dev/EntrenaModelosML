# Arduino-Kit 1. Der Würfel, der sich selbst erkennt

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-arduino/1-cubo.md).

**Stufe:** Klasse 7-9 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Beschleunigungssensor

Ein Würfel, der erkennt, welche Seite oben liegt, und so oft piept, wie seine Zahl angibt. Er merkt auch, wenn man ihn schüttelt. Baut auf Lernsituation 6 des Kits auf, *El cubo inteligente*: Man kann denselben gedruckten Würfel nehmen oder eine Pappschachtel.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Nummeriere die Seiten von 1 bis 6 und klebe den Beschleunigungssensor innen fest. Die Platine kann mit dem langen Kabel außen bleiben.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Seite 1** | 1 liegt oben. Ein Durchgang auf dem Tisch, einer in der Hand und einer leicht gekippt |
| **Seite 2** | Genauso, 2 liegt oben |
| **Seite 3** | Genauso, 3 liegt oben |
| **Seite 4** | Genauso, 4 liegt oben |
| **Seite 5** | Genauso, 5 liegt oben |
| **Seite 6** | Genauso, 6 liegt oben |
| **Schütteln** | 10 Sekunden lang ohne Pause in alle Richtungen schütteln |

Liegt der Würfel ruhig auf dem Tisch, sind viele Zeilen gleich und werden verworfen. Darum braucht es die Durchgänge in der Hand. In den Speicher der Platine passen 272 Zeilen.

Lege die Klassen in dieser Reihenfolge an: So ist die Zahl auf der Matrix die der Seite.

## Programm

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_SCHUTTELN);
  if (clase >= CLASE_SEITE_1 && clase <= CLASE_SEITE_6) pitar(clase - CLASE_SEITE_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Überprüfung

Schreib eine ungeordnete Liste, in der jede Seite 3-mal und „schütteln“ 3-mal vorkommt. Eine Person liest vor, eine andere legt den Würfel hin, und eine dritte notiert die Antwort. Wiederhole es mit jemandem, der nicht aufgenommen hat.

## Modell oder Regel?

Eine Seite erkennt man mit einer Regel: Die Achse, die nach oben zeigt, misst etwa 9,8 m/s². Schreibt die sechs Regeln auf Papier und vergleicht sie mit den Fragen des Baums. Welche sind kürzer? Versucht es jetzt mit „Schütteln“.

## Zum Nachdenken

- Was antwortet der Würfel, wenn er auf einer Ecke steht? Hattet ihr das aufgenommen?
- Funktioniert es noch, wenn du den Beschleunigungssensor im Würfel drehst? Warum?

## Zum Weitermachen

- Ergänze die Klasse „Klopfen“ und sieh nach, womit sie verwechselt wird.
- Mach einen Spielwürfel daraus: Er soll nur piepen, wenn er von „Schütteln“ zu einer Seite wechselt.
