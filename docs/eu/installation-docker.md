# Docker bidezko instalazioa (Caddy + edukiontziak)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../instalacion-docker.md) bat ez badator, jatorrizkoa da baliozkoa.

Dagoeneko Docker erabiltzen duen zerbitzari baterako, edo plataforma sistema ukitu gabe probatzeko. Hasi aurretik, begiratu [eskakizunak](installation.md#eskakizunak).

Docker behar da `compose` osagarriarekin (Docker Engine 24 edo berriagoa).

## Instalatu

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # domeinua, administratzailearen pasahitza, langileak...
docker compose up -d --build               # SQLiterekin
```

MariaDBrekin, jarri `.env` fitxategian `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4` lerroa, non `CLAVE` zure `EMML_MYSQL_CLAVE` den, eta abiarazi honekin:

```bash
docker compose --profile mysql up -d --build
```

Dagoeneko existitzen den eta beste aplikazio batzuekin partekatzen den MySQL datu-base batekin, jarri `EMML_BD_PREFIJO` ere (ikus [MySQL root gabe](installation-existing-server.md#dockerrekin)).

NVIDIA GPUarekin NVIDIA Container Toolkit behar da. Jarri `EMML_VARIANTE=gpu`, `.env` fitxategian, eta abiarazi honekin:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Weba `https://EMML_DOMINIO/` helbidean geratzen da.

## Edukiontziak eta bolumenak

| Edukiontzia | Zer egiten duen |
|---|---|
| `api` | Weba eta APIa (8000 ataka, Docker sarearen barruan bakarrik). Abiaraztean datu-basea prestatzen du eta `.env` fitxategiko administratzailea sortzen du existitzen ez bada |
| `trabajadores` | Entrenamendu-ilara: `EMML_TRABAJADORES` prozesu |
| `caddy` | HTTPS 80 eta 443 ataketan. `EMML_TLS=internal` balioarekin bere ziurtagiria erabiltzen du (sare lokala); posta elektroniko batekin, Let's Encrypt |
| `mysql` | MariaDB 11.8, `--profile mysql` aukerarekin bakarrik |

| Bolumena | Edukia |
|---|---|
| `datos` | Proiektuak, ereduak, kopiak, SQLite eta aurrez entrenatutako sareak |
| `config` | `config.toml` (lehen aldian sortzen da) |
| `caddy` | Caddyren ziurtagiriak |
| `mysql` | MariaDBren datu-basea |

`.env` fitxategian dagoenak `config.toml` fitxategiaren gainetik agintzen du: datu-baseak eta langileek. Paneleko ezarpenek bien gainetik agintzen dute.

## Irudiak

Irudia `docker/Dockerfile` fitxategiarekin eraikitzen da, Ubuntu 26.04 oinarri hartuta. Hiru aldaera daude:

- `cpu`: CPUrako TensorFlow-ekin. 1 GB hartzen du konprimituta eta 4,4 GB diskoan.
- `gpu`: TensorFlow eta CUDArekin.
- `basica`: neurona-sarerik gabe, scikit-learn bakarrik.

Aurrez entrenatutako sareak irudiaren barruan doaz, beraz ez da internetik behar erabiltzeko. Ikastetxeko sareak HTTPS bere ziurtagiriarekin ikuskatzen badu, eman eraikitzean:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Eguneroko erabilera, kopiak eta eguneratzea

```bash
docker compose logs -f trabajadores                    # entrenamenduak ikusi
docker compose exec api entrenamodelosml copia crear   # kopia datos bolumenean (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # kopia bat edukiontzitik ateratzea

git pull && docker compose up -d --build               # eguneratu (eskema abiaraztean eguneratzen da)

# berrezarri (oraingoa ezabatzen du)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

`git pull` komandoak «You are not currently on a branch» erantzuten badu, aukeratu bertsio berria bere etiketaren bidez, adibidez `git fetch --tags && git checkout v2.1.2`, eta errepikatu `docker compose up -d --build`.

Desinstalatzeko, `docker compose down` komandoak bolumenak gordetzen ditu. `docker compose down -v` komandoak bolumenak ere ezabatzen ditu: **datu guztiak**.

## Plataforma ikastetxetik kanpo irekitzea

Lehenik irakurri [Plataforma ikastetxetik kanpo irekitzea](installation.md#plataforma-ikastetxetik-kanpo-irekitzea-nat-eta-https). Gero, domeinu publikoak bideratzailea seinalatzen duela eta 80 eta 443 atakak zerbitzarira birbideratuta, jarri `.env` fitxategian:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # posta elektroniko bat «internal» ordez: Caddyk ziurtagiria Let's Encrypt-i eskatzen dio
```

Gero berrabiarazi Caddy `docker compose up -d` komandoarekin. Caddyk bere kabuz berritzen du ziurtagiria eta `caddy` bolumenean gordetzen du.

## Ohiko arazoak

| Zer gertatzen den | Zer egin |
| --- | --- |
| Nabigatzaileak ez du kamera ez mikrofonoa erabiltzen uzten | Sartu `https://` bidez. `EMML_TLS=internal` balioarekin, nabigatzaileak lehen aldian abisatzen du. Oharrik ez izateko, instalatu Caddyren CA ordenagailuetan: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` ez da *healthy* egoerara iristen | `docker compose logs api`. MariaDBrekin, «La base de datos no responde» ateratzen bada, berrikusi `EMML_BD_URL` eta `EMML_MYSQL_CLAVE` bera dela bi lerroetan |
| `EMML_MYSQL_CLAVE` aldatu dut eta ez da konektatzen | MariaDBk bere bolumena sortzean bakarrik erabiltzen du gakoa. Aldatu barrutik (`docker compose exec mysql mariadb -uroot -p`) edo sortu berriro `mysql` bolumena (datu-basea ezabatzen du) |
| 80 edo 443 atakak okupatuta daude | Beste web-zerbitzari batek erabiltzen ditu. Aldatu `EMML_PUERTO_HTTP` eta `EMML_PUERTO_HTTPS`, `.env` fitxategian, edo gelditu zerbitzari hori |
| Entrenamendu bat «ilaran» geratzen da | `docker compose ps` y `docker compose logs trabajadores` |
| Langileak panelean aldatu ditut eta ez da ezer aldatzen | `docker compose restart trabajadores` (`.env` fitxategikoak agintzen du `EMML_TRABAJADORES` aldagaiak balioa badu) |
| Irudia ez da eraikitzen: `CERTIFICATE_VERIFY_FAILED` | Sareak HTTPS ikuskatzen du: eraiki `--secret id=ca,src=ca-del-centro.crt` aukerarekin (ikus [Irudiak](#irudiak)) |
| Docker Hub-ek «too many requests» erantzuten du | Itxaron minutu batzuk edo hasi saioa `docker login` komandoarekin |
| Administratzailearen pasahitza ahaztu dut | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` komandoak beste administratzaile bat sortzen du; harekin lehenengoaren pasahitza alda dezakezu |
