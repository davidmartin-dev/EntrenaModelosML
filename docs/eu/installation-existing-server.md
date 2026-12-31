# Dagoeneko erabiltzen den zerbitzari batean instalatzea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../instalacion-servidor-existente.md) bat ez badator, jatorrizkoa da baliozkoa.

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Gida hau dagoeneko beste zerbitzu batzuk dituen ordenagailu baterako da: Apacheko web bat, beste norbaitek administratzen duen MySQL bat, Icecast 8000 atakan... [Instalazio klasikoa](installation-classic.md) osatzen du. Instalatzaileak ez ditu aldatzen dauden Apache guneak, ez beste datu-baseak, ez atakak okupatzen dituzten programak.

| Zure kasua | Joan hona |
|---|---|
| Apachek dagoeneko web bat zerbitzatzen du, **HTTPSrik gabe** | [1. kasua](#1-kasua-apache-badago-dagoeneko-httpsrik-gabe) |
| Apachek dagoeneko web bat zerbitzatzen du, **HTTPSrekin** | [2. kasua](#2-kasua-apache-badago-dagoeneko-httpsrekin) |
| Beste programa batek 8000 ataka (Icecast...), 80a edo 443a erabiltzen du | [3. kasua](#3-kasua-okupatutako-atakak) |
| MySQL root sarbiderik gabe, dagoeneko sortutako datu-base batekin bakarrik | [4. kasua](#4-kasua-mysql-root-gabe-dagoeneko-sortutako-datu-base-batekin) |

Kasuak elkartu daitezke: aukerak komando berean batzen dira. [Dena duen adibide bat](#adibidea-dena-batera) dago.

## Hasi aurretik: begiratu zer dagoen

```bash
sudo ss -ltnp                 # irekitako atakak eta bakoitza zein programak erabiltzen duen
sudo apache2ctl -S            # Apache guneak, beren izen, ataka eta fitxategiarekin
sudo apache2ctl configtest    # «Syntax OK» esan behar du
```

`ss` komandoaren irteeran, erreparatu ataka hauei: `:80`, `:443`, `:8000` eta `:3306` (MySQL).

Gorde Apacheren konfigurazioaren kopia bat ezer ukitu aurretik:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## 1. kasua: Apache badago dagoeneko, HTTPSrik gabe

Dagoen webak `http://` helbidean jarraitzen du eta plataforma `https://` helbidean gehitzen da, 443 atakan, libre dagoena. HTTPS behar da, hura gabe nabigatzaileak ez duelako kamera ez mikrofonoa erabiltzen uzten.

1. Egiaztatu inork ez duela 443a erabiltzen. Komando honek ez du lerrorik erakutsi behar, goiburuaz gain:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Aukeratu sartzeko izena. Zerbitzariarena bera izan daiteke (`aula.centro.lan`) edo berri bat (`ml.centro.lan`). Izen berri batek ikastetxeko DNSan edo ordenagailu bakoitzeko `hosts` fitxategian egon behar du.

3. Instalatu:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   «Apache ya sirve otros sitios, que no se tocan» ikusiko duzu, haien zerrendarekin.

4. Egiaztatu bi webak: `http://aula.centro.lan/` betikoa da eta `https://aula.centro.lan/` plataforma da.

Apachen aldatzen dena:

- `sites-available/entrenamodelosml.conf` gehitzen eta aktibatzen da.
- Modulu hauek aktibatzen dira: `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` eta `ssl`. Beste webak lehen ezer egiten ez zuten `rewrite` arauak dituzten `.htaccess` fitxategiak baditu, orain aplikatuko dira.
- Apache konexioak eten gabe birkargatzen da. Konfigurazio berria onartzen ez badu, instalatzaileak kendu egiten du eta gelditzen da.

Izen berri batekin, `http://ml.centro.lan/` helbideak bere kabuz `https://` helbidera eramaten du. Beste webak dagoeneko erabiltzen zuen izenarekin ez dago birbideratzerik, `http://` harena izaten jarraitzen duelako: banatu helbide osoa, `https://` eta guzti.

Zerbitzariak domeinu publiko bat badu eta Let's Encrypt-en ziurtagiria nahi baduzu, erabili beste gunerik ez duen izen bat: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## 2. kasua: Apache badago dagoeneko, HTTPSrekin

443 ataka Apacherena da dagoeneko, eta Apachek hainbat web zerbitza ditzake bertan bakoitzak bere izena badu. Bi aukera daude.

### A aukera: izen propio bat (gomendatua)

1. Sortu DNSan plataformarako izen bat, adibidez `ml.micentro.es`, zerbitzari berera seinalatzen duena.
2. Aukeratu ziurtagiria:

   - **Dagoeneko duzuna**, izen horretarako ere balio badu (adibidez, `*.micentro.es` izenerako bada). Haren fitxategiak eta izenak ikusteko:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Let's Encrypt-en berri bat**, zerbitzaria internetetik ikusten bada:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autosinatua**, ikastetxeko sarerako: `--https autofirmado`. Nabigatzaileak lehen aldian abisatuko du.

3. Sartu `https://ml.micentro.es/` helbidean eta egiaztatu betiko webak bere helbidean jarraitzen duela.

### B aukera: izen bera, beste ataka batean

DNSan izenik sortu ezin baduzu, plataforma izen berean joan daiteke beste ataka batekin, eta ziurtagiri berarekin:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

`https://www.micentro.es:8443/` helbidean sartzen da. Kamerak eta mikrofonoak 443an bezala funtzionatzen dute.

- Suebakirik badago, ireki ataka: `sudo ufw allow 8443/tcp`. Kanpotik sartzen bada, birbideratu bideratzailean ere.
- Ziurtagiria bere lekutik erabiltzen da, kopiatu gabe. Berritzen denean, Apachek birkargatu behar du; certbot-ek egiten du hori Apacherekin erabili bazen.

`--puerto-web` adierazten ez baduzu eta izena beste gune batek erabiltzen badu, instalatzaileak 8443tik aurrerako lehen ataka librea proposatzen du.

Plataforma ezin da azpikarpeta batean instalatu (`https://www.micentro.es/ml/`): izen edo ataka propioa behar du.

## 3. kasua: okupatutako atakak

### 8000 ataka, zerbitzarian

Ez duzu ezer egin behar. 8000a Apacheren eta plataformaren arteko barne-ataka da, eta ez da kanpotik ikusten. Okupatuta badago, instalatzaileak hurrengo librea bilatzen du eta esan egiten du:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Zuk aukeratzeko, gehitu `--puerto-interno 8010`.

Beste programa geroago iritsi bada eta plataformak abiarazteari utzi badio («El puerto 8000 ya lo usa otro programa», `sudo journalctl -u entrenamodelosml-web -n 20` komandoan), exekutatu berriro `instalar.sh` aukera berekin. Ataka zerbitzuan eta Apachen aldatzen du, eta datuak eta konfigurazioa gordetzen ditu.

### 8000 ataka, probetako edo garapeneko ordenagailu batean

Eskuz abiaraztean, plataformak zein ataka erabil dezakezun esaten du:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # eta ireki http://localhost:8001
```

Nork erabiltzen duen jakiteko: `sudo ss -ltnp 'sport = :8000'`.

### 80a edo 443a, beste web-zerbitzari batekin

Apache ez den programa batek erabiltzen baditu (nginx, Caddy, edukiontzi bat), instalatzailea ezer aldatu aurretik gelditzen da eta zein den esaten du. Hau egin dezakezu:

- programa hori gelditu, behar ez bada: `sudo systemctl disable --now nginx`;
- [Docker paketea](installation-docker.md) beste ataka batzuekin erabili: `EMML_PUERTO_HTTP=8080` eta `EMML_PUERTO_HTTPS=8443`, `.env` fitxategian.

## 4. kasua: MySQL root gabe, dagoeneko sortutako datu-base batekin

1. Eskatu MySQL administratzen duenari datu hauek: zerbitzaria (eta ataka, 3306 ez bada), datu-basearen izena, erabiltzailea eta pasahitza. Erabiltzaileak baimen hauek behar ditu **datu-base horretan**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Aukeratu **aurrizki** bat datu-basea beste aplikazio batzuekin partekatzen bada. Taula guztien izenaren aurretik doa: `ml_` aurrizkiarekin, `usuarios` taulak `ml_usuarios` izena du. 1etik 20ra letra xehe, zenbaki edo `_` balio dute, letra batekin hasita. Plataformak ez du bistarik sortzen, beraz taulekin nahikoa da.

3. Instalatu. Pasahitza aldagai batean jarrita ez da prozesuen zerrendan geratzen:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # idatzi pasahitza eta sakatu Sartu
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Beste zerbitzari edo ataka batekin: `--mysql-servidor bd.centro.lan:3307`. `sudo ./instalacion/instalar.sh` aukerarik gabe exekutatzen baduzu, instalatzaileak datu hauek ere galdetzen ditu.

4. Konfigurazioa gorde aurretik, instalatzaileak konexioa eta baimenak egiaztatzen ditu bi proba-taularekin, gero ezabatzen dituenak. Zerbaitek huts egiten badu, zer den esaten du eta komandoa errepika dezakezu.

Honela geratzen da `/etc/entrenamodelosml/config.toml` fitxategian:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

`url` balioa eskuz editatzen baduzu, pasahitzaren zeinu bereziak kodetuta doaz: `@` da `%40`, `/` da `%2F`, `:` da `%3A`, `#` da `%23` eta `%` da `%25`.

### Datu-basea egiaztatzea

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Mezua | Zer egin |
|---|---|
| `Access denied for user` | Erabiltzailea, pasahitza edo konektatzen den ordenagailua ez dira MySQLk dituenak |
| `... command denied to user` | Goiko zerrendako baimen bat falta da |
| `Can't connect to MySQL server` | Zerbitzaria edo ataka ez dira horiek, MySQL geldirik dago edo ez du sareko konexiorik onartzen |
| `ya hay tablas de otra aplicación con los mismos nombres` | Jarri aurrizki bat, edo beste bat. Ez da taularik ukitu |

### Dockerrekin

`docker/.env` fitxategian, `--profile mysql` gabe:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Edukiontzi baten barruan, `localhost` edukiontzia bera da: idatzi MySQL zerbitzariaren izena edo IPa.

### Plataformak dagoeneko SQLiterekin funtzionatzen badu

Administrazioa → Datu-basea atalean, idatzi datuak eta aurrizkia, probatu konexioa eta migratu. Gero jarri `config.toml` fitxategian panelak erakusten dituen lerroak eta berrabiarazi zerbitzuak.

### Aurrizkia geroago aldatzea

`config.toml` fitxategian `prefijo` bakarrik aldatzen baduzu, plataforma taula berri eta hutsekin abiarazten da. Segurtasun-kopiek ez dute aurrizkia gordetzen, beraz datuak pasatzeko balio dute:

1. Sortu kopia bat: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Aldatu `prefijo`, `config.toml` fitxategian.
3. Berrezarri: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Aurreko aurrizkia duten taulak datu-basean geratzen dira. Ezabatu dena badabilela egiaztatu duzunean.

### Desinstalatzean

`desinstalar.sh --purgar` komandoak plataformaren taulak bakarrik ezabatzen ditu. Datu-base osoa instalatzaileak sortu bazuen eta barruan beste taularik geratzen ez bada bakarrik ezabatzen da.

## Adibidea: dena batera

Ikastetxeko weba `https://www.micentro.es` helbidean, Icecast 8000an eta `colegio` datu-base partekatua dituen zerbitzari bat. Plataforma `https://ml.micentro.es` helbidean doa:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

Barne-ataka (8001) instalatzaileak aukeratzen du.

## Ohiko arazoak

| Zer gertatzen den | Zer egin |
|---|---|
| 2.0.0rc1 edo lehenagoko bertsio bat instalatu nuen eta lehen zegoen weba ez da ikusten | Bertsio haiek Apacheren gune lehenetsia desaktibatzen zuten. Aktibatu berriro: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Gero exekutatu `instalar.sh` berria |
| Sartzean beste weba ateratzen da | Sartu plataformaren izenarekin, ez IParekin. Begiratu `sudo apache2ctl -S` komandoan zein gunek erantzuten dion izen horri. IP batekin definitutako gune batek (`<VirtualHost 192.168.1.5:443>`) lehentasuna du `*:443` duten guneen gainetik: aldatu eta jarri `*:443` |
| Izena ez da aurkitzen | Ikastetxeko DNSan falta da. Probatzeko, gehitu `192.168.1.50 ml.centro.lan` zure ordenagailuko `hosts` fitxategian |
| «la configuración actual de Apache tiene errores» | Instalatu aurrekoak dira. Zuzendu `sudo apache2ctl configtest` komandoak «Syntax OK» esan arte |
| «no son pareja» ziurtagiri bat adieraztean | Ziurtagiria eta gakoa bikote desberdinetakoak dira, edo gakoak pasahitza du |

Plataforma kentzeko eta Apache zegoen bezala uzteko: `sudo ./instalacion/desinstalar.sh`. Gainerako guneek aktibo jarraitzen dute.

## Zer probatu den

Ubuntu 26.04, Apache 2.4.66, Icecast 8000 atakan eta `latin1` datu-base partekatua duen MariaDB dituzten edukiontzietan: 1etik 4ra bitarteko kasuak, instalazioa errepikatzea, eguneratzea eta desinstalatzea. Aurrizkia duen datu-basea, MySQL 8.4rekin ere bai. Ez da Let's Encrypt beste gune batzuen ondoan probatu, domeinu publiko bat behar delako.
