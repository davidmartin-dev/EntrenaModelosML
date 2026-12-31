# Installation avec Docker (Caddy + conteneurs)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../instalacion-docker.md) fait foi.

Pour un serveur qui utilise déjà Docker, ou pour essayer la plateforme sans toucher au système. Avant de commencer, regarde la [configuration requise](installation.md#configuration-requise).

Il faut Docker avec l'extension `compose` (Docker Engine 24 ou plus récent).

## Installer

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # domaine, mot de passe de l'administrateur, processus d'entraînement…
docker compose up -d --build               # avec SQLite
```

Avec MariaDB, mets dans `.env` la ligne `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, où `CLAVE` est ton `EMML_MYSQL_CLAVE`, et démarre avec :

```bash
docker compose --profile mysql up -d --build
```

Avec une base de données MySQL qui existe déjà et est partagée avec d'autres applications, mets aussi `EMML_BD_PREFIJO` (voir [MySQL sans root](installation-existing-server.md#avec-docker)).

Avec un GPU NVIDIA, il faut NVIDIA Container Toolkit. Mets `EMML_VARIANTE=gpu` dans `.env` et démarre avec :

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Le site est à l'adresse `https://EMML_DOMINIO/`.

## Conteneurs et volumes

| Conteneur | Ce qu'elle fait |
|---|---|
| `api` | Le site et l'API (port 8000, seulement dans le réseau de Docker). Au démarrage, il prépare la base de données et crée l'administrateur de `.env` s'il n'existe pas |
| `trabajadores` | La file d'entraînement : `EMML_TRABAJADORES` processus |
| `caddy` | HTTPS sur les ports 80 et 443. Avec `EMML_TLS=internal`, il utilise son propre certificat (réseau local) ; avec une adresse e-mail, Let's Encrypt |
| `mysql` | MariaDB 11.8, seulement avec `--profile mysql` |

| Volume | Contient |
|---|---|
| `datos` | Projets, modèles, sauvegardes, SQLite et réseaux préentraînés |
| `config` | `config.toml` (créé la première fois) |
| `caddy` | Certificats de Caddy |
| `mysql` | Base de données de MariaDB |

Ce qui est dans `.env` l'emporte sur `config.toml` : la base de données et les processus d'entraînement. Les réglages du tableau de bord l'emportent sur les deux.

## Images

L'image est construite avec `docker/Dockerfile`, à partir d'Ubuntu 26.04. Il y a trois variantes :

- `cpu` : avec TensorFlow pour CPU. Elle occupe 1 Go compressée et 4,4 Go sur le disque.
- `gpu` : avec TensorFlow et CUDA.
- `basica` : sans réseaux de neurones, seulement scikit-learn.

Les réseaux préentraînés sont dans l'image, il ne faut donc pas internet pour les utiliser. Si le réseau de l'établissement inspecte HTTPS avec son propre certificat, passe-le à la construction :

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Utilisation quotidienne, sauvegardes et mise à jour

```bash
docker compose logs -f trabajadores                    # voir les entraînements
docker compose exec api entrenamodelosml copia crear   # sauvegarde dans le volume datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # sortir une sauvegarde du conteneur

git pull && docker compose up -d --build               # mettre à jour (le schéma se met à jour au démarrage)

# restaurer (efface l'état actuel)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Si `git pull` répond « You are not currently on a branch », choisis la nouvelle version par son étiquette, par exemple `git fetch --tags && git checkout v2.1.2`, et relance `docker compose up -d --build`.

Pour désinstaller, `docker compose down` conserve les volumes. `docker compose down -v` efface aussi les volumes : **toutes les données**.

## Ouvrir la plateforme hors de l'établissement

Lis d'abord [Ouvrir la plateforme hors de l'établissement](installation.md#ouvrir-la-plateforme-hors-de-létablissement-nat-et-https). Ensuite, avec le domaine public qui pointe vers le routeur et les ports 80 et 443 redirigés vers le serveur, mets dans `.env` :

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # une adresse e-mail au lieu de « internal » : Caddy demande le certificat à Let's Encrypt
```

Redémarre ensuite Caddy avec `docker compose up -d`. Caddy renouvelle le certificat tout seul et le garde dans le volume `caddy`.

## Problèmes fréquents

| Ce qui se passe | Que faire |
| --- | --- |
| Le navigateur n'autorise ni la caméra ni le micro | Entre par `https://`. Avec `EMML_TLS=internal`, le navigateur avertit la première fois. Pour éviter l'avertissement, installe sur les ordinateurs l'autorité de Caddy : `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` n'arrive pas à *healthy* | `docker compose logs api`. Avec MariaDB, si « La base de datos no responde » s'affiche, vérifie `EMML_BD_URL` et que `EMML_MYSQL_CLAVE` est le même dans les deux lignes |
| J'ai changé `EMML_MYSQL_CLAVE` et il ne se connecte plus | MariaDB n'utilise le mot de passe qu'à la création de son volume. Change-le de l'intérieur (`docker compose exec mysql mariadb -uroot -p`) ou recrée le volume `mysql` (cela efface la base de données) |
| Les ports 80 ou 443 sont occupés | Un autre serveur web les utilise. Change `EMML_PUERTO_HTTP` et `EMML_PUERTO_HTTPS` dans `.env`, ou arrête ce serveur |
| Un entraînement reste « en attente » | `docker compose ps` y `docker compose logs trabajadores` |
| J'ai changé les processus d'entraînement dans le tableau de bord et rien ne change | `docker compose restart trabajadores` (`.env` l'emporte si `EMML_TRABAJADORES` a une valeur) |
| L'image ne se construit pas : `CERTIFICATE_VERIFY_FAILED` | Le réseau inspecte HTTPS : construis avec `--secret id=ca,src=ca-del-centro.crt` (voir [Images](#images)) |
| Docker Hub répond « too many requests » | Attends quelques minutes ou connecte-toi avec `docker login` |
| J'ai oublié le mot de passe de l'administrateur | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` crée un autre administrateur ; avec lui, tu peux changer le mot de passe du premier |
