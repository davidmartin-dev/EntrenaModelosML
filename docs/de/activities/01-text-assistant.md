# Aktivität 1. Ein Assistent, der versteht

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../actividades/01-asistente-texto.md).

**Stufe:** Klasse 7 und 8 · **Dauer:** 2 Stunden zu je 50 Minuten · **Sozialform:** Partnerarbeit · **Projekttyp:** Texte

Die Schülerinnen und Schüler trainieren ein Modell, das die Absicht eines Satzes erkennt (grüßen, verabschieden, um Hilfe bitten oder danken). Danach programmieren sie in TurboWarp eine Figur, die passend zum geschriebenen Text antwortet.

## Ziele

- Verstehen, dass ein Modell aus Beispielen lernt und sich bei Ungesehenem irrt.
- Trainieren, Testen und Benutzen eines Modells unterscheiden.
- Die Konfidenz eines Modells für Entscheidungen in einem Programm nutzen.

## Vorbereitung

- Ein Textprojekt pro Paar. Lege sie selbst an oder gib den Gruppencode weiter.
- Computer mit Browser und Zugang zu [TurboWarp](https://turbowarp.org) (die Desktop-Version ohne Internet geht auch).
- Optional: der Datensatz `ejemplos/texto_asistente` (30 spanische Sätze pro Klasse), um am Ende mit einem „fremden“ Datensatz zu vergleichen.

Anleitung für das Projekt (zum Kopieren und Einfügen):

```markdown
## Aufgabe: ein Assistent, der versteht

Lege vier Klassen an: **begruessen**, **verabschieden**, **um_hilfe_bitten** und **danken**.

1. Schreibe in jede Klasse mindestens **15 verschiedene Sätze**. Erfinde förmliche, lockere, kurze, lange, welche mit Tippfehlern …
2. Trainiere mit *Wörter zählen* und teste mit neuen Sätzen unter **3. Testen**.
3. Notiere drei Sätze, bei denen es sich irrt.
4. Lade es für **TurboWarp** herunter und lass deine Figur antworten.
```

## Stunde 1: Daten, Training und Tests

1. **(10 min) Einstieg.** Frag die Klasse, woher ein Computer wissen soll, dass „Hey, was geht!“ ein Gruß ist. Sammle Ideen: eine Wortliste? Und wenn ich „Moin“ schreibe? Stelle die Idee vor, aus Beispielen zu lernen.
2. **(20 min) Daten.** Jedes Paar öffnet sein Projekt, legt die vier Klassen an und schreibt seine Sätze. Betone die Vielfalt.
3. **(10 min) Trainieren.** Unter **2. Modell erzeugen** mit *Wörter zählen (Naive Bayes)*. Das dauert ein paar Sekunden. Öffnet den Steckbrief: Wie hoch ist die Trefferquote? Welche Klassen werden verwechselt?
4. **(10 min) Testen.** Unter **3. Testen** mit eingeschaltetem „beim Schreiben testen“. Jedes Paar sucht Sätze, die das Modell täuschen, und notiert sie.

## Stunde 2: verbessern und benutzen

1. **(10 min) Verbessern.** Fügt ähnliche Beispiele wie die falsch erkannten Sätze hinzu und trainiert neu. Vergleicht das neue Modell mit dem alten unter **Testen** (*Mit einem anderen Modell vergleichen*).
2. **(25 min) TurboWarp.** Ladet unter **4. Downloads → TurboWarp** die .zip-Datei herunter und folgt der **Anleitung**: das Beispielprojekt öffnen (`Datei → Hochladen von deinem Computer`, dabei die Erweiterung **ohne Sandbox** zulassen) oder die Erweiterung in ein eigenes Projekt laden (Schaltfläche für Erweiterungen → **Eigene Erweiterung** → Reiter **Datei**). Aufgaben:
   - Die Figur fragt mit „frage und warte“, erkennt die `Antwort` mit `erkenne den Text [Antwort]` und sagt je nach `erkannte Klasse` etwas anderes.
   - Ist die `Konfidenz von [erkannte Klasse]` kleiner als 60, sagt sie „Das habe ich nicht verstanden“.
3. **(15 min) Besprechung.** Fragen:
   - Welche Sätze haben das Modell getäuscht? Warum hat es sich wohl geirrt?
   - Wenn alle Sätze von „begrüßen“ von derselben Person stammen, versteht es dann auch andere?
   - Worin unterscheidet sich dieser Assistent von einem, der nur nach dem Wort „hallo“ sucht?

## Zum Weitermachen

- Eine Klasse **etwas_anderes** mit Sätzen hinzufügen, die zu keiner der vier gehören, damit der Assistent sagen kann, dass er nicht verstanden hat.
- *Wichtige Wörter (logistische Regression)* ausprobieren und mit dem Wörterzählen vergleichen.
- Modelle zwischen Paaren tauschen: Funktioniert das Modell eines anderen Paars mit euren Sätzen genauso gut?

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 4 Klassen mit 15 oder mehr abwechslungsreichen Sätzen | Wenige oder sehr ähnliche Sätze |
| Testen | Findet und erklärt Fehler des Modells | Testet nur Sätze, die schon da waren |
| Verbesserung | Fügt gezielt Beispiele hinzu und vergleicht Modelle | Trainiert neu, ohne etwas zu ändern |
| Programm | Die Figur antwortet und nutzt die Konfidenz | Die Figur antwortet immer dasselbe |
| Reflexion | Verknüpft die Fehler mit den Beispielen | Erklärt die Fehler nicht |
