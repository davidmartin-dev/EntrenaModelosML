# Mehrere Schulen auf einem Server

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../multicentro.md).

Anleitung für die Verwaltung, die **mehrere Schulen** mit einer einzigen Installation bedienen will (zum Beispiel ein gemeinsamer Server der Schulen eines Bezirks), und für die Leitung jeder Schule. Die Einzelheiten zu jedem Bildschirm stehen in der [Verwaltungsoberfläche](administration.md#schulen).

Mit einer einzigen Schule braucht man nichts davon: Die Plattform läuft wie in 1.0, und es erscheint keine Schulauswahl.

## So funktioniert es

- Jede Schule hat ihre **Konten, Gruppen und Projekte**. Niemand aus einer Schule sieht etwas von einer anderen: weder in der Übersicht noch in den Listen noch in der API.
- Die **Schülerinnen und Schüler** melden sich wie immer mit dem Namen des Projekts und seinem Passwort an. Zwei Schulen können ein gleichnamiges Projekt haben; man kommt in das mit diesem Passwort.
- Die **Verwaltung** betreut die ganze Installation: die Schulen, ihre Kontingente, die installierten Module und Exporter, den Server und die vollständigen Sicherungen.
- Die **Leitung** (Rolle *Schulleitung*) betreut ihre Schule: ihre Lehrkräfte, ihre Gruppen und Projekte, welche Algorithmen und Downloads dort benutzt werden, ihren Ablauf und ihre Sicherungen. Sie installiert nichts und ändert keine Kontingente.

| Wer | Was man sieht und tut |
| --- | --- |
| Verwaltung | Alles: Schulen, Kontingente, Module und Exporter, Server, vollständige Sicherungen, Umzug der Datenbank, Protokoll aller Schulen |
| Schulleitung | Die eigene Schule: Lehrkräfte, Gruppen und Projekte, Module und Exporter der Schule, Ablauf, Sicherungen der Schule, Protokoll der Schule |
| Lehrkraft | Die eigenen Gruppen und Projekte |
| Schüler/innen | Das eigene Projekt |

![Schulen](../img/guia/de/93-admin-centros.webp)

## Bevor es losgeht

- **Eine verantwortliche Person für den Server.** Die Verwaltung hat Zugriff auf die Daten aller Schulen. Haltet schriftlich fest, wer das ist, welche Daten gespeichert werden und wie lange, und prüft die Seite *Nutzungsbedingungen und Datenschutz* (in `locales/paginas/terminos.es.md`), damit dort steht, wer für die Verarbeitung verantwortlich ist.
- **Ressourcen.** Es gibt **eine einzige Trainingswarteschlange für alle Schulen**, nach Eingang geordnet. Ein Server mit 16 GB ohne GPU reicht für eine oder zwei Gruppen, die gleichzeitig trainieren. Nutzen ihn mehrere Schulen zur gleichen Zeit, erhöhe Trainingsprozesse und Speicher (*Verwaltung → Server*, Ressourcenprofil) und lege Kontingente fest.
- **Speicherplatz.** Berechne den Platz jeder Schule: Bilder und Klänge brauchen viel mehr als Texte oder Zahlen. Kontingente pro Schule verhindern, dass eine die Festplatte aller füllt.

## Schritt für Schritt (Verwaltung)

1. **Benenne die vorhandene Schule um.** *Verwaltung → Schulen*: Das „Centro por defecto“ ist deine (oder die erste, die die Plattform genutzt hat).
2. **Lege die übrigen Schulen an**, im selben Reiter.
3. **Lege die Kontingente** jeder Schule fest (Festplattensymbol): gesamter Speicherplatz und Standardkontingent ihrer Projekte.
4. **Lege pro Schule ein Leitungskonto an.** *Verwaltung → Konten und Projekte*, mit der Rolle *Schulleitung* und ihrer Schule. Schicke jeder Leitung Benutzernamen und vorläufiges Passwort auf sicherem Weg und bitte sie, es bei der ersten Anmeldung zu ändern.
5. **Aktiviere die Module und Exporter**, die alle benutzen werden (*Verwaltung → Module*). Jede Leitung kann in ihrer Schule die unerwünschten deaktivieren.
6. **Schalte die tägliche Gesamtsicherung ein** (*Verwaltung → Sicherungen*). Die Sicherungen der Leitung umfassen nur ihre Schule und ersetzen diese nicht.

## Schritt für Schritt (Leitung)

![Konten und Projekte der Schule](../img/guia/de/81-centro-cuentas.webp)

1. Melde dich mit deinem Konto an und ändere das Passwort (*Mein Profil*).
2. **Lege Konten für deine Lehrkräfte an** unter *Meine Schule → Konten und Projekte*.
3. **Wähle die Algorithmen und Downloads** der Schule unter *Meine Schule → Module und Exporter*. Deaktiviere zum Beispiel die Downloads für Platinen, wenn die Schule keine hat.
4. **Entscheide über den Ablauf** unter *Meine Schule → Ablauf und Speicher*: wie viele Tage ohne Nutzung vergehen, bis Projekte archiviert und gelöscht werden. Legst du nichts fest, gelten die Tage des Servers.
5. **Lade eine Sicherung der Schule herunter**, jeweils am Ende des Halbjahres (*Meine Schule → Sicherungen der Schule*), und bewahre sie außerhalb des Servers auf.
6. **Sieh nach, wer was getan hat**, unter *Meine Schule → Protokoll*: Anmeldungen, Änderungen, Trainings und Downloads deiner Schule, mit Filtern nach Person, Gruppe, Aktivität und Datum (siehe [Protokoll](administration.md#protokoll)).

## Häufige Fälle

| Fall | Was tun |
| --- | --- |
| Eine Lehrkraft wechselt die Schule | Die Verwaltung verschiebt sie mit *Rolle oder Schule ändern*. Das geht nur ohne Gruppen: Vorher muss eine andere Lehrkraft der Schule sie übernehmen, oder sie werden archiviert |
| Eine Schule nutzt die Plattform eine Zeit lang nicht | Die Schule *deaktivieren*: Niemand von dort kommt hinein, und nichts wird gelöscht. Wer es mit seinem Passwort versucht, liest, dass die Schule deaktiviert ist |
| Eine Schule zieht auf ihren eigenen Server um | Die Leitung lädt eine Sicherung der Schule herunter; auf dem neuen, leeren Server wird sie mit `entrenamodelosml copia restaurar` wiederhergestellt, und mit `entrenamodelosml crear-admin` legt man einen Administrator an. Danach löscht die Verwaltung die Schule vom gemeinsamen Server |
| Einer Schule geht der Platz aus | Neue Beispiele werden mit dem Hinweis „Der Speicherplatz der Schule ist voll“ abgelehnt. Die Verwaltung erhöht das Kontingent, oder die Leitung löscht alte Projekte |
| Die Leitung wechselt | Die Verwaltung gibt einem anderen Konto die Rolle *Schulleitung* und deaktiviert das alte |
| Ein Kind kommt mit einem Projektnamen nicht hinein, den es in einer anderen Schule gibt | Das ist normal, wenn das Passwort nicht passt: Jede Schule hat ihre Projekte. Prüfe Namen und Passwort mit der Lehrkraft |
