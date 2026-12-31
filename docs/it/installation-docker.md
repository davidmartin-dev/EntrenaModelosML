# Installazione con Docker (Caddy + container)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../instalacion-docker.md).

Per un server che usa già Docker, o per provare la piattaforma senza toccare il sistema. Prima di cominciare, guarda i [requisiti](installation.md#requisiti).

Serve Docker con il plugin `compose` (Docker Engine 24 o più recente).

## Installare

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # dominio, password dell'amministratore, worker...
docker compose up -d --build               # con SQLite
```

Con MariaDB, metti in `.env` la riga `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, dove `CLAVE` è la tua `EMML_MYSQL_CLAVE`, e avvia con:

```bash
docker compose --profile mysql up -d --build
```

Con un database MySQL che esiste già ed è condiviso con altre applicazioni, metti anche `EMML_BD_PREFIJO` (vedi [MySQL senza root](installation-existing-server.md#con-docker)).

Con una GPU NVIDIA serve NVIDIA Container Toolkit. Metti `EMML_VARIANTE=gpu` in `.env` e avvia con:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Il sito resta in `https://EMML_DOMINIO/`.

## Container e volumi

| Container | Che cosa fa |
|---|---|
| `api` | Il sito e l'API (porta 8000, solo dentro la rete di Docker). All'avvio prepara il database e crea l'amministratore di `.env` se non esiste |
| `trabajadores` | La coda di addestramento: `EMML_TRABAJADORES` processi |
| `caddy` | HTTPS sulle porte 80 e 443. Con `EMML_TLS=internal` usa il proprio certificato (rete locale); con un'email, Let's Encrypt |
| `mysql` | MariaDB 11.8, solo con `--profile mysql` |

| Volume | Contiene |
|---|---|
| `datos` | Progetti, modelli, copie, SQLite e reti preaddestrate |
| `config` | `config.toml` (si crea la prima volta) |
| `caddy` | Certificati di Caddy |
| `mysql` | Database di MariaDB |

Ciò che è in `.env` prevale su `config.toml`: il database e i worker. Le impostazioni del pannello prevalgono su entrambi.

## Immagini

L'immagine si costruisce con `docker/Dockerfile`, a partire da Ubuntu 26.04. Ci sono tre varianti:

- `cpu`: con TensorFlow per CPU. Occupa 1 GB compressa e 4,4 GB su disco.
- `gpu`: con TensorFlow e CUDA.
- `basica`: senza reti neurali, solo scikit-learn.

Le reti preaddestrate sono dentro l'immagine, quindi non serve internet per usarle. Se la rete della scuola ispeziona HTTPS con un proprio certificato, passalo durante la costruzione:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Uso quotidiano, copie e aggiornamento

```bash
docker compose logs -f trabajadores                    # vedere gli addestramenti
docker compose exec api entrenamodelosml copia crear   # copia nel volume datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # estrarre una copia dal container

git pull && docker compose up -d --build               # aggiornare (lo schema si aggiorna all'avvio)

# ripristinare (cancella i dati attuali)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Se `git pull` risponde «You are not currently on a branch», scegli la nuova versione con la sua etichetta, per esempio `git fetch --tags && git checkout v2.1.2`, e ripeti `docker compose up -d --build`.

Per disinstallare, `docker compose down` conserva i volumi. `docker compose down -v` cancella anche i volumi: **tutti i dati**.

## Aprire la piattaforma fuori dalla scuola

Leggi prima [Aprire la piattaforma fuori dalla scuola](installation.md#aprire-la-piattaforma-fuori-dalla-scuola-nat-e-https). Poi, con il dominio pubblico che punta al router e le porte 80 e 443 inoltrate al server, metti in `.env`:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # un'email al posto di «internal»: Caddy chiede il certificato a Let's Encrypt
```

Poi riavvia Caddy con `docker compose up -d`. Caddy rinnova il certificato da solo e lo salva nel volume `caddy`.

## Problemi frequenti

| Che cosa succede | Che cosa fare |
| --- | --- |
| Il browser non permette di usare la fotocamera né il microfono | Entra da `https://`. Con `EMML_TLS=internal`, il browser avvisa la prima volta. Per non avere l'avviso, installa sui computer la CA di Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` non arriva a *healthy* | `docker compose logs api`. Con MariaDB, se compare «La base de datos no responde», controlla `EMML_BD_URL` e che `EMML_MYSQL_CLAVE` sia la stessa nelle due righe |
| Ho cambiato `EMML_MYSQL_CLAVE` e non si collega più | MariaDB usa la password solo quando crea il suo volume. Cambiala dall'interno (`docker compose exec mysql mariadb -uroot -p`) o ricrea il volume `mysql` (cancella il database) |
| Le porte 80 o 443 sono occupate | Le usa un altro server web. Cambia `EMML_PUERTO_HTTP` e `EMML_PUERTO_HTTPS` in `.env`, o ferma quel server |
| Un addestramento resta «in coda» | `docker compose ps` y `docker compose logs trabajadores` |
| Ho cambiato i worker nel pannello e non cambia nulla | `docker compose restart trabajadores` (prevale `.env` se `EMML_TRABAJADORES` ha un valore) |
| L'immagine non si costruisce: `CERTIFICATE_VERIFY_FAILED` | La rete ispeziona HTTPS: costruisci con `--secret id=ca,src=ca-del-centro.crt` (vedi [Immagini](#immagini)) |
| Docker Hub risponde «too many requests» | Aspetta qualche minuto o accedi con `docker login` |
| Ho dimenticato la password dell'amministratore | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` crea un altro amministratore; con quello puoi cambiare la password del primo |
