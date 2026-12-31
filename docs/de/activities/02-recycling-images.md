# Aktivität 2. In welche Tonne kommt das?

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../actividades/02-reciclaje-imagenes.md).

**Stufe:** Klasse 8 bis 10 · **Dauer:** 3 Stunden zu je 50 Minuten · **Sozialform:** Teams zu 3 oder 4 · **Projekttyp:** Bilder

Jedes Team trainiert ein Modell, das mit der Kamera erkennt, in welche Tonne ein Abfall kommt. Danach nutzt es das Modell auf einer Webseite oder in einer Handy-App. Die Aktivität bietet Anlass, über die Vielfalt der Daten, die Klasse „nichts“ und die Konfusionsmatrix zu sprechen.

## Ziele

- Einen vielfältigen und ausgewogenen Bilddatensatz sammeln.
- Die Treffer pro Klasse und die Konfusionsmatrix deuten.
- Verzerrungen in einem Datensatz erkennen (Hintergrund, Licht, immer gleiche Gegenstände).

## Vorbereitung

- Ein Bildprojekt pro Team.
- Computer mit Webcam (oder Laptops). Die Adresse der Plattform muss mit `https://` beginnen, damit die Kamera funktioniert.
- Saubere Abfälle jeder Art: Dosen, Getränkekartons, Plastikflaschen, Papier und Pappe, Obstschalen aus Plastik oder gezeichnet … Etwa 5 oder 6 verschiedene Gegenstände pro Klasse.
- Optional für Stunde 3: Android-Handys mit [MIT App Inventor](https://ai2.appinventor.mit.edu) und der App MIT AI2 Companion.

Anleitung für das Projekt (zum Kopieren und Einfügen):

```markdown
## Aufgabe: In welche Tonne kommt das?

Klassen: **gelb** (Verpackungen), **blau** (Papier und Pappe), **braun** (Bioabfall) und **nichts** (der leere Tisch).

1. Mach **30 Fotos** von jeder Klasse mit der **Kamera** (nutze die Serie und bewege den Gegenstand).
2. Nimm **verschiedene Gegenstände** und ändere ab und zu Hintergrund und Licht.
3. Trainiere mit *Bilderkenner (MobileNet)*.
4. Sieh dir den **Steckbrief** an: Welche Klassen verwechselt es?
```

## Stunde 1: Bilder sammeln

1. **(10 min) Einstieg.** Zeig eine Dose und frage: Woher weiß ein Mensch, dass sie in die gelbe Tonne kommt? An der Farbe, der Form, dem Material? Was müsste ein Computer sehen?
2. **(30 min) Fotos.** Jedes Team legt die Klassen an und fotografiert mit der Kamera. Verteile Rollen: wer hält, wer auslöst und wer kontrolliert. Betone die Klasse **nichts**: Ohne sie nennt das Modell immer eine Tonne, auch wenn nichts davor steht.
3. **(10 min) Kontrolle.** Löscht verwackelte Fotos und solche, auf denen man den Gegenstand nicht sieht (Auswahl und **Papierkorb**).

## Stunde 2: trainieren, messen und verbessern

1. **(10 min) Trainieren** mit MobileNet. Sieh dir währenddessen die Warteschlange in deiner **Übersicht** an: Mehrere Teams sind gleichzeitig dran.
2. **(15 min) Den Steckbrief lesen.**
   - Welche Trefferquote hat das Modell, und mit wie vielen Fotos wurde sie gemessen?
   - In der **Konfusionsmatrix** ist jede Zeile die echte Klasse und jede Spalte die Antwort des Modells. Welche Klassen werden verwechselt? Ist das nachvollziehbar (Getränkekarton und Pappschachtel sehen ähnlich aus)?
3. **(15 min) Mit Ungesehenem testen.** Nehmt unter **3. Testen** mit der Live-Kamera Gegenstände, die nicht auf den Fotos waren, und notiert, was passiert. Tauscht danach den Tisch mit einem anderen Team: anderer Hintergrund, anderes Licht.
4. **(10 min) Verbessern.** Fügt Fotos der falschen Fälle hinzu, trainiert neu und vergleicht beide Modelle.

## Stunde 3: außerhalb benutzen

Wähle eine der beiden Möglichkeiten:

- **Webseite (einfacher):** Ladet unter **4. Downloads → Webseite (HTML)** die Seite herunter und öffnet sie per Doppelklick. Sie funktioniert ohne Internet mit der Kamera des Computers. Aufgabe: Druckt Schilder für die Tonnen und prüft, ob die Seite bei Abfällen von zu Hause richtig liegt.
- **App Inventor (umfangreicher):** Importiert unter **4. Downloads → App Inventor** die Beispiel-App `.aia`, testet sie mit dem Companion und ändert sie so, dass sie je nach Klasse die Bildschirmfarbe wechselt und die Tonne laut nennt (`TextToSpeech`).

**(15 min) Besprechung:**

- Welches Team hat das Modell, das mit neuen Gegenständen am besten klappt? Was hat es anders gemacht?
- Wenn alle Fotos von „gelb“ rote Dosen zeigen, was hat das Modell dann wirklich gelernt?
- Würdet ihr dieses Modell in einer echten Sortieranlage einsetzen? Was würde fehlen?

## Zum Weitermachen

- Mit *MobileNet 96 px* trainieren und das Modell auf eine ESP32-S3-Platine mit Kamera bringen (zum Beispiel die XIAO ESP32S3 Sense). Die Anleitung unter **Downloads** erklärt, wie man es am Computer kompiliert.
- *Ähnlichkeit mit den Beispielen (k Nachbarn)* ausprobieren, das nach einem Training mit MobileNet fast sofort fertig ist, und besprechen, warum.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Datensatz | Ausgewogene Klassen, verschiedene Gegenstände und Hintergründe, Klasse „nichts“ | Wenige Fotos, nur ein Gegenstand pro Klasse oder ohne „nichts“ |
| Deutung | Erklärt die Konfusionsmatrix mit Beispielen | Schaut nur auf den Gesamtprozentwert |
| Verbesserung | Findet eine Verzerrung und behebt sie mit neuen Daten | Wiederholt das Training ohne Änderungen |
| Nutzung | Seite oder App funktionieren mit neuen Abfällen | Funktioniert nur mit den Gegenständen auf den Fotos |
| Teamarbeit | Rollen verteilt und gewechselt | Eine Person macht alles |
