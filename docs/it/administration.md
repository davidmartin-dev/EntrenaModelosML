# Pannello di amministrazione

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../administracion.md).

Lo vedono solo gli account con ruolo di amministratore, in *Amministrazione*. È diviso in schede. La direzione di ogni scuola ha una propria vista, *La mia scuola* (vedi più sotto). Tutte le schermate sono anche nella [guida visiva](visual-guide.md#5-amministrazione).

Tutte le tabelle si ordinano premendo il titolo di una colonna; premendolo di nuovo si inverte l'ordine. L'ordine, la ricerca e la pagina si ricordano fino alla chiusura della sessione.

## Account e progetti

Docenti, dirigenti e amministratori con le loro risorse (testi, immagini, audio, spazio), creazione di account, reimpostazione delle password, attivazione e disattivazione, e l'elenco di tutti i progetti. Con più di una scuola compaiono la colonna *Scuola* e, quando crei un account, il selettore della scuola. Il pulsante *Cambia il ruolo o la scuola* nomina dirigenti o sposta un account in un'altra scuola (solo se non ha gruppi).

![Account e progetti](../img/guia/it/92-admin-cuentas.webp)

## Scuole

Un'installazione può servire più scuole (ADR 0015). Ogni scuola ha i propri account, gruppi e progetti e non vede nulla delle altre. Dopo l'installazione c'è una sola scuola, il «Centro por defecto» (cambiale il nome), e tutto funziona come nella 1.0: finché c'è una sola scuola non compare nessun selettore.

![Scuole](../img/guia/it/93-admin-centros.webp)

- **Creare, rinominare, attivare o disattivare e cancellare** scuole. Disattivare una scuola impedisce l'accesso ai suoi docenti, alla sua direzione e ai suoi studenti, senza cancellare nulla. Si cancella solo una scuola vuota.
- **Quote** (icona del disco): spazio totale della scuola (0 = senza limite) e quota predefinita dei suoi progetti (vuota = quella del server). Quando lo spazio della scuola si riempie, i nuovi esempi vengono rifiutati con l'avviso «Lo spazio della scuola è pieno».
- **Gestisci** (icona dell'edificio) apre la vista della scuola, la stessa che vede la sua direzione.
- Nel **Pannello**, il selettore *Scuola* mostra tutta l'installazione o una scuola.

### Che cosa è di ogni scuola e che cosa di tutta l'installazione

| Di tutta l'installazione (amministrazione) | Di ogni scuola |
| --- | --- |
| Installare e togliere moduli ed esportatori, e le loro dipendenze | Abilitarli o disabilitarli nella scuola (direzione) |
| Worker, profilo di risorse, epoche massime | Quote della scuola (le fissa l'amministrazione) |
| Scadenza predefinita | Scadenza propria della scuola (direzione) |
| Copie giornaliere di tutto, ripristino, migrazione del database | Copie della scuola, da scaricare (direzione) |

## La mia scuola (direzione)

Gli account con ruolo *Dirigente* vedono *La mia scuola* nel menu, con cinque schede:

- **Account e progetti**: i docenti della scuola (creare, reimpostare la password, attivare e disattivare) e tutti i progetti della scuola. La direzione non nomina amministratori né altri dirigenti.
- **Moduli ed esportatori**: quelli che l'amministrazione ha abilitato sul server. Quelli disabilitati qui spariscono dal passo *Genera modello* o dal passo *Download* nei progetti della scuola. Ciò che l'amministrazione non ha abilitato non si può abilitare qui.
- **Scadenza e quote**: giorni propri per archiviare e cancellare i progetti non usati (altrimenti valgono quelli del server), con l'elenco dei progetti interessati; e lo spazio usato rispetto alla quota.
- **Copie della scuola**: una copia solo con account, gruppi, progetti, esempi e modelli della scuola. Si conservano le ultime 5. Si ripristina con lo stesso comando delle altre copie, in un'installazione vuota (per esempio, per portare la scuola su un proprio server); poi si crea un amministratore con `entrenamodelosml crear-admin`. Non contiene password di amministratori.
- **Registro attività**: l'attività della propria scuola, con gli stessi filtri dell'amministrazione (vedi [Registro attività](#registro-attività)).

Il **Pannello** della direzione riassume la sua scuola: account, gruppi, progetti, spazio usato e la coda di addestramenti dei suoi progetti. La direzione vede e gestisce anche i gruppi e i progetti di tutti i docenti della sua scuola.

![Moduli ed esportatori della scuola](../img/guia/it/82-centro-modulos.webp)

## Moduli

![Installare moduli ed elenco degli algoritmi](../img/guia/it/95-admin-modulos.webp)

- **Installa un modulo o un esportatore**: carica un .zip con la cartella del modulo (o i suoi file nella radice). Se contiene `modulo.py` è un algoritmo; se contiene `exportador.py`, un esportatore. Si controlla prima di copiarlo: nulla fuori dalla sua cartella, al massimo 50 MB e 2000 file, manifesto valido e `id` diverso da quelli integrati. Per sostituire una versione installata spunta *Sostituisci se già installato*.
- Un **algoritmo** resta disabilitato e si mette in coda la sua prova con dati sintetici di ogni tipo (addestra, predice e, se ha destinazioni, controlla il modello portabile). Se la supera, si abilita da solo (salvo `habilitar_al_instalar = false`); se fallisce, resta disabilitato con il motivo.
- Se gli mancano pacchetti Python, la riga offre di installarli con `pip` nell'ambiente del server (lo stesso dei worker) e poi lo prova. Si accettano solo nomi di pacchetto con versione (`scikit-learn>=1.3`); tra le opzioni di pip, solo l'indice di PyTorch senza CUDA (`pip_indice`) e `--ignore-requires-python` (`pip_ignorar_version_python`). Si può disattivare con `[modulos] instalar_dependencias = false`. Il manifesto può indicare `paquetes_pip` quando il nome per pip non coincide con quello di importazione (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Disabilita** un algoritmo lo toglie dall'elenco degli studenti. **Eliminare** (solo quelli installati) cancella la sua cartella; i modelli già addestrati si conservano, ma non si possono provare né scaricare finché non lo reinstalli.
- **Esportatori**: si possono disabilitare (la destinazione passa a un altro esportatore o sparisce da *Download*) ed eliminare quelli installati. Se a uno mancano pacchetti Python, le sue destinazioni non compaiono finché non li installi con il pulsante della sua riga (la finestra dice quanto disco occuperanno).
- **Moduli sperimentali** (2.0): «Capisce le frasi», «Rilevatore di suoni per schede», ESP-NN ed ESP-DL non sono inclusi nella piattaforma. Scarica il loro .zip dalle *releases* del repository (o crealo con `python modulos-experimentales/empaquetar.py`) e caricalo qui. Portano l'etichetta «Sperimentale» nel pannello, nella scelta dell'algoritmo e nei download. ESP-DL ha bisogno di PyTorch (versione senza CUDA, circa 1,2 GB); «Capisce le frasi» scarica il suo modello di frasi (433 MB) la prima volta che si usa. Vedi `modulos-experimentales/README.md`.
- Il modulo di esempio `ejemplos/modulos/texto_centroide` si impacchetta con `python ejemplos/modulos/empaquetar.py` e serve per provare tutto questo.

Un modulo è codice eseguito dal server: installa solo moduli di cui ti fidi.

## Server

![Stato del server e profilo delle risorse](../img/guia/it/97-admin-servidor.webp)

Processore, memoria, disco dei dati, coda e worker attivi (ogni worker dà un segnale ogni 10 s; se passa un minuto senza segnale non viene più contato). Si aggiorna ogni 5 secondi.

**Profilo delle risorse**: piccolo, medio o grande, con quello consigliato secondo core e memoria.

| Profilo | Epoche massime | Quota per progetto | Inserimenti per prova |
|---|---|---|---|
| Piccolo (meno di 8 GB o di 4 thread) | 100 | 200 MB | 10 |
| Medio | 200 | 500 MB | 20 |
| Grande (32 GB e 12 thread o più) | senza limite | 1000 MB | 30 |

I worker consigliati sono la metà dei thread, con 4 GB per worker e al massimo 8. Tutti i valori si possono cambiare a mano (profilo *Personalizzato*). Le epoche massime limitano il parametro delle epoche di ogni algoritmo (`coste.parametro_epocas` del manifesto). Il numero di worker si applica al riavvio del servizio; il resto, subito.

**Limiti per addestramento**: nella sezione `[cola]` di `config.toml`, `max_minutos` e `max_memoria_mb` mettono un tetto di tempo e di memoria a ogni addestramento (0, il valore iniziale, è senza limite). Quello che lo supera si ferma e risulta fallito, con il motivo in vista. Le pause non contano. Una rete ha bisogno di circa 1000 MB, quindi non mettere meno di 2000. Si applicano al riavvio del servizio dei worker.

Le impostazioni del pannello si salvano nel database (tabella `ajustes`) e **prevalgono su config.toml**. In config.toml restano i valori iniziali.

**Nuova versione:** una volta al giorno il server chiede a GitHub qual è l'ultima versione pubblicata. Se è successiva a quella installata, la pagina di accesso dei docenti lo dice, con un link per vedere le novità. Le versioni di prova non contano e non si invia nessun dato. Senza accesso a internet non c'è avviso. Per toglierlo, metti `avisar_versiones = false` in `[general]` di config.toml e riavvia il servizio.

## Scadenza

![Scadenza dei progetti](../img/guia/it/98-admin-caducidad.webp)

Per la protezione dei dati (GDPR): archiviare i progetti dopo N giorni senza accessi e cancellarli definitivamente dopo M giorni in archivio. 0 disattiva ogni passo; all'inizio è disattivata. *Vedi i progetti coinvolti* mostra l'elenco prima di salvare. Si controlla ogni ora mentre il server è in funzione; *Applica ora* lo fa subito. I progetti con un addestramento in corso o in coda non si toccano. Dalla console: `entrenamodelosml caducidad --revisar` e `entrenamodelosml caducidad`. I giorni di questa scheda sono quelli del server: le scuole che fissano i propri in *La mia scuola* usano i loro.

## Backup

![Backup](../img/guia/it/99-admin-copias.webp)

Una copia è un .zip in `<datos>/copias/` con il database (una copia logica, tabella per tabella, valida per SQLite e MySQL) e i file dei progetti e dei moduli ed esportatori installati. Non include cache, reti preaddestrate, registri (nemmeno quello delle attività) né file temporanei.

- Dal pannello: creare (con barra di avanzamento), scaricare e cancellare. Copia giornaliera facoltativa all'ora scelta, conservando le ultime N.
- Dalla console: `entrenamodelosml copia crear`, `copia listar`.
- **Ripristina** solo dalla console, con il servizio fermo: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Deve essere un'installazione vuota (o `--forzar`, che cancella ciò che c'è). Una copia di una versione precedente si ripristina in un'installazione nuova: lo schema si aggiorna prima di caricare le righe.

## Database

![Migrare a MySQL o MariaDB](../img/guia/it/100-admin-bd.webp)

Con SQLite, il pannello permette di migrare a MySQL o MariaDB:

1. Crea un database vuoto e un utente:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. In *Database*, scrivi i dati e premi *Prova la connessione* e poi *Migra*. Si crea lo schema, si copiano tutte le tabelle e si controlla che non manchi nessuna riga. SQLite non si tocca. Se il database è condiviso con altre applicazioni, scrivi un prefisso per le tabelle (per esempio, `ml_`): vedi [MySQL senza root](installation-existing-server.md#caso-4-mysql-senza-root-con-un-database-già-creato).
3. Metti le righe mostrate dal pannello in `[base_datos]` di config.toml e riavvia il servizio.

Fallo quando non c'è lezione: ciò che cambia durante la copia non passa a MySQL. Dalla console: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (con `--prefijo ml_` se serve).

## Registro attività

![Registro attività di tutta l'installazione](../img/guia/it/101-admin-auditoria.webp)

Che cosa ha fatto ogni utente, quando e da quale indirizzo IP. L'amministrazione vede tutta l'installazione; la direzione, in *La mia scuola → Registro attività*, solo la propria scuola.

### Cerca

Si mostrano le voci più recenti che rispettano **tutti** i filtri. Senza filtri, le ultime.

| Filtro | Che cosa cerca |
| --- | --- |
| Profilo | Amministrazione, direzione, docente, studenti, sistema (attività automatiche e console) o sconosciuto (qualcuno che non è riuscito a entrare) |
| Utente | Parte del nome utente, senza distinguere maiuscole né accenti. Gli studenti non hanno un account: il loro «utente» è il nome del progetto |
| Scuola | Una, o *Nessuna (tutto il server)* per ciò che non è di nessuna scuola. Solo nell'amministrazione |
| Gruppo | Parte del nome del gruppo |
| Modulo | Parte del nome o dell'`id` dell'algoritmo o esportatore |
| Attività | Un evento preciso (*Modello eliminato*) o un'intera categoria (*Addestramenti e modelli (tutto)*) |
| Dal giorno, al giorno | Entrambi i giorni inclusi, nell'ora del tuo computer |
| Massimo di voci | 10, 20, 50, 100, 200, 500 o 1000. Se ce ne sono di più, lo dice sopra la tabella |

I titoli delle colonne ordinano le voci mostrate. I filtri si ricordano fino alla chiusura della sessione. Ciò che si è tentato e non è riuscito compare in rosso come *Non eseguito*, con il motivo.

### Che cosa si registra

| Categoria | Eventi |
| --- | --- |
| Accessi | Entrate, entrate fallite, uscite, cambi di password e di profilo, accessi non permessi |
| Account, scuole e gruppi | Creare, modificare e cancellare |
| Progetti | Creare, aprire (docenti, direzione e amministrazione), modificare, archiviare, ripristinare, cancellare ed esportare |
| Classi ed esempi | Creare, modificare e cancellare classi; aggiungere, spostare, mettere nel cestino, ripristinare e cancellare esempi, con il numero di esempi |
| Addestramenti e modelli | Chiedere, mettere in pausa, riprendere, annullare e come finisce ogni addestramento; modificare, cancellare, provare e scaricare modelli |
| Moduli ed esportatori | Installare, eliminare, abilitare, disabilitare e controllare; installare i loro pacchetti |
| Server e copie | Impostazioni, scadenza, copie e migrazione del database |

- **Non si salvano** password, né il contenuto degli esempi, né ciò che si prova. Di una modifica si annota quale campo è cambiato, non il valore.
- Consultare elenchi e schede non si registra. Le prove consecutive dello stesso modello si raggruppano (una al minuto), e così anche le aperture di un progetto (una ogni 10 minuti).
- La direzione vede inoltre ciò che l'amministrazione fa nella sua scuola. Un'entrata fallita con un nome di progetto che esiste in più scuole non si può attribuire a nessuna: la vede solo l'amministrazione.
- Una voce conserva i nomi di quel momento, anche se l'account o il gruppo non esistono più.

### I file

I registri sono file di testo in `<datos>/registros/`, uno al mese: `auditoria-AAAA-MM.log`. Ogni riga è un evento in JSON, con l'ora in UTC, quindi si possono leggere con qualsiasi strumento:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Dal pannello non si possono modificare né cancellare. Si conservano 12 mesi completi oltre a quello attuale; si cambia in `config.toml` e si applica al riavvio:

```toml
[auditoria]
conservar_meses = 12   # 0 = sempre
```

Contengono nomi utente e indirizzi IP, che sono dati personali: non conservarli più del necessario e spiegalo nella pagina *Termini e privacy* (include già una sezione; se cambi la durata, cambiala anche lì). Le copie di sicurezza non li includono: per conservarli a parte, copia i file. Il registro inizia con l'installazione della 2.0 (la 2.0.0rc3, se hai usato le versioni di prova); non ci sono voci precedenti.
