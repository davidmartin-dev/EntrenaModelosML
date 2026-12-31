# Installazione classica (Apache + systemd)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../instalacion-clasica.md).

Per un server Debian o Ubuntu. Se ha già altri siti in Apache, un MySQL amministrato da altri o porte occupate, segui anche [Installare su un server già in uso](installation-existing-server.md). Prima di cominciare, guarda i [requisiti](installation.md#requisiti).

## Installare

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

Il programma di installazione chiede il necessario; ogni domanda ha un valore consigliato tra parentesi quadre. Per non rispondere a nulla:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Alla fine mostra l'indirizzo del sito e la password dell'amministratore (se l'ha generata). **Cambiala quando entri.**

Che cosa fa, passo per passo:

1. Controlla il sistema: distribuzione, Python 3.11 o più recente, memoria, disco, core e GPU NVIDIA.
2. Installa i pacchetti di sistema: Python, Apache, ffmpeg, MariaDB (se scegli MySQL e non c'è) e certbot (se scegli Let's Encrypt).
3. Crea l'utente di sistema `entrenamodelosml` e queste cartelle:
   - `/opt/entrenamodelosml`: il programma e il suo ambiente Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` e il certificato HTTPS.
   - `/var/lib/entrenamodelosml`: i dati (progetti, modelli, copie e registri).
4. Installa il programma nell'ambiente Python. Se chiedi le reti, installa anche TensorFlow per CPU, o per GPU se c'è.
5. Scrive `config.toml` con il **profilo di risorse** consigliato per il server. Per esempio, 16 GB e 4 core danno il profilo «medio»: 2 worker, 200 epoche al massimo e 500 MB per progetto.
6. Crea il database e l'amministratore, e scarica le reti preaddestrate (MobileNet e YAMNet).
7. Crea i servizi systemd e il sito di Apache con HTTPS. Apache serve il sito e passa `/api/` al server Python, su `127.0.0.1:8000` (o la prima porta libera). I siti di Apache già presenti non si toccano.

Opzioni (anche come variabili d'ambiente `EMML_*`):

| Opzione | Che cosa fa |
|---|---|
| `--si` | Non chiedere: usa ciò che è indicato e, se manca qualcosa, ciò che è consigliato |
| `--bd sqlite\|mysql` | Database. Per impostazione predefinita, MySQL se c'è già un server MySQL o MariaDB; altrimenti SQLite |
| `--dominio NOMBRE` | Nome con cui si entra dalla classe. Per impostazione predefinita, il nome del computer |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (predefinito) va bene per la rete della scuola: il browser chiede di accettarlo la prima volta. `letsencrypt` ha bisogno di un dominio pubblico e delle porte 80 e 443 aperte (con `--correo`) |
| `--certificado`, `--clave-certificado` | Usa un certificato già presente sul server (percorso completo dei due file) |
| `--puerto-web N` | Porta del sito. Per impostazione predefinita, 443 (80 senza HTTPS) |
| `--puerto-interno N` | Porta interna tra Apache e la piattaforma. Per impostazione predefinita, 8000 o la prima libera |
| `--redes si\|no` | Installa TensorFlow per le reti neurali. Consigliato con 8 GB di RAM o più |
| `--gpu auto\|si\|no` | Usa la GPU NVIDIA se c'è |
| `--admin USUARIO` | Primo amministratore. La password si prende da `EMML_CLAVE_ADMIN`; se non c'è, viene chiesta (o generata con `--si`) |
| `--sin-pesos` | Non scarica le reti preaddestrate (si scaricano la prima volta che si usano) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Dati di MySQL. Se il server è `localhost`, il programma di installazione crea il database e l'utente |
| `--mysql-existente` | Usa un database e un utente già creati, senza bisogno del root di MySQL |
| `--mysql-prefijo TEXTO` | Mette quel testo davanti al nome di ogni tabella, per condividere il database (per esempio, `ml_`) |

Il programma di installazione si può eseguire di nuovo: conserva `config.toml`, i dati e il database. Il suo registro resta in `/var/log/entrenamodelosml-instalacion.log`; può leggerlo solo root, perché può contenere la password generata.

**Certificato autofirmato:** vale per `NOMBRE`, `localhost` e gli IP del server, e dura 10 anni. Per non vedere l'avviso, installa `/etc/entrenamodelosml/tls/certificado.pem` come certificato attendibile sui computer della classe. Puoi anche mettere il certificato della scuola in quel percorso, con la sua chiave in `clave.pem`.

## Uso quotidiano

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # vedere gli addestramenti
sudo systemctl restart entrenamodelosml-trabajador     # dopo aver cambiato i worker nel pannello
```

## Backup

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # creare (con la piattaforma in funzione)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # creare e portarla su un disco
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Le copie si salvano in `/var/lib/entrenamodelosml/copias`. Contengono il database e tutti i file, e valgono per SQLite e MySQL.
- **Ripristinare cancella ciò che c'è ora:** chiede conferma, ferma i servizi e li riavvia.
- La copia giornaliera automatica si attiva nel pannello (Amministrazione → Copie).

## Aggiornare

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Se `git pull` risponde «You are not currently on a branch», il codice è su una versione precisa. Scegli quella nuova con la sua etichetta, per esempio `git fetch --tags && git checkout v2.1.2`, e poi esegui `actualizar.sh`.

Fa questo, in ordine:

1. una copia di sicurezza (`--sin-copia` per saltarla);
2. ferma i servizi e copia il nuovo programma;
3. aggiorna le dipendenze Python (mantiene TensorFlow se c'era) e lo schema del database;
4. riavvia.

Non tocca `config.toml`, i dati né il sito di Apache. Se qualcosa non va, riavvia i servizi.

## Disinstallare

```bash
sudo ./instalacion/desinstalar.sh             # toglie programma, servizi e sito; conserva dati e configurazione
sudo ./instalacion/desinstalar.sh --purgar    # inoltre CANCELLA dati, copie, configurazione, tabelle del database e utente
```

Senza `--purgar`, eseguire di nuovo `instalar.sh` recupera la piattaforma con tutti i suoi dati.

## Passare da SQLite a MySQL più avanti

In Amministrazione → Database si copia tutto su MySQL. Poi si mette in `config.toml` la riga mostrata dal pannello e si riavviano i servizi. Vedi [administracion.md](administration.md).

## Aprire la piattaforma fuori dalla scuola

Leggi prima [Aprire la piattaforma fuori dalla scuola](installation.md#aprire-la-piattaforma-fuori-dalla-scuola-nat-e-https). Poi, con il dominio pubblico che punta al router e le porte 80 e 443 inoltrate al server:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

Il programma di installazione chiede il certificato con certbot e lascia Apache con il reindirizzamento a HTTPS. Il certificato si rinnova da solo con il timer `certbot.timer`; puoi verificarlo con `sudo certbot renew --dry-run`.

Se la piattaforma era già installata con il certificato autofirmato, puoi eseguire di nuovo il programma di installazione con queste opzioni: conserva i dati e la configurazione.

### Permettere solo alcuni indirizzi IP

Se la piattaforma si usa solo dalla scuola, o dalla scuola e da qualche altro posto conosciuto, si può chiudere al resto di Internet. In `/etc/apache2/sites-available/entrenamodelosml.conf`, dentro il `<VirtualHost>` che ha `DocumentRoot`, aggiungi prima di `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Cambia gli indirizzi con la rete della scuola e con gli IP pubblici che vuoi lasciar entrare, e applica la modifica:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Da qualsiasi altro indirizzo, Apache risponde «Forbidden» (403). `actualizar.sh` non tocca questo file, ma `instalar.sh` lo riscrive: se lo esegui di nuovo, ripeti la modifica.

## Problemi frequenti

| Che cosa succede | Che cosa fare |
| --- | --- |
| Il browser non permette di usare la fotocamera né il microfono | Entra da `https://`, non da `http://`. Con il certificato autofirmato, accetta l'avviso la prima volta o installa `/etc/entrenamodelosml/tls/certificado.pem` come certificato attendibile sui computer |
| «La piattaforma non risponde ancora» alla fine dell'installazione | `sudo journalctl -u entrenamodelosml-web -n 50`. Se dice che la porta 8000 è occupata, la usa un altro programma: esegui di nuovo `instalar.sh` e ne sceglierà un'altra (vedi [porte occupate](installation-existing-server.md#caso-3-porte-occupate)) |
| Apache dà «503 Service Unavailable» | Il servizio web è fermo: `sudo systemctl restart entrenamodelosml-web` e guarda il suo registro |
| Un addestramento resta «in coda» | `sudo systemctl status entrenamodelosml-trabajador`. Il pannello di amministrazione (scheda *Server*) mostra se i worker danno segnali |
| Ho cambiato i worker nel pannello e non cambia nulla | `sudo systemctl restart entrenamodelosml-trabajador` |
| Errore 413 importando un .zip grande | Il limite di Apache è 1 GB (`LimitRequestBody` nel sito). La piattaforma applica inoltre la quota del progetto |
| pip fallisce con `CERTIFICATE_VERIFY_FAILED` | La rete della scuola ispeziona HTTPS. Copia il suo certificato in `/usr/local/share/ca-certificates/`, esegui `sudo update-ca-certificates` e ripeti con `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` non ottiene il certificato | Il dominio deve puntare all'IP pubblico della scuola e il router deve passare la porta 80 al server. Prova da fuori (per esempio, con i dati del telefono) che `http://ml.micentro.es` arrivi |
| Non c'è spazio su disco | I dati sono in `/var/lib/entrenamodelosml`. Controlla le copie vecchie (`copias/`) e la scadenza dei progetti nel pannello |
| Ho dimenticato la password dell'amministratore | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` crea un altro amministratore; con quello puoi cambiare la password del primo |

Registri:

- La piattaforma scrive nel diario di systemd (`journalctl -u entrenamodelosml-web` e `-u entrenamodelosml-trabajador`) e in `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. L'attività degli utenti va a parte, in `registros/auditoria-AAAA-MM.log` (vedi [Registro attività](administration.md#registro-attività)).
- L'installazione resta in `/var/log/entrenamodelosml-instalacion.log`.
- Apache scrive in `/var/log/apache2/entrenamodelosml-*.log`.
