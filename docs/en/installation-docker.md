# Docker installation (Caddy + containers)

> English version of [instalacion-docker.md](../instalacion-docker.md). If the two differ, the Spanish version is the reference.

For a server that already uses Docker, or to try the platform without touching the system. Before you start, check the [requirements](installation.md#requirements).

You need Docker with the `compose` plugin (Docker Engine 24 or newer).

## Installing

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # domain, administrator password, workers...
docker compose up -d --build               # with SQLite
```

With MariaDB, put the line `EMML_BD_URL=mysql+pymysql://entrenamodelosml:PASSWORD@mysql/entrenamodelosml?charset=utf8mb4` in `.env`, where `PASSWORD` is your `EMML_MYSQL_CLAVE`, and start with:

```bash
docker compose --profile mysql up -d --build
```

With an existing MySQL database shared with other applications, also set `EMML_BD_PREFIJO` (see [MySQL without root](installation-existing-server.md#with-docker)).

With an NVIDIA GPU you need the NVIDIA Container Toolkit. Put `EMML_VARIANTE=gpu` in `.env` and start with:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

The website is at `https://EMML_DOMINIO/`.

## Containers and volumes

| Container | What it does |
|---|---|
| `api` | The website and the API (port 8000, only inside the Docker network). On start it prepares the database and creates the administrator from `.env` if it doesn't exist |
| `trabajadores` | The training queue: `EMML_TRABAJADORES` processes |
| `caddy` | HTTPS on ports 80 and 443. With `EMML_TLS=internal` it uses its own certificate (local network); with an email address, Let's Encrypt |
| `mysql` | MariaDB 11.8, only with `--profile mysql` |

| Volume | Contains |
|---|---|
| `datos` | Projects, models, backups, SQLite and pretrained networks |
| `config` | `config.toml` (created the first time) |
| `caddy` | Caddy's certificates |
| `mysql` | MariaDB database |

What is in `.env` takes precedence over `config.toml`: the database and the workers. The panel settings take precedence over both.

## Images

The image is built with `docker/Dockerfile`, from Ubuntu 26.04. There are three variants:

- `cpu`: with TensorFlow for CPU. 1 GB compressed and 4.4 GB on disk.
- `gpu`: with TensorFlow and CUDA.
- `basica`: without neural networks, only scikit-learn.

The pretrained networks are inside the image, so no internet is needed to use them. If the school network inspects HTTPS with its own certificate, pass it when building:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/path/school-ca.crt -t entrenamodelosml:cpu ..
```

## Daily use, backups and updates

```bash
docker compose logs -f trabajadores                    # watch the trainings
docker compose exec api entrenamodelosml copia crear   # backup in the datos volume (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # take a backup out of the container

git pull && docker compose up -d --build               # update (the schema is updated on start)

# restore (deletes what is there now)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

If `git pull` answers "You are not currently on a branch", choose the new version by its tag, for example `git fetch --tags && git checkout v2.0.0rc3`, and repeat `docker compose up -d --build`.

To uninstall, `docker compose down` keeps the volumes. `docker compose down -v` also deletes the volumes: **all the data**.

## Opening the platform outside the school

First read [Opening the platform outside the school](installation.md#opening-the-platform-outside-the-school-nat-and-https). Then, with the public domain pointing to the router and ports 80 and 443 forwarded to the server, put in `.env`:

```bash
EMML_DOMINIO=ml.myschool.org
EMML_TLS=ict@myschool.org       # an email address instead of "internal": Caddy requests the certificate from Let's Encrypt
```

Then restart Caddy with `docker compose up -d`. Caddy renews the certificate by itself and keeps it in the `caddy` volume.

## Common problems

| What happens | What to do |
| --- | --- |
| The browser won't allow the camera or the microphone | Connect through `https://`. With `EMML_TLS=internal`, the browser warns the first time. To avoid the warning, install Caddy's CA on the computers: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` never becomes *healthy* | `docker compose logs api`. With MariaDB, if it says "La base de datos no responde" (the database is not responding), check `EMML_BD_URL` and that `EMML_MYSQL_CLAVE` is the same in both lines |
| I changed `EMML_MYSQL_CLAVE` and it no longer connects | MariaDB only uses the password when its volume is created. Change it inside (`docker compose exec mysql mariadb -uroot -p`) or create the `mysql` volume again (deletes the database) |
| Ports 80 or 443 are in use | Another web server is using them. Change `EMML_PUERTO_HTTP` and `EMML_PUERTO_HTTPS` in `.env`, or stop that server |
| A training stays "queued" | `docker compose ps` and `docker compose logs trabajadores` |
| I changed the workers in the panel and nothing changes | `docker compose restart trabajadores` (`.env` takes precedence if `EMML_TRABAJADORES` has a value) |
| The image won't build: `CERTIFICATE_VERIFY_FAILED` | The network inspects HTTPS: build with `--secret id=ca,src=school-ca.crt` (see [Images](#images)) |
| Docker Hub answers "too many requests" | Wait a few minutes or sign in with `docker login` |
| I forgot the administrator password | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=new-password api entrenamodelosml crear-admin other_admin` creates another administrator; with it you can change the first one's password |
