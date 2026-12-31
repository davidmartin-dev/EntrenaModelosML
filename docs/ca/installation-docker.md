# Instal·lació amb Docker (Caddy + contenidors)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../instalacion-docker.md), val l'original.

Per a un servidor que ja fa servir Docker, o per provar la plataforma sense tocar el sistema. Abans de començar, mira els [requisits](installation.md#requisits).

Cal Docker amb el complement `compose` (Docker Engine 24 o més nou).

## Instal·lar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # domini, contrasenya de l'administrador, treballadors...
docker compose up -d --build               # amb SQLite
```

Amb MariaDB, posa a `.env` la línia `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, on `CLAVE` és la teva `EMML_MYSQL_CLAVE`, i arrenca amb:

```bash
docker compose --profile mysql up -d --build
```

Amb una base de dades MySQL que ja existeix i es comparteix amb altres aplicacions, posa també `EMML_BD_PREFIJO` (vegeu [MySQL sense root](installation-existing-server.md#amb-docker)).

Amb GPU NVIDIA cal NVIDIA Container Toolkit. Posa `EMML_VARIANTE=gpu` a `.env` i arrenca amb:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

El web queda a `https://EMML_DOMINIO/`.

## Contenidors i volums

| Contenidor | Què fa |
|---|---|
| `api` | El web i l'API (port 8000, només dins de la xarxa de Docker). En arrencar prepara la base de dades i crea l'administrador de `.env` si no existeix |
| `trabajadores` | La cua d'entrenament: `EMML_TRABAJADORES` processos |
| `caddy` | HTTPS als ports 80 i 443. Amb `EMML_TLS=internal` fa servir el seu propi certificat (xarxa local); amb un correu, Let's Encrypt |
| `mysql` | MariaDB 11.8, només amb `--profile mysql` |

| Volum | Conté |
|---|---|
| `datos` | Projectes, models, còpies, SQLite i xarxes preentrenades |
| `config` | `config.toml` (es crea la primera vegada) |
| `caddy` | Certificats de Caddy |
| `mysql` | Base de dades de MariaDB |

El que va a `.env` mana sobre `config.toml`: la base de dades i els treballadors. Els ajustos del tauler manen sobre tots dos.

## Imatges

La imatge es construeix amb `docker/Dockerfile`, a partir d'Ubuntu 26.04. Hi ha tres variants:

- `cpu`: amb TensorFlow per a CPU. Ocupa 1 GB comprimida i 4,4 GB al disc.
- `gpu`: amb TensorFlow i CUDA.
- `basica`: sense xarxes neuronals, només scikit-learn.

Les xarxes preentrenades van dins de la imatge, així que no cal internet per fer-les servir. Si la xarxa del centre inspecciona HTTPS amb el seu propi certificat, passa'l en construir:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Ús diari, còpies i actualització

```bash
docker compose logs -f trabajadores                    # veure els entrenaments
docker compose exec api entrenamodelosml copia crear   # còpia al volum datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # treure una còpia del contenidor

git pull && docker compose up -d --build               # actualitzar (l'esquema s'actualitza en arrencar)

# restaurar (esborra l'actual)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Si `git pull` respon «You are not currently on a branch», tria la versió nova per la seva etiqueta, per exemple `git fetch --tags && git checkout v2.1.2`, i repeteix `docker compose up -d --build`.

Per desinstal·lar, `docker compose down` conserva els volums. `docker compose down -v` esborra també els volums: **totes les dades**.

## Obrir la plataforma fora del centre

Primer llegeix [Obrir la plataforma fora del centre](installation.md#obrir-la-plataforma-fora-del-centre-nat-i-https). Després, amb el domini públic apuntant a l'encaminador i els ports 80 i 443 redirigits al servidor, posa a `.env`:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # un correu en comptes de «internal»: Caddy demana el certificat a Let's Encrypt
```

Després reinicia Caddy amb `docker compose up -d`. Caddy renova el certificat sol i el desa al volum `caddy`.

## Problemes freqüents

| Què passa | Què cal fer |
| --- | --- |
| El navegador no deixa fer servir la càmera ni el micròfon | Entra per `https://`. Amb `EMML_TLS=internal`, el navegador avisa la primera vegada. Per no tenir l'avís, instal·la als equips la CA de Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` no arriba a *healthy* | `docker compose logs api`. Amb MariaDB, si surt «La base de datos no responde», revisa `EMML_BD_URL` i que `EMML_MYSQL_CLAVE` sigui la mateixa a les dues línies |
| He canviat `EMML_MYSQL_CLAVE` i ja no connecta | MariaDB només fa servir la clau en crear el seu volum. Canvia-la a dins (`docker compose exec mysql mariadb -uroot -p`) o torna a crear el volum `mysql` (esborra la base de dades) |
| Els ports 80 o 443 estan ocupats | Un altre servidor web els fa servir. Canvia `EMML_PUERTO_HTTP` i `EMML_PUERTO_HTTPS` a `.env`, o atura aquell servidor |
| Un entrenament es queda «en cua» | `docker compose ps` y `docker compose logs trabajadores` |
| He canviat els treballadors al tauler i no canvia res | `docker compose restart trabajadores` (el de `.env` mana si `EMML_TRABAJADORES` té valor) |
| La imatge no es construeix: `CERTIFICATE_VERIFY_FAILED` | La xarxa inspecciona HTTPS: construeix amb `--secret id=ca,src=ca-del-centro.crt` (vegeu [Imatges](#imatges)) |
| Docker Hub respon «too many requests» | Espera uns minuts o inicia sessió amb `docker login` |
| He oblidat la contrasenya de l'administrador | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` crea un altre administrador; amb ell pots canviar la contrasenya del primer |
