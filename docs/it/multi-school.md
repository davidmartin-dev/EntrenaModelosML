# Più scuole su un server

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../multicentro.md).

Guida per l'amministrazione che vuole servire **più scuole** con una sola installazione (per esempio, un server condiviso dalle scuole di una zona) e per la direzione di ogni scuola. Il dettaglio di ogni schermata è nel [pannello di amministrazione](administration.md#scuole).

Con una sola scuola non serve nulla di tutto questo: la piattaforma funziona come nella 1.0 e non compare nessun selettore della scuola.

## Come funziona

- Ogni scuola ha i propri **account, gruppi e progetti**. Nessuno di una scuola vede qualcosa di un'altra: né nel pannello, né negli elenchi, né nell'API.
- Gli **studenti** entrano come sempre, con il nome del progetto e la sua password. Due scuole possono avere un progetto con lo stesso nome; si entra in quello che ha quella password.
- L'**amministrazione** gestisce tutta l'installazione: le scuole, le loro quote, i moduli e gli esportatori installati, il server e le copie complete.
- La **direzione** (ruolo *Dirigente*) gestisce la sua scuola: i suoi docenti, i suoi gruppi e progetti, quali algoritmi e download vi si usano, la sua scadenza e le sue copie. Non installa nulla e non cambia le quote.

| Chi | Che cosa vede e che cosa fa |
| --- | --- |
| Amministrazione | Tutto: scuole, quote, moduli ed esportatori, server, copie complete, migrazione del database, registro attività di tutte le scuole |
| Dirigenza | La sua scuola: docenti, gruppi e progetti, moduli ed esportatori della scuola, scadenza, copie della scuola, registro attività della scuola |
| Docente | I suoi gruppi e progetti |
| Studenti | Il suo progetto |

![Scuole](../img/guia/it/93-admin-centros.webp)

## Prima di cominciare

- **Un responsabile del server.** L'amministrazione ha accesso ai dati di tutte le scuole. Concordate per iscritto chi è, quali dati si salvano e per quanto tempo, e rivedete la pagina *Termini e privacy* (in `locales/paginas/terminos.es.md`) perché dica chi è il titolare del trattamento.
- **Risorse.** La coda di addestramenti è **una sola per tutte le scuole**, in ordine di arrivo. Un server da 16 GB senza GPU serve bene uno o due gruppi che addestrano insieme. Se più scuole lo useranno nella stessa fascia oraria, aumenta i worker e la memoria (*Amministrazione → Server*, profilo delle risorse) e fissa le quote.
- **Spazio su disco.** Calcola lo spazio di ogni scuola: le immagini e i suoni occupano molto più dei testi o dei numeri. Le quote per scuola evitano che una riempia il disco di tutte.

## Passo per passo (amministrazione)

1. **Rinomina la scuola che esiste già.** *Amministrazione → Scuole*: il «Centro por defecto» è la tua (o la prima che ha usato la piattaforma).
2. **Crea le altre scuole** nella stessa scheda.
3. **Fissa le quote** di ogni scuola (icona del disco): spazio totale e quota predefinita dei suoi progetti.
4. **Crea un account di direzione per scuola.** *Amministrazione → Account e progetti*, con ruolo *Dirigente* e la sua scuola. Invia a ogni dirigente il suo nome utente e una password provvisoria con un canale sicuro, e chiedi di cambiarla al primo accesso.
5. **Abilita i moduli e gli esportatori** che useranno tutti (*Amministrazione → Moduli*). Ogni direzione potrà disabilitare nella sua scuola quelli che non vuole.
6. **Attiva la copia giornaliera completa** (*Amministrazione → Copie*). Le copie della direzione riguardano solo la sua scuola e non sostituiscono questa.

## Passo per passo (direzione)

![Account e progetti della scuola](../img/guia/it/81-centro-cuentas.webp)

1. Entra con il tuo account e cambia la password (*Il mio profilo*).
2. **Crea gli account dei tuoi docenti** in *La mia scuola → Account e progetti*.
3. **Scegli gli algoritmi e i download** della scuola in *La mia scuola → Moduli ed esportatori*. Per esempio, disabilita i download per schede se la scuola non ne ha.
4. **Decidi la scadenza** in *La mia scuola → Scadenza e quote*: quanti giorni senza uso passano prima di archiviare e di cancellare i progetti. Se non fissi nulla, valgono i giorni del server.
5. **Scarica una copia della scuola** alla fine di ogni trimestre (*La mia scuola → Copie della scuola*) e conservala fuori dal server.
6. **Consulta chi ha fatto che cosa** in *La mia scuola → Registro attività*: entrate, modifiche, addestramenti e download della tua scuola, con filtri per persona, gruppo, attività e date (vedi [Registro attività](administration.md#registro-attività)).

## Situazioni frequenti

| Situazione | Che cosa fare |
| --- | --- |
| Un docente cambia scuola | L'amministrazione lo sposta con *Cambia il ruolo o la scuola*. Si può solo se non ha gruppi: prima, li prenda un altro docente della scuola o si archivino |
| Una scuola smette per un periodo di usare la piattaforma | *Disattiva* la scuola: nessuno di quella scuola può entrare e non si cancella nulla. Chi ci prova con la sua password legge che la scuola è disabilitata |
| Una scuola passa a un proprio server | La direzione scarica una copia della scuola; sul nuovo server, vuoto, si ripristina con `entrenamodelosml copia restaurar` e si crea un amministratore con `entrenamodelosml crear-admin`. Poi l'amministrazione cancella la scuola dal server condiviso |
| Una scuola resta senza spazio | I nuovi esempi vengono rifiutati con l'avviso «Lo spazio della scuola è pieno». L'amministrazione aumenta la quota, o la direzione cancella progetti vecchi |
| Va via la persona della direzione | L'amministrazione nomina un altro account *Dirigente* e disattiva il precedente |
| Uno studente non riesce a entrare con un nome di progetto che esiste in un'altra scuola | È normale se la password non coincide: ogni scuola ha i suoi progetti. Controlla il nome e la password con il suo docente |
