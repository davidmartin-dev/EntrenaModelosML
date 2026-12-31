# Installazione di EntrenaModelosML

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../instalacion.md).

Ci sono due modi di installare la piattaforma sul server della scuola. Entrambi lasciano in funzione le stesse cose: il sito con HTTPS, i worker che addestrano i modelli e le copie di sicurezza.

- **[Installazione classica](installation-classic.md)**: Apache e systemd su Debian o Ubuntu.
- **[Installazione con Docker](installation-docker.md)**: container con Caddy.

Se il server ha già Apache con altri siti, MySQL senza accesso a root o porte occupate, leggi anche **[Installare su un server già in uso](installation-existing-server.md)**.

Per conoscere la piattaforma su un PC con Windows, senza server, c'è la [prova rapida su Windows](windows-trial.md). È solo per provare: non va bene per la classe.

| | Pacchetto classico | Pacchetto Docker |
|---|---|---|
| Per chi | Un server Debian/Ubuntu, dedicato o con altri siti | Un server che usa già Docker, o per provare |
| Server web | Apache con HTTPS | Caddy con HTTPS |
| Database | SQLite o MySQL/MariaDB locale o esterno | SQLite o MariaDB in container (o MySQL esterno) |
| Servizi | systemd: `entrenamodelosml-web` e `entrenamodelosml-trabajador` | container `api`, `trabajadores`, `caddy` e `mysql` |
| Tempo (provato) | 2 min (SQLite, senza reti) · 4 min (MySQL, con reti) | 4,5 min l'immagine + meno di 1 min l'avvio |

I tempi sono stati misurati su Ubuntu 26.04 appena installato, con 4 core e una buona connessione. Con una connessione lenta conta soprattutto il download di TensorFlow (circa 600 MB).

## Requisiti

- Ubuntu 24.04 o più recente, o Debian 12 o più recente. È stato provato su Ubuntu 26.04 (Python 3.14).
- Almeno 4 GB di RAM; si consigliano 8 GB per le reti neurali e 16 GB per 30 progetti in coda.
- Almeno 2 core (4 o più consigliati) e 10 GB liberi su disco, più i dati.
- Connessione a internet durante l'installazione. Poi la piattaforma funziona senza internet.
- Facoltativo: una GPU NVIDIA con il suo driver (`nvidia-smi` deve funzionare).

**Perché serve HTTPS:** il browser permette di usare fotocamera e microfono solo in pagine HTTPS (o in `localhost`). Senza HTTPS gli studenti non possono registrare audio né scattare foto dal browser.

## Aprire la piattaforma fuori dalla scuola (NAT e HTTPS)

Di norma la piattaforma si usa solo dentro la rete della scuola, ed è così che viene installata. Se gli studenti devono entrare da casa, il server deve essere raggiungibile da internet. Quasi sempre è dietro il router della scuola (NAT), quindi servono tre cose.

### 1. Un nome pubblico

Il server ha bisogno di un dominio che punti all'IP pubblico della scuola, per esempio `ml.micentro.es`.

- Se la scuola ha un dominio proprio, chiedi al responsabile di creare un record `A` con l'IP pubblico.
- Se l'IP pubblico cambia, usa un servizio di DNS dinamico che il router sappia aggiornare.
- Puoi vedere l'IP pubblico aprendo dal server una qualsiasi pagina «qual è il mio IP».

### 2. Inoltrare le porte sul router

Sul router (o sul firewall della scuola), inoltra le porte **TCP 80 e 443** dell'IP pubblico all'IP locale del server, per esempio `192.168.1.50`. La 80 serve per ottenere e rinnovare il certificato di Let's Encrypt, e per portare su HTTPS chi entra da `http://`.

- Dai al server un IP locale fisso (o una prenotazione nel DHCP), così l'inoltro non si interrompe.
- **CGNAT:** se il fornitore condivide l'IP pubblico tra più clienti, non si possono aprire porte. Bisogna chiedergli un IP pubblico o usare un tunnel (per esempio, Cloudflare Tunnel o Tailscale Funnel), che pubblica il server senza aprire porte.
- **Dentro la scuola:** alcuni router non permettono di entrare nel proprio IP pubblico dall'interno (*NAT loopback* o *hairpin*). Se `https://ml.micentro.es` funziona da casa ma non dalla classe, crea nel DNS della scuola una voce che porti quel nome all'IP locale del server. Per provare, va bene anche una riga in `/etc/hosts` di un computer.

