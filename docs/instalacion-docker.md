# Instalación con Docker (Caddy + contenedores)

Para un servidor que ya usa Docker, o para probar la plataforma sin tocar el sistema. Antes de empezar, mira los [requisitos](instalacion.md#requisitos).

Hace falta Docker con el complemento `compose` (Docker Engine 24 o más nuevo).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # dominio, contraseña del administrador, trabajadores...
docker compose up -d --build               # con SQLite
```

Con MariaDB, pon en `.env` la línea `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, donde `CLAVE` es tu `EMML_MYSQL_CLAVE`, y arranca con:

```bash
docker compose --profile mysql up -d --build
```

Con una base de datos MySQL que ya existe y se comparte con otras aplicaciones, pon también `EMML_BD_PREFIJO` (ver [MySQL sin root](instalacion-servidor-existente.md#con-docker)).

Con GPU NVIDIA hace falta NVIDIA Container Toolkit. Pon `EMML_VARIANTE=gpu` en `.env` y arranca con:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

La web queda en `https://EMML_DOMINIO/`.

## Contenedores y volúmenes

| Contenedor | Qué hace |
|---|---|
| `api` | La web y la API (puerto 8000, solo dentro de la red de Docker). Al arrancar prepara la base de datos y crea el administrador de `.env` si no existe |
| `trabajadores` | La cola de entrenamiento: `EMML_TRABAJADORES` procesos |
| `caddy` | HTTPS en los puertos 80 y 443. Con `EMML_TLS=internal` usa su propio certificado (red local); con un correo, Let's Encrypt |
| `mysql` | MariaDB 11.8, solo con `--profile mysql` |

| Volumen | Contiene |
|---|---|
| `datos` | Proyectos, modelos, copias, SQLite y redes preentrenadas |
| `config` | `config.toml` (se crea la primera vez) |
| `caddy` | Certificados de Caddy |
| `mysql` | Base de datos de MariaDB |

Lo que va en `.env` manda sobre `config.toml`: la base de datos y los trabajadores. Los ajustes del panel mandan sobre los dos.

## Imágenes

La imagen se construye con `docker/Dockerfile`, a partir de Ubuntu 26.04. Hay tres variantes:

- `cpu`: con TensorFlow para CPU. Ocupa 1 GB comprimida y 4,4 GB en disco.
- `gpu`: con TensorFlow y CUDA.
- `basica`: sin redes neuronales, solo scikit-learn.

Las redes preentrenadas van dentro de la imagen, así que no hace falta internet para usarlas. Si la red del centro inspecciona HTTPS con su propio certificado, pásalo al construir:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Uso diario, copias y actualización

```bash
docker compose logs -f trabajadores                    # ver los entrenamientos
docker compose exec api entrenamodelosml copia crear   # copia en el volumen datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # sacar una copia del contenedor

git pull && docker compose up -d --build               # actualizar (el esquema se actualiza al arrancar)

# restaurar (borra lo actual)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Si `git pull` responde «You are not currently on a branch», elige la versión nueva por su etiqueta, por ejemplo `git fetch --tags && git checkout v2.0.0rc2`, y repite `docker compose up -d --build`.

Para desinstalar, `docker compose down` conserva los volúmenes. `docker compose down -v` borra también los volúmenes: **todos los datos**.

## Abrir la plataforma fuera del centro

Primero lee [Abrir la plataforma fuera del centro](instalacion.md#abrir-la-plataforma-fuera-del-centro-nat-y-https). Después, con el dominio público apuntando al router y los puertos 80 y 443 redirigidos al servidor, pon en `.env`:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # un correo en vez de «internal»: Caddy pide el certificado a Let's Encrypt
```

Luego reinicia Caddy con `docker compose up -d`. Caddy renueva el certificado solo y lo guarda en el volumen `caddy`.

## Problemas frecuentes

| Qué pasa | Qué hacer |
| --- | --- |
| El navegador no deja usar la cámara ni el micrófono | Entra por `https://`. Con `EMML_TLS=internal`, el navegador avisa la primera vez. Para no tener el aviso, instala en los equipos la CA de Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` no llega a *healthy* | `docker compose logs api`. Con MariaDB, si sale «La base de datos no responde», revisa `EMML_BD_URL` y que `EMML_MYSQL_CLAVE` sea la misma en las dos líneas |
| He cambiado `EMML_MYSQL_CLAVE` y ya no conecta | MariaDB solo usa la clave al crear su volumen. Cámbiala dentro (`docker compose exec mysql mariadb -uroot -p`) o vuelve a crear el volumen `mysql` (borra la base de datos) |
| Los puertos 80 o 443 están ocupados | Otro servidor web los usa. Cambia `EMML_PUERTO_HTTP` y `EMML_PUERTO_HTTPS` en `.env`, o para ese servidor |
| Un entrenamiento se queda «en cola» | `docker compose ps` y `docker compose logs trabajadores` |
| He cambiado los trabajadores en el panel y no cambia nada | `docker compose restart trabajadores` (lo de `.env` manda si `EMML_TRABAJADORES` tiene valor) |
| La imagen no se construye: `CERTIFICATE_VERIFY_FAILED` | La red inspecciona HTTPS: construye con `--secret id=ca,src=ca-del-centro.crt` (ver [Imágenes](#imágenes)) |
| Docker Hub responde «too many requests» | Espera unos minutos o inicia sesión con `docker login` |
| He olvidado la contraseña del administrador | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` crea otro administrador; con él puedes cambiar la contraseña del primero |
