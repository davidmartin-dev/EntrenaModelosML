# Installare su un server già in uso

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../instalacion-servidor-existente.md).

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Questa guida è per un computer che ha già altri servizi: un sito in Apache, un MySQL amministrato da altri, Icecast sulla porta 8000... Completa l'[installazione classica](installation-classic.md). Il programma di installazione non cambia i siti di Apache esistenti, né altri database, né i programmi che occupano porte.

| Il tuo caso | Vai a |
|---|---|
| Apache serve già un sito, **senza HTTPS** | [Caso 1](#caso-1-apache-esiste-già-senza-https) |
| Apache serve già un sito, **con HTTPS** | [Caso 2](#caso-2-apache-esiste-già-con-https) |
| Un altro programma usa la porta 8000 (Icecast...), la 80 o la 443 | [Caso 3](#caso-3-porte-occupate) |
| MySQL senza accesso a root, solo con un database già creato | [Caso 4](#caso-4-mysql-senza-root-con-un-database-già-creato) |

I casi si possono combinare: le opzioni si sommano nello stesso comando. C'è un [esempio con tutto](#esempio-tutto-insieme).

## Prima di cominciare: guarda che cosa c'è

```bash
sudo ss -ltnp                 # porte aperte e quale programma usa ciascuna
sudo apache2ctl -S            # siti di Apache, con nome, porta e file
sudo apache2ctl configtest    # deve dire «Syntax OK»
```

Nell'output di `ss`, guarda le porte `:80`, `:443`, `:8000` e `:3306` (MySQL).

Salva una copia della configurazione di Apache prima di toccare qualcosa:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Caso 1: Apache esiste già, senza HTTPS

Il sito già presente resta su `http://` e la piattaforma si aggiunge su `https://`, sulla porta 443, che è libera. Serve HTTPS perché senza il browser non permette di usare la fotocamera né il microfono.

1. Controlla che nessuno usi la 443. Questo comando non deve mostrare righe, a parte l'intestazione:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Scegli il nome con cui si entrerà. Può essere quello del server stesso (`aula.centro.lan`) o uno nuovo (`ml.centro.lan`). Un nome nuovo deve essere nel DNS della scuola o nel file `hosts` di ogni computer.

3. Installa:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Vedrai «Apache ya sirve otros sitios, que no se tocan», con l'elenco.

4. Controlla i due siti: `http://aula.centro.lan/` è quello di sempre e `https://aula.centro.lan/` è la piattaforma.

Che cosa cambia in Apache:

- Si aggiunge `sites-available/entrenamodelosml.conf` e si attiva.
- Si attivano i moduli `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` e `ssl`. Se l'altro sito ha file `.htaccess` con regole di `rewrite` che prima non facevano nulla, ora verranno applicate.
- Apache si ricarica senza interrompere le connessioni. Se non accetta la nuova configurazione, il programma di installazione la toglie e si ferma.

Con un nome nuovo, `http://ml.centro.lan/` porta da solo a `https://`. Con il nome già usato dall'altro sito non c'è reindirizzamento, perché `http://` resta suo: distribuisci l'indirizzo completo, con `https://`.

Se il server ha un dominio pubblico e vuoi un certificato di Let's Encrypt, usa un nome che non abbia un altro sito: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Caso 2: Apache esiste già, con HTTPS

La porta 443 è già di Apache, e Apache può servirci più siti se ognuno ha il suo nome. Ci sono due opzioni.

### Opzione A: un nome proprio (consigliata)

1. Crea nel DNS un nome per la piattaforma, per esempio `ml.micentro.es`, che punti allo stesso server.
2. Scegli il certificato:

   - **Quello che hai già**, se vale anche per quel nome (per esempio, se è per `*.micentro.es`). Per vedere i suoi file e i suoi nomi:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Uno nuovo di Let's Encrypt**, se il server si vede da internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autofirmato**, per la rete della scuola: `--https autofirmado`. Il browser avviserà la prima volta.

3. Entra in `https://ml.micentro.es/` e controlla che il sito di sempre sia ancora al suo indirizzo.

### Opzione B: lo stesso nome, su un'altra porta

Se non puoi creare nomi nel DNS, la piattaforma può stare sullo stesso nome con un'altra porta, e con lo stesso certificato:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

Si entra in `https://www.micentro.es:8443/`. La fotocamera e il microfono funzionano come sulla 443.

- Se c'è un firewall, apri la porta: `sudo ufw allow 8443/tcp`. Se si entra da fuori, inoltrala anche sul router.
- Il certificato si usa dal suo posto, senza copiarlo. Quando si rinnova, Apache deve ricaricarsi; certbot lo fa già se è stato usato con Apache.

Se non indichi `--puerto-web` e il nome è già usato da un altro sito, il programma di installazione propone la prima porta libera a partire dalla 8443.

La piattaforma non si può installare in una sottocartella (`https://www.micentro.es/ml/`): ha bisogno di un nome o di una porta propri.

## Caso 3: porte occupate

### La 8000, sul server

Non devi fare nulla. La 8000 è la porta interna tra Apache e la piattaforma, e da fuori non si vede. Se è occupata, il programma di installazione cerca la prima libera e lo dice:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Per sceglierla tu, aggiungi `--puerto-interno 8010`.

Se l'altro programma è arrivato dopo e la piattaforma non parte più («El puerto 8000 ya lo usa otro programa» in `sudo journalctl -u entrenamodelosml-web -n 20`), esegui di nuovo `instalar.sh` con le stesse opzioni. Cambia la porta nel servizio e in Apache, e conserva i dati e la configurazione.

### La 8000, su un computer di prova o di sviluppo

Quando la avvii a mano, la piattaforma dice quale porta puoi usare:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # e apri http://localhost:8001
```

Per sapere chi la usa: `sudo ss -ltnp 'sport = :8000'`.

### La 80 o la 443, con un altro server web

Se le usa un programma che non è Apache (nginx, Caddy, un container), il programma di installazione si ferma prima di cambiare qualcosa e dice qual è. Puoi:

- fermare quel programma, se non serve più: `sudo systemctl disable --now nginx`;
- usare il [pacchetto Docker](installation-docker.md) con altre porte: `EMML_PUERTO_HTTP=8080` e `EMML_PUERTO_HTTPS=8443` in `.env`.

## Caso 4: MySQL senza root, con un database già creato

1. Chiedi a chi amministra MySQL questi dati: server (e porta, se non è la 3306), nome del database, utente e password. L'utente ha bisogno di questi permessi **su quel database**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Scegli un **prefisso** se il database è condiviso con altre applicazioni. Va davanti al nome di tutte le tabelle: con `ml_`, la tabella `usuarios` si chiama `ml_usuarios`. Valgono da 1 a 20 lettere minuscole, numeri o `_`, iniziando con una lettera. La piattaforma non crea viste, quindi bastano le tabelle.

3. Installa. Con la password in una variabile non resta nell'elenco dei processi:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # scrivi la password e premi Invio
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Con un altro server o un'altra porta: `--mysql-servidor bd.centro.lan:3307`. Se esegui `sudo ./instalacion/instalar.sh` senza opzioni, il programma di installazione chiede anche questi dati.

4. Prima di salvare la configurazione, il programma di installazione controlla la connessione e i permessi con due tabelle di prova, che poi cancella. Se qualcosa non va, dice che cos'è e puoi ripetere il comando.

In `/etc/entrenamodelosml/config.toml` resta così:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Se modifichi la `url` a mano, i segni speciali della password vanno codificati: `@` è `%40`, `/` è `%2F`, `:` è `%3A`, `#` è `%23` e `%` è `%25`.

### Controllare il database

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Messaggio | Che cosa fare |
|---|---|
| `Access denied for user` | L'utente, la password o il computer da cui ci si collega non sono quelli di MySQL |
| `... command denied to user` | Manca un permesso dell'elenco qui sopra |
| `Can't connect to MySQL server` | Il server o la porta non sono quelli, MySQL è fermo o non accetta connessioni di rete |
| `ya hay tablas de otra aplicación con los mismos nombres` | Metti un prefisso, o uno diverso. Nessuna tabella è stata toccata |

### Con Docker

In `docker/.env`, senza `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dentro un container, `localhost` è il container stesso: scrivi il nome o l'IP del server MySQL.

### Se la piattaforma funziona già con SQLite

In Amministrazione → Database, scrivi i dati e il prefisso, prova la connessione e migra. Poi metti in `config.toml` le righe mostrate dal pannello e riavvia i servizi.

### Cambiare il prefisso più avanti

Se cambi solo `prefijo` in `config.toml`, la piattaforma parte con tabelle nuove e vuote. Le copie di sicurezza non salvano il prefisso, quindi servono per trasferire i dati:

1. Crea una copia: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Cambia `prefijo` in `config.toml`.
3. Ripristinala: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Le tabelle con il prefisso precedente restano nel database. Cancellale quando hai verificato che tutto funziona.

### Quando disinstalli

`desinstalar.sh --purgar` cancella solo le tabelle della piattaforma. L'intero database si cancella solo se l'ha creato il programma di installazione e non resta nessun'altra tabella.

## Esempio: tutto insieme

Un server con il sito della scuola in `https://www.micentro.es`, Icecast sulla 8000 e un database `colegio` condiviso. La piattaforma va in `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

La porta interna (8001) la sceglie il programma di installazione.

## Problemi frequenti

| Che cosa succede | Che cosa fare |
|---|---|
| Ho installato la 2.0.0rc1 o una versione precedente e il sito che c'era non si vede più | Quelle versioni disattivavano il sito predefinito di Apache. Riattivalo: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Poi esegui il nuovo `instalar.sh` |
| Quando entri compare l'altro sito | Entra con il nome della piattaforma, non con l'IP. Guarda in `sudo apache2ctl -S` quale sito risponde a quel nome. Un sito definito con un IP (`<VirtualHost 192.168.1.5:443>`) ha la precedenza su quelli di `*:443`: cambialo in `*:443` |
| Il nome non si trova | Manca nel DNS della scuola. Per provare, aggiungi `192.168.1.50 ml.centro.lan` al file `hosts` del tuo computer |
| «la configuración actual de Apache tiene errores» | Sono errori precedenti all'installazione. Correggili finché `sudo apache2ctl configtest` dice «Syntax OK» |
| «no son pareja» quando indichi un certificato | Il certificato e la chiave sono di coppie diverse, o la chiave ha una password |

Per togliere la piattaforma e lasciare Apache com'era: `sudo ./instalacion/desinstalar.sh`. Gli altri siti restano attivi.

## Che cosa è stato provato

In container con Ubuntu 26.04, Apache 2.4.66, Icecast sulla porta 8000 e MariaDB con un database `latin1` condiviso: i casi da 1 a 4, ripetere l'installazione, aggiornare e disinstallare. Il database con prefisso, anche con MySQL 8.4. Non è stato provato Let's Encrypt accanto ad altri siti, perché serve un dominio pubblico.
