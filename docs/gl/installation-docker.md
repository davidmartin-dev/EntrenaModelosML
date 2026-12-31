# Instalación con Docker (Caddy + contedores)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../instalacion-docker.md), vale o orixinal.

Para un servidor que xa usa Docker, ou para probar a plataforma sen tocar o sistema. Antes de empezar, mira os [requisitos](installation.md#requisitos).

Fai falta Docker co complemento `compose` (Docker Engine 24 ou máis novo).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # dominio, contrasinal do administrador, traballadores...
docker compose up -d --build               # con SQLite
```

Con MariaDB, pon en `.env` a liña `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, onde `CLAVE` é a túa `EMML_MYSQL_CLAVE`, e arranca con:

```bash
docker compose --profile mysql up -d --build
```

Cunha base de datos MySQL que xa existe e se comparte con outras aplicacións, pon tamén `EMML_BD_PREFIJO` (ver [MySQL sen root](installation-existing-server.md#con-docker)).

Con GPU NVIDIA fai falta NVIDIA Container Toolkit. Pon `EMML_VARIANTE=gpu` en `.env` e arranca con:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

A web queda en `https://EMML_DOMINIO/`.

## Contedores e volumes

| Contedor | Que fai |
|---|---|
| `api` | A web e a API (porto 8000, só dentro da rede de Docker). Ao arrancar prepara a base de datos e crea o administrador de `.env` se non existe |
| `trabajadores` | A cola de adestramento: `EMML_TRABAJADORES` procesos |
| `caddy` | HTTPS nos portos 80 e 443. Con `EMML_TLS=internal` usa o seu propio certificado (rede local); cun correo, Let's Encrypt |
| `mysql` | MariaDB 11.8, só con `--profile mysql` |

| Volume | Contén |
|---|---|
| `datos` | Proxectos, modelos, copias, SQLite e redes preadestradas |
| `config` | `config.toml` (créase a primeira vez) |
| `caddy` | Certificados de Caddy |
| `mysql` | Base de datos de MariaDB |

O que vai en `.env` manda sobre `config.toml`: a base de datos e os traballadores. Os axustes do panel mandan sobre os dous.

## Imaxes

A imaxe constrúese con `docker/Dockerfile`, a partir de Ubuntu 26.04. Hai tres variantes:

- `cpu`: con TensorFlow para CPU. Ocupa 1 GB comprimida e 4,4 GB no disco.
- `gpu`: con TensorFlow e CUDA.
- `basica`: sen redes neuronais, só scikit-learn.

As redes preadestradas van dentro da imaxe, así que non fai falta internet para usalas. Se a rede do centro inspecciona HTTPS co seu propio certificado, pásao ao construír:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Uso diario, copias e actualización

```bash
docker compose logs -f trabajadores                    # ver os adestramentos
docker compose exec api entrenamodelosml copia crear   # copia no volume datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # sacar unha copia do contedor

git pull && docker compose up -d --build               # actualizar (o esquema actualízase ao arrancar)

# restaurar (borra o actual)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Se `git pull` responde «You are not currently on a branch», elixe a versión nova pola súa etiqueta, por exemplo `git fetch --tags && git checkout v2.1.2`, e repite `docker compose up -d --build`.

Para desinstalar, `docker compose down` conserva os volumes. `docker compose down -v` borra tamén os volumes: **todos os datos**.

## Abrir a plataforma fóra do centro

Primeiro le [Abrir a plataforma fóra do centro](installation.md#abrir-a-plataforma-fóra-do-centro-nat-e-https). Despois, co dominio público apuntando ao router e os portos 80 e 443 redirixidos ao servidor, pon en `.env`:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # un correo en vez de «internal»: Caddy pide o certificado a Let's Encrypt
```

Logo reinicia Caddy con `docker compose up -d`. Caddy renova o certificado só e gárdao no volume `caddy`.

## Problemas frecuentes

| Que pasa | Que facer |
| --- | --- |
| O navegador non deixa usar a cámara nin o micrófono | Entra por `https://`. Con `EMML_TLS=internal`, o navegador avisa a primeira vez. Para non ter o aviso, instala nos equipos a CA de Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` non chega a *healthy* | `docker compose logs api`. Con MariaDB, se sae «La base de datos no responde», revisa `EMML_BD_URL` e que `EMML_MYSQL_CLAVE` sexa a mesma nas dúas liñas |
| Cambiei `EMML_MYSQL_CLAVE` e xa non conecta | MariaDB só usa a clave ao crear o seu volume. Cámbiaa dentro (`docker compose exec mysql mariadb -uroot -p`) ou volve crear o volume `mysql` (borra a base de datos) |
| Os portos 80 ou 443 están ocupados | Outro servidor web úsaos. Cambia `EMML_PUERTO_HTTP` e `EMML_PUERTO_HTTPS` en `.env`, ou para ese servidor |
| Un adestramento queda «na cola» | `docker compose ps` y `docker compose logs trabajadores` |
| Cambiei os traballadores no panel e non cambia nada | `docker compose restart trabajadores` (o de `.env` manda se `EMML_TRABAJADORES` ten valor) |
| A imaxe non se constrúe: `CERTIFICATE_VERIFY_FAILED` | A rede inspecciona HTTPS: constrúe con `--secret id=ca,src=ca-del-centro.crt` (ver [Imaxes](#imaxes)) |
| Docker Hub responde «too many requests» | Agarda uns minutos ou inicia sesión con `docker login` |
| Esquecín o contrasinal do administrador | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` crea outro administrador; con el podes cambiar o contrasinal do primeiro |
