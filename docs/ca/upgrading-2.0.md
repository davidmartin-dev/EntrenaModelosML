# Actualitzar a la 2.0 i a la 2.1

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../actualizar-2.0.md), val l'original.

Si ja tens la 2.1.1, ves directament a [Des de la 2.1.1 a la 2.1.2](#des-de-la-211-a-la-212). Si tens la 2.1.0, a [Des de la 2.1.0 a la 2.1.2](#des-de-la-210-a-la-212). Si tens la 2.0, a [Des de la 2.0 a la 2.1](#des-de-la-20-a-la-21). La resta de la guia és per a qui ve de la 1.0, que pot passar a la 2.1 d'una vegada.

La 2.0 s'instal·la damunt de la 1.0 sense perdre res: comptes, contrasenyes, grups, projectes, exemples, models i baixades continuen igual. La base de dades s'actualitza sola. Aquesta guia diu què canvia, com actualitzar i com tornar enrere si calgués.

## Què porta la 2.0

- **Projectes de nombres** (sensors), amb quatre algorismes nous: arbre de decisió, bosc aleatori, veïns més propers i xarxa neuronal petita. Venen habilitats.
- **Baixades noves:** MicroPython (ESP32 i Raspberry Pi Pico) i codi C a mida per a les plaques, més petit i ràpid.
- **Diversos centres** al mateix servidor, amb el rol **director/a**. Amb un sol centre tot continua com a la 1.0 (vegeu [multicentro.md](multi-school.md)).
- **Nou idiomes** a la interfície i a les baixades: arriben l'alemany, el francès, l'italià i el portuguès. Els manuals, en castellà i en anglès.
- **Auditoria:** un registre de l'activitat dels usuaris, amb filtres, per a l'administració i la direcció (vegeu [administracion.md](administration.md#auditoria)).
- **Servidors que ja estan en ús:** l'instal·lador respecta els altres webs d'Apache i admet un prefix a les taules (vegeu [instalacion-servidor-existente.md](installation-existing-server.md)).
- **Mòduls experimentals** opcionals («Entén frases», «Detector de sons per a plaques», ESP-NN i ESP-DL). No s'instal·len sols: vegeu [administracion.md](administration.md#mòduls).

La llista completa és al [CHANGELOG](../../CHANGELOG.md).

Els requisits no canvien: el mateix sistema, la mateixa memòria i les mateixes dependències de Python.

## Abans d'actualitzar

1. Avisa el professorat: la plataforma s'atura un o dos minuts. Millor fora de l'horari de classe i sense entrenaments en marxa (*Tauler → Cua*).
2. Fes una còpia de seguretat i desa-la fora del servidor. `actualizar.sh` en fa una altra pel seu compte, però convé tenir-ne una a mà:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # instal·lació clàssica
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Actualitzar

**Instal·lació clàssica** (des de la carpeta on vas descarregar el codi):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

En arrencar, la base de dades passa per dues migracions:

- la 0007 afegeix les columnes dels projectes de nombres;
- la 0008 crea la taula de centres i porta tots els comptes, grups i projectes a un centre anomenat **«Centro por defecto»**.

Entra com a administrador i comprova la versió a *Administració → Servidor* (2.1.2).

## Des de la 2.1.1 a la 2.1.2

Des de la carpeta del codi:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instal·lació clàssica
docker compose up -d --build              # Docker, des de la carpeta docker/
```

No hi ha migracions de la base de dades, `config.toml` continua valent i els models ja entrenats també. Després:

1. Recarrega la pàgina a cada navegador amb Ctrl + F5. Si no, pot ser que faltin les icones o que es vegi algun text com «recursos.numeros_n» fins que el navegador renovi els fitxers.
2. **Només si fas servir ESP-DL**, puja `espdl-0.2.1.zip` a *Administració → Mòduls* amb *Substituir si ja està instal·lat* marcat, i prem el botó d'instal·lar els seus paquets si no ho vas poder fer amb la 0.2.0. Els altres mòduls no canvien.

Per tornar a la 2.1.1: `git checkout v2.1.1` i la mateixa ordre d'actualitzar. La base de dades és la mateixa.

## Des de la 2.1.0 a la 2.1.2

**Abans, revisa la caducitat de cada centre** a *El meu centre → Caducitat i quotes* (ho veu la direcció). Fins a la 2.1.0 no s'aplicava si la de la instal·lació estava desactivada, que és l'inicial. Des de la 2.1.1 sí, i en el primer minut després d'actualitzar s'arxiven els projectes sense ús i **s'esborren del tot els que feia més dies dels fixats que estaven arxivats**. Per veure abans la llista, sense canviar res:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # instal·lació clàssica
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, des de la carpeta docker/
```

Si no vols que s'esborri res, posa 0 als dies d'esborrat del centre.

Després, des de la carpeta del codi:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instal·lació clàssica
docker compose up -d --build              # Docker, des de la carpeta docker/
```

No hi ha migracions de la base de dades, `config.toml` continua valent i només cal tornar a instal·lar un mòdul, ESP-DL, si el fas servir (vegeu l'apartat anterior). `actualizar.sh` pot instal·lar una versió més nova de FastAPI, així que el servidor necessita internet. Recarrega la pàgina a cada navegador amb Ctrl + F5.

Per tornar a la 2.1.0: `git checkout v2.1.0` i la mateixa ordre d'actualitzar. La base de dades és la mateixa, però els projectes que hagi esborrat la caducitat només tornen amb la còpia prèvia.

## Des de la 2.0 a la 2.1

Revisa abans la caducitat dels centres, com s'explica a l'apartat anterior.

L'ordre és la mateixa, des de la carpeta del codi:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instal·lació clàssica
docker compose up -d --build              # Docker, des de la carpeta docker/
```

No hi ha migracions de la base de dades ni canvis a `config.toml`, i els models ja entrenats continuen valent. Després:

1. Recarrega la pàgina a cada navegador amb Ctrl + F5 si no veus els botons nous.
2. Per portar models a les plaques, instal·la a *Administració → Mòduls* els .zip de la versió, sense descomprimir (vegeu [els mòduls experimentals](../../modulos-experimentales/README.md)). Per registrar dades amb les plaques no en cal cap. Instal·la només els que hagis de fer servir:

| Placa | Mòduls |
| --- | --- |
| micro:bit V2, sense kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, paraules pròpies | `audio_palabras` (necessita TensorFlow) i `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit d'Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit de micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Si en vas provar algun abans de la versió final, instal·la-hi a sobre el .zip de la 2.1.2.

Per tornar a la 2.0: `git checkout v2.0.1` i `sudo ./instalacion/actualizar.sh`. La base de dades és la mateixa. Esborra abans els mòduls de la taula que hagis instal·lat, perquè necessiten la 2.1.

## Des d'una versió de prova

Per passar de la 2.0.0rc1, la rc2 o la rc3 a la 2.1.2, des de la carpeta del codi:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instal·lació clàssica
docker compose up -d --build              # Docker, des de la carpeta docker/
```

`git pull` no serveix si el codi és en una etiqueta («You are not currently on a branch»). Les dades i `config.toml` es conserven. No hi ha migracions noves.

`actualizar.sh` no toca Apache. Si en instal·lar la rc1 va deixar de veure's un altre web del servidor, segueix la taula de problemes d'[instalacion-servidor-existente.md](installation-existing-server.md#problemes-freqüents).

## Després d'actualitzar

1. **Posa nom al centre:** *Administració → Centres*, llapis a «Centro por defecto». El nom només el veuen l'administració i la direcció.
2. Si el servidor ha de donar servei a **altres centres**, crea'ls i dona'ls un compte de direcció (vegeu [multicentro.md](multi-school.md)). Si no, no cal fer res més: un sol centre funciona igual que a la 1.0.
3. Revisa a *Administració → Mòduls* que els algorismes de nombres estan habilitats (venen així) i, si vols, instal·la mòduls experimentals.
4. La 2.0 **registra l'activitat dels usuaris** amb la seva adreça IP (vegeu [Auditoria](administration.md#auditoria)). Es desa un any; per a un altre termini, afegeix a `config.toml` `[auditoria]` i `conservar_meses`. Si havies canviat la pàgina de *Termes i privacitat* (`locales/paginas/terminos.*.md`), afegeix-hi l'apartat «Registro de actividad».
5. Opcional: a *El meu perfil*, cada docent pot triar un dels idiomes nous.

Els models entrenats amb la 1.0 es continuen provant i descarregant, també en els idiomes nous. No cal tornar a entrenar-los.

## Còpies de la 1.0

Una còpia feta amb la 1.0 es pot restaurar en una 2.0 buida (`copia.sh restaurar`, o `entrenamodelosml copia restaurar` a Docker). Tot el que porta passa al «Centro por defecto». A l'inrevés no: una còpia de la 2.0 no es restaura a la 1.0.

## Tornar a la 1.0

Si alguna cosa anés malament, es torna a la 1.0 amb la còpia d'abans d'actualitzar. `actualizar.sh` la desa a `/var/lib/entrenamodelosml/copias` amb la data i l'hora de l'actualització. La base de dades de la 2.0 no serveix per a la 1.0, així que cal començar amb una base de dades buida:

1. Torna al codi de la 1.0: `git checkout v1.0.0`.
2. Aparta la base de dades de la 2.0:
   - SQLite: atura els serveis i canvia el nom de `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (i dels fitxers `-wal` i `-shm`, si n'hi ha);
   - MySQL o MariaDB: crea una base de dades nova buida i canvia-la a `config.toml`.
3. Instal·la la 1.0 a sobre (`sudo ./instalacion/actualizar.sh --sin-copia`) i restaura la còpia prèvia: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

El que es va fer amb la 2.0 després d'actualitzar (projectes de nombres, altres centres) es perd en tornar.

## Com s'ha provat

Amb una instal·lació de la 1.0.0 amb dades (administració, una docent, un grup, un projecte de textos amb un model entrenat), actualitzada a la 2.0 amb SQLite:

- entren l'administració, la docent i l'alumnat amb les seves contrasenyes de la 1.0;
- tot queda al «Centro por defecto» i els algorismes nous apareixen habilitats;
- el model de la 1.0 es prova i es descarrega per a TurboWarp, HTML, Python i MicroPython (en alemany);
- es creen projectes de nombres i es torna a entrenar;
- una còpia de la 1.0 es restaura en una 2.0 buida, i la tornada a la 1.0 amb la còpia prèvia funciona.

Amb MySQL 8.0 i MariaDB 10.11 s'ha provat el pas de la base de dades de la 1.0.0 a la 2.0.0 amb les mateixes dades: contrasenyes, «Centro por defecto», el model de la 1.0, entrenaments i projectes de nombres.

De la 2.0.1 a la 2.1.0, amb SQLite i els mateixos passos que fa `actualizar.sh`: els models de textos i de nombres de la 2.0 donen les mateixes respostes i es descarreguen igual, els .zip dels mòduls s'instal·len i, en tornar a la 2.0.1, tot continua funcionant.

De la 2.1.0 a la 2.1.1 i tornada, amb `actualizar.sh` i MariaDB en Ubuntu 26.04 i amb Docker i SQLite, en tots dos casos sense TensorFlow: un model de textos dona les mateixes respostes, es torna a entrenar en cada versió i la caducitat d'un centre arxiva i esborra just el que deia `caducidad --revisar`.

De la 2.1.1 a la 2.1.2 i tornada, amb MariaDB: amb `actualizar.sh` en Ubuntu 26.04 i amb les imatges de Docker, en tots dos casos sense TensorFlow. El model de textos dona les mateixes respostes i es torna a entrenar en cada versió.

Sense provar: l'actualització amb GPU, i amb Docker i MySQL.
