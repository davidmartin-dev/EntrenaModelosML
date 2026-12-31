# Instalação com Docker (Caddy + contentores)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../instalacion-docker.md).

Para um servidor que já usa Docker, ou para experimentar a plataforma sem mexer no sistema. Antes de começar, vê os [requisitos](installation.md#requisitos).

É preciso o Docker com o complemento `compose` (Docker Engine 24 ou mais recente).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # domínio, palavra-passe do administrador, trabalhadores...
docker compose up -d --build               # com SQLite
```

Com MariaDB, põe em `.env` a linha `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, em que `CLAVE` é a tua `EMML_MYSQL_CLAVE`, e arranca com:

```bash
docker compose --profile mysql up -d --build
```

Com uma base de dados MySQL que já existe e é partilhada com outras aplicações, põe também `EMML_BD_PREFIJO` (ver [MySQL sem root](installation-existing-server.md#com-docker)).

Com GPU NVIDIA é preciso o NVIDIA Container Toolkit. Põe `EMML_VARIANTE=gpu` em `.env` e arranca com:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

A web fica em `https://EMML_DOMINIO/`.

## Contentores e volumes

| Contentor | O que faz |
|---|---|
| `api` | A web e a API (porta 8000, só dentro da rede do Docker). Ao arrancar prepara a base de dados e cria o administrador de `.env` se não existir |
| `trabajadores` | A fila de treino: `EMML_TRABAJADORES` processos |
| `caddy` | HTTPS nas portas 80 e 443. Com `EMML_TLS=internal` usa o seu próprio certificado (rede local); com um email, Let's Encrypt |
| `mysql` | MariaDB 11.8, só com `--profile mysql` |

| Volume | Contém |
|---|---|
| `datos` | Projetos, modelos, cópias, SQLite e redes pré-treinadas |
| `config` | `config.toml` (cria-se da primeira vez) |
| `caddy` | Certificados do Caddy |
| `mysql` | Base de dados da MariaDB |

O que está em `.env` manda sobre `config.toml`: a base de dados e os trabalhadores. As definições do painel mandam sobre ambos.

## Imagens

A imagem é construída com `docker/Dockerfile`, a partir do Ubuntu 26.04. Há três variantes:

- `cpu`: com TensorFlow para CPU. Ocupa 1 GB comprimida e 4,4 GB em disco.
- `gpu`: com TensorFlow e CUDA.
- `basica`: sem redes neuronais, só scikit-learn.

As redes pré-treinadas vão dentro da imagem, por isso não é preciso internet para as usar. Se a rede da escola inspeciona HTTPS com o seu próprio certificado, passa-o ao construir:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Uso diário, cópias e atualização

```bash
docker compose logs -f trabajadores                    # ver os treinos
docker compose exec api entrenamodelosml copia crear   # cópia no volume datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # tirar uma cópia do contentor

git pull && docker compose up -d --build               # atualizar (o esquema atualiza-se ao arrancar)

# restaurar (apaga o atual)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Se `git pull` responder «You are not currently on a branch», escolhe a versão nova pela sua etiqueta, por exemplo `git fetch --tags && git checkout v2.1.2`, e repete `docker compose up -d --build`.

Para desinstalar, `docker compose down` conserva os volumes. `docker compose down -v` apaga também os volumes: **todos os dados**.

## Abrir a plataforma fora da escola

Primeiro lê [Abrir a plataforma fora da escola](installation.md#abrir-a-plataforma-fora-da-escola-nat-e-https). Depois, com o domínio público a apontar para o router e as portas 80 e 443 redirecionadas para o servidor, põe em `.env`:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # um email em vez de «internal»: o Caddy pede o certificado à Let's Encrypt
```

Depois reinicia o Caddy com `docker compose up -d`. O Caddy renova o certificado sozinho e guarda-o no volume `caddy`.

## Problemas frequentes

| O que acontece | O que fazer |
| --- | --- |
| O navegador não deixa usar a câmara nem o microfone | Entra por `https://`. Com `EMML_TLS=internal`, o navegador avisa da primeira vez. Para não ter o aviso, instala nos computadores a CA do Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` não chega a *healthy* | `docker compose logs api`. Com MariaDB, se aparecer «La base de datos no responde», revê `EMML_BD_URL` e se `EMML_MYSQL_CLAVE` é a mesma nas duas linhas |
| Mudei `EMML_MYSQL_CLAVE` e já não liga | A MariaDB só usa a chave ao criar o seu volume. Muda-a lá dentro (`docker compose exec mysql mariadb -uroot -p`) ou volta a criar o volume `mysql` (apaga a base de dados) |
| As portas 80 ou 443 estão ocupadas | Outro servidor web usa-as. Muda `EMML_PUERTO_HTTP` e `EMML_PUERTO_HTTPS` em `.env`, ou para esse servidor |
| Um treino fica «em fila» | `docker compose ps` y `docker compose logs trabajadores` |
| Mudei os trabalhadores no painel e nada muda | `docker compose restart trabajadores` (o de `.env` manda se `EMML_TRABAJADORES` tiver valor) |
| A imagem não se constrói: `CERTIFICATE_VERIFY_FAILED` | A rede inspeciona HTTPS: constrói com `--secret id=ca,src=ca-del-centro.crt` (ver [Imagens](#imagens)) |
| O Docker Hub responde «too many requests» | Espera uns minutos ou inicia sessão com `docker login` |
| Esqueci-me da palavra-passe do administrador | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` cria outro administrador; com ele podes mudar a palavra-passe do primeiro |
