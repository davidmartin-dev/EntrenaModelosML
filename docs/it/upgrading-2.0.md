# Aggiornare alla 2.0 e alla 2.1

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../actualizar-2.0.md).

Se hai già la 2.1.1, vai direttamente a [Dalla 2.1.1 alla 2.1.2](#dalla-211-alla-212). Se hai la 2.1.0, a [Dalla 2.1.0 alla 2.1.2](#dalla-210-alla-212). Se hai la 2.0, a [Dalla 2.0 alla 2.1](#dalla-20-alla-21). Il resto della guida è per chi viene dalla 1.0, che può passare alla 2.1 in una volta sola.

La 2.0 si installa sopra la 1.0 senza perdere nulla: account, password, gruppi, progetti, esempi, modelli e download restano uguali. Il database si aggiorna da solo. Questa guida dice che cosa cambia, come aggiornare e come tornare indietro se servisse.

## Che cosa porta la 2.0

- **Progetti di numeri** (sensori), con quattro nuovi algoritmi: albero di decisione, foresta casuale, vicini più prossimi e rete neurale piccola. Sono già abilitati.
- **Nuovi download:** MicroPython (ESP32 e Raspberry Pi Pico) e codice C su misura per le schede, più piccolo e veloce.
- **Più scuole** sullo stesso server, con il ruolo **dirigente**. Con una sola scuola tutto resta come nella 1.0 (vedi [multicentro.md](multi-school.md)).
- **Nove lingue** nell'interfaccia e nei download: arrivano il tedesco, il francese, l'italiano e il portoghese. I manuali, in spagnolo e in inglese.
- **Registro attività:** un registro di ciò che fanno gli utenti, con filtri, per l'amministrazione e la direzione (vedi [administracion.md](administration.md#registro-attività)).
- **Server già in uso:** il programma di installazione rispetta gli altri siti di Apache e accetta un prefisso nelle tabelle (vedi [instalacion-servidor-existente.md](installation-existing-server.md)).
- **Moduli sperimentali** facoltativi («Capisce le frasi», «Rilevatore di suoni per schede», ESP-NN ed ESP-DL). Non si installano da soli: vedi [administracion.md](administration.md#moduli).

L'elenco completo è nel [CHANGELOG](../../CHANGELOG.md).

I requisiti non cambiano: lo stesso sistema, la stessa memoria e le stesse dipendenze Python.

## Prima di aggiornare

1. Avvisa i docenti: la piattaforma si ferma uno o due minuti. Meglio fuori dall'orario di lezione e senza addestramenti in corso (*Pannello → Coda*).
2. Fai una copia di sicurezza e conservala fuori dal server. `actualizar.sh` ne fa un'altra per conto suo, ma conviene averne una a portata di mano:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # installazione classica
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Aggiornare

**Installazione classica** (dalla cartella in cui hai scaricato il codice):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

All'avvio, il database passa per due migrazioni:

- la 0007 aggiunge le colonne dei progetti di numeri;
- la 0008 crea la tabella delle scuole e porta tutti gli account, i gruppi e i progetti in una scuola chiamata **«Centro por defecto»**.

Entra come amministratore e controlla la versione in *Amministrazione → Server* (2.1.2).

## Dalla 2.1.1 alla 2.1.2

Dalla cartella del codice:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installazione classica
docker compose up -d --build              # Docker, dalla cartella docker/
```

Non ci sono migrazioni del database, `config.toml` è ancora valido e i modelli già addestrati anche. Poi:

1. Ricarica la pagina in ogni browser con Ctrl + F5. Altrimenti possono mancare le icone o vedersi qualche testo come «recursos.numeros_n» finché il browser non rinnova i file.
2. **Solo se usi ESP-DL**, carica `espdl-0.2.1.zip` in *Amministrazione → Moduli* con *Sostituisci se già installato* spuntato, e premi il pulsante per installare i suoi pacchetti se con la 0.2.0 non ci sei riuscito. Gli altri moduli non cambiano.

Per tornare alla 2.1.1: `git checkout v2.1.1` e lo stesso comando di aggiornamento. Il database è lo stesso.

## Dalla 2.1.0 alla 2.1.2

**Prima, controlla la scadenza di ogni scuola** in *La mia scuola → Scadenza e quote* (la vede la direzione). Fino alla 2.1.0 non si applicava se quella dell'installazione era disattivata, com'è all'inizio. Dalla 2.1.1 sì, e nel primo minuto dopo l'aggiornamento si archiviano i progetti non usati e **si cancellano del tutto quelli archiviati da più giorni di quelli fissati**. Per vedere prima l'elenco, senza cambiare nulla:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # installazione classica
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, dalla cartella docker/
```

Se non vuoi che si cancelli nulla, metti 0 nei giorni di cancellazione della scuola.

Poi, dalla cartella del codice:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installazione classica
docker compose up -d --build              # Docker, dalla cartella docker/
```

Non ci sono migrazioni del database, `config.toml` è ancora valido e bisogna reinstallare solo un modulo, ESP-DL, se lo usi (vedi la sezione precedente). `actualizar.sh` può installare una versione più recente di FastAPI, quindi il server ha bisogno di internet. Ricarica la pagina in ogni browser con Ctrl + F5.

Per tornare alla 2.1.0: `git checkout v2.1.0` e lo stesso comando di aggiornamento. Il database è lo stesso, ma i progetti cancellati dalla scadenza tornano solo con la copia precedente.

## Dalla 2.0 alla 2.1

Controlla prima la scadenza delle scuole, come spiegato nella sezione precedente.

Il comando è lo stesso, dalla cartella del codice:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installazione classica
docker compose up -d --build              # Docker, dalla cartella docker/
```

Non ci sono migrazioni del database né modifiche in `config.toml`, e i modelli già addestrati sono ancora validi. Poi:

1. Ricarica la pagina in ogni browser con Ctrl + F5 se non vedi i nuovi pulsanti.
2. Per portare i modelli sulle schede, installa in *Amministrazione → Moduli* i .zip della versione, senza decomprimerli (vedi [i moduli sperimentali](../../modulos-experimentales/README.md)). Per registrare dati con le schede non ne serve nessuno. Installa solo quelli che userai:

| Scheda | Moduli |
| --- | --- |
| micro:bit V2, senza kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, parole vostre | `audio_palabras` (ha bisogno di TensorFlow) e `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Se ne hai provato qualcuno prima della versione finale, installa sopra il .zip della 2.1.2.

Per tornare alla 2.0: `git checkout v2.0.1` e `sudo ./instalacion/actualizar.sh`. Il database è lo stesso. Cancella prima i moduli della tabella che hai installato, perché richiedono la 2.1.

## Da una versione di prova

Per passare dalla 2.0.0rc1, dalla rc2 o dalla rc3 alla 2.1.2, dalla cartella del codice:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installazione classica
docker compose up -d --build              # Docker, dalla cartella docker/
```

`git pull` non serve se il codice è su un'etichetta («You are not currently on a branch»). I dati e `config.toml` si conservano. Non ci sono nuove migrazioni.

`actualizar.sh` non tocca Apache. Se con l'installazione della rc1 un altro sito del server non si vede più, segui la tabella dei problemi di [instalacion-servidor-existente.md](installation-existing-server.md#problemi-frequenti).

## Dopo l'aggiornamento

1. **Dai un nome alla scuola:** *Amministrazione → Scuole*, matita su «Centro por defecto». Il nome lo vedono solo l'amministrazione e la direzione.
2. Se il server servirà **altre scuole**, creale e dai loro un account di direzione (vedi [multicentro.md](multi-school.md)). Altrimenti non c'è altro da fare: una sola scuola funziona come nella 1.0.
3. Controlla in *Amministrazione → Moduli* che gli algoritmi di numeri siano abilitati (lo sono già) e, se vuoi, installa moduli sperimentali.
4. La 2.0 **registra l'attività degli utenti** con il loro indirizzo IP (vedi [Registro attività](administration.md#registro-attività)). Si conserva per un anno; per un'altra durata, aggiungi a `config.toml` `[auditoria]` e `conservar_meses`. Se avevi modificato la pagina *Termini e privacy* (`locales/paginas/terminos.*.md`), aggiungi la sezione «Registro de actividad».
5. Facoltativo: in *Il mio profilo*, ogni docente può scegliere una delle nuove lingue.

I modelli addestrati con la 1.0 si possono ancora provare e scaricare, anche nelle nuove lingue. Non serve addestrarli di nuovo.

## Copie della 1.0

Una copia fatta con la 1.0 si può ripristinare in una 2.0 vuota (`copia.sh restaurar`, o `entrenamodelosml copia restaurar` in Docker). Tutto il contenuto passa al «Centro por defecto». Il contrario no: una copia della 2.0 non si ripristina nella 1.0.

## Tornare alla 1.0

Se qualcosa andasse male, si torna alla 1.0 con la copia di prima dell'aggiornamento. `actualizar.sh` la salva in `/var/lib/entrenamodelosml/copias` con la data e l'ora dell'aggiornamento. Il database della 2.0 non va bene per la 1.0, quindi bisogna ripartire con un database vuoto:

1. Torna al codice della 1.0: `git checkout v1.0.0`.
2. Metti da parte il database della 2.0:
   - SQLite: ferma i servizi e rinomina `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (e i file `-wal` e `-shm`, se ci sono);
   - MySQL o MariaDB: crea un nuovo database vuoto e cambialo in `config.toml`.
3. Installa la 1.0 sopra (`sudo ./instalacion/actualizar.sh --sin-copia`) e ripristina la copia precedente: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Ciò che si è fatto con la 2.0 dopo l'aggiornamento (progetti di numeri, altre scuole) si perde tornando indietro.

## Come è stato provato

Con un'installazione della 1.0.0 con dati (amministrazione, una docente, un gruppo, un progetto di testi con un modello addestrato), aggiornata alla 2.0 con SQLite:

- l'amministrazione, la docente e gli studenti entrano con le loro password della 1.0;
- tutto resta nel «Centro por defecto» e i nuovi algoritmi compaiono abilitati;
- il modello della 1.0 si prova e si scarica per TurboWarp, HTML, Python e MicroPython (in tedesco);
- si creano progetti di numeri e si addestra di nuovo;
- una copia della 1.0 si ripristina in una 2.0 vuota, e il ritorno alla 1.0 con la copia precedente funziona.

Con MySQL 8.0 e MariaDB 10.11 è stato provato il passaggio del database dalla 1.0.0 alla 2.0.0 con gli stessi dati: password, «Centro por defecto», il modello della 1.0, addestramenti e progetti di numeri.

Dalla 2.0.1 alla 2.1.0, con SQLite e gli stessi passi di `actualizar.sh`: i modelli di testi e di numeri della 2.0 danno le stesse risposte e si scaricano allo stesso modo, i .zip dei moduli si installano e, tornando alla 2.0.1, tutto continua a funzionare.

Dalla 2.1.0 alla 2.1.1 e ritorno, con `actualizar.sh` e MariaDB su Ubuntu 26.04 e con Docker e SQLite, in entrambi i casi senza TensorFlow: un modello di testi dà le stesse risposte, si addestra di nuovo in ogni versione e la scadenza di una scuola archivia e cancella proprio ciò che diceva `caducidad --revisar`.

Dalla 2.1.1 alla 2.1.2 e ritorno, con MariaDB: con `actualizar.sh` su Ubuntu 26.04 e con le immagini Docker, in entrambi i casi senza TensorFlow. Il modello di testi dà le stesse risposte e si addestra di nuovo in ogni versione.

Da provare: l'aggiornamento con GPU, e con Docker e MySQL.