### 3. Un vero certificato

Con il nome e le porte pronti, chiedi un certificato a Let's Encrypt. È gratuito e si rinnova da solo:

- Pacchetto classico: `--https letsencrypt` (vedi [instalacion-clasica.md](installation-classic.md#aprire-la-piattaforma-fuori-dalla-scuola)).
- Docker: `EMML_TLS=la-tua-email` (vedi [instalacion-docker.md](installation-docker.md#aprire-la-piattaforma-fuori-dalla-scuola)).

Con un certificato autofirmato, ogni browser esterno dovrebbe accettare un avviso, e alcuni telefoni non permettono di usare la fotocamera.

### Prima di aprirla: sicurezza

- Usa password lunghe per gli account dei docenti e dell'amministrazione. Il limite di tentativi (`[seguridad]` in `config.toml`) frena chi prova password.
- Se non vi serve, disattiva la creazione di progetti da parte degli studenti con il codice del gruppo: `alta_alumnado = false` in `[general]`.
- Apri solo le porte 80 e 443. Nell'installazione classica, con `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Non aprire mai la 8000, né la 3306 di MySQL.
- Tieni aggiornati il sistema e la piattaforma (`sudo apt upgrade` e `actualizar.sh`, o `docker compose up -d --build`).
- Attiva la copia giornaliera nel pannello e conserva copie fuori dal server (`copia.sh exportar`).
- Controlla ogni tanto gli accessi falliti mostrati nel pannello dell'amministratore.
- Ricorda il GDPR: le foto e le voci degli studenti sono dati personali. Configura la scadenza dei progetti nel pannello.

## Problemi frequenti

Ogni manuale ha la sua tabella dei problemi: [classica](installation-classic.md#problemi-frequenti) e [Docker](installation-docker.md#problemi-frequenti). I più comuni in entrambe:

- **Il browser non permette di usare la fotocamera o il microfono:** entra da `https://`, non da `http://`.
- **«La piattaforma non risponde ancora»:** guarda `journalctl -u entrenamodelosml-web` (classica) o `docker compose logs api` (Docker).
- **Un addestramento resta «in coda»:** controlla che il servizio dei worker sia in funzione.
- **Errore 413 importando un .zip grande:** il limite di Apache e di Caddy è 1 GB; la piattaforma applica inoltre la quota del progetto.
- **pip fallisce con `CERTIFICATE_VERIFY_FAILED`:** la rete ispeziona HTTPS. Installa il certificato della scuola nel sistema (`/usr/local/share/ca-certificates/` e `update-ca-certificates`) ed esporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` prima di installare.

## Prove della fase 8

Tutte le prove sono state fatte su Ubuntu 26.04 appena installato, in container. Nel pacchetto classico si è usato un sostituto di `systemctl`, perché il computer di prova non può avviare systemd dentro un container.

| Prova | Risultato |
|---|---|
| Classico, SQLite, senza reti, 16 GB | Installato in 2 min. Provati `copia.sh` (creare, elencare, esportare e ripristinare), `actualizar.sh`, `desinstalar.sh`, reinstallazione con i dati e `--purgar` |
| Classico, MySQL (MariaDB 11.8 installata dallo script), con reti, 16 GB | Installato in 4 min. Percorso completo nel browser |
| Docker, SQLite, limite di 8 GB | Immagine in 4,5 min e avvio in 13 s. Il profilo rileva 8 GB. Percorso completo, copia e persistenza dopo `down`/`up` |
| Docker, MariaDB, 16 GB | Avvio in 21 s. Percorso completo e copia |

Il percorso completo è `tests/e2e/recorrido_fase8.mjs` e va sempre su HTTPS:

1. Entra l'amministratore creato dal programma di installazione.
2. Crea un progetto di immagini e importa 180 foto di fiori.
3. Gli studenti entrano nel progetto.
4. Si addestra un modello con MobileNet, in 35-45 s.
5. Si prova con la foto di un girasole: esce «girasol 100 %».

La console del browser non mostra errori.

La variante GPU non è stata provata: il computer di prova non ha una GPU.
