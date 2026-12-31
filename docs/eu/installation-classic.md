# Instalazio klasikoa (Apache + systemd)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../instalacion-clasica.md) bat ez badator, jatorrizkoa da baliozkoa.

Debian edo Ubuntu zerbitzari baterako. Dagoeneko beste web batzuk baditu Apachen, beste norbaitek administratzen duen MySQL bat edo atakak okupatuta, jarraitu hau ere: [Dagoeneko erabiltzen den zerbitzari batean instalatzea](installation-existing-server.md). Hasi aurretik, begiratu [eskakizunak](installation.md#eskakizunak).

## Instalatu

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

Instalatzaileak beharrezkoa galdetzen du; galdera bakoitzak gomendatutako balio bat dakar kortxeteen artean. Ezer ez erantzuteko:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Amaitzean webaren helbidea eta administratzailearen pasahitza erakusten ditu (sortu badu). **Aldatu sartzean.**

Egiten duena, urratsez urrats:

1. Sistema egiaztatzen du: banaketa, Python 3.11 edo berriagoa, memoria, diskoa, nukleoak eta NVIDIA GPUa.
2. Sistemaren paketeak instalatzen ditu: Python, Apache, ffmpeg, MariaDB (MySQL aukeratzen baduzu eta ez badago) eta certbot (Let's Encrypt aukeratzen baduzu).
3. Sistemako `entrenamodelosml` erabiltzailea eta karpeta hauek sortzen ditu:
   - `/opt/entrenamodelosml`: programa eta haren Python ingurunea (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` eta HTTPS ziurtagiria.
   - `/var/lib/entrenamodelosml`: datuak (proiektuak, ereduak, kopiak eta erregistroak).
4. Programa Python ingurunean instalatzen du. Sareak eskatzen badituzu, TensorFlow ere instalatzen du CPUrako, edo GPUrako baldin badago.
5. `config.toml` idazten du zerbitzarirako gomendatutako **baliabide-profilarekin**. Adibidez, 16 GB eta 4 nukleok «ertaina» profila ematen dute: 2 langile, 200 epoka gehienez eta 500 MB proiektu bakoitzeko.
6. Datu-basea eta administratzailea sortzen ditu, eta aurrez entrenatutako sareak deskargatzen ditu (MobileNet eta YAMNet).
7. systemd zerbitzuak eta HTTPS duen Apache gunea sortzen ditu. Apachek weba zerbitzatzen du eta `/api/` Python zerbitzariari pasatzen dio, `127.0.0.1:8000` helbidean (edo hurrengo ataka librean). Lehendik dauden Apache guneak ez dira ukitzen.

Aukerak (ingurune-aldagai gisa ere bai, `EMML_*`):

| Aukera | Zer egiten duen |
|---|---|
| `--si` | Ez galdetu: adierazitakoa erabiltzen du eta, zerbait falta bada, gomendatutakoa |
| `--bd sqlite\|mysql` | Datu-basea. Lehenespenez, MySQL dagoeneko MySQL edo MariaDB zerbitzari bat badago; bestela, SQLite |
| `--dominio NOMBRE` | Gelatik sartzeko erabiltzen den izena. Lehenespenez, ordenagailuaren izena |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (lehenetsia) ikastetxeko sarerako da: nabigatzaileak lehen aldian onartzeko eskatzen du. `letsencrypt` aukerak domeinu publiko bat eta 80 eta 443 atakak irekita behar ditu (`--correo` aukerarekin) |
| `--certificado`, `--clave-certificado` | Zerbitzariak dagoeneko duen ziurtagiri bat erabiltzen du (bi fitxategien bide osoa) |
| `--puerto-web N` | Webaren ataka. Lehenespenez, 443 (80 HTTPSrik gabe) |
| `--puerto-interno N` | Apacheren eta plataformaren arteko barne-ataka. Lehenespenez, 8000 edo hurrengo librea |
| `--redes si\|no` | TensorFlow instalatzen du neurona-sareetarako. 8 GB RAM edo gehiagorekin gomendatua |
| `--gpu auto\|si\|no` | NVIDIA GPUa erabiltzen du baldin badago |
| `--admin USUARIO` | Lehen administratzailea. Pasahitza `EMML_CLAVE_ADMIN` aldagaitik hartzen da; ez badago, galdetu egiten da (edo sortu, `--si` aukerarekin) |
| `--sin-pesos` | Ez ditu aurrez entrenatutako sareak deskargatzen (erabiltzen diren lehen aldian deskargatzen dira) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | MySQLren datuak. Zerbitzaria `localhost` bada, instalatzaileak datu-basea eta erabiltzailea sortzen ditu |
| `--mysql-existente` | Dagoeneko sortuta dauden datu-base bat eta erabiltzaile bat erabiltzen ditu, MySQLren root behar izan gabe |
| `--mysql-prefijo TEXTO` | Testu hori jartzen du taula bakoitzaren izenaren aurretik, datu-basea partekatzeko (adibidez, `ml_`) |

Instalatzailea berriro exekuta daiteke: `config.toml`, datuak eta datu-basea gordetzen ditu. Haren erregistroa `/var/log/entrenamodelosml-instalacion.log` fitxategian geratzen da; root erabiltzaileak bakarrik irakur dezake, sortutako pasahitza eduki dezakeelako.

**Autosinatutako ziurtagiria:** `NOMBRE`, `localhost` eta zerbitzariaren IPetarako balio du, eta 10 urte irauten du. Oharra ager ez dadin, instalatu `/etc/entrenamodelosml/tls/certificado.pem` konfiantzazko ziurtagiri gisa gelako ordenagailuetan. Ikastetxearen ziurtagiria ere jar dezakezu bide horretan, bere gakoa `clave.pem` fitxategian dela.

## Eguneroko erabilera

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # entrenamenduak ikusi
sudo systemctl restart entrenamodelosml-trabajador     # panelean langileak aldatu ondoren
```

## Babeskopiak

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # sortu (plataforma martxan dela)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # sortu eta disko batera eraman
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Kopiak `/var/lib/entrenamodelosml/copias` karpetan gordetzen dira. Datu-basea eta fitxategi guztiak dituzte, eta SQLite eta MySQLrako balio dute.
- **Berrezartzeak orain dagoena ezabatzen du:** baieztapena eskatzen du, zerbitzuak gelditzen ditu eta berriro abiarazten ditu.
- Eguneroko kopia automatikoa panelean aktibatzen da (Administrazioa → Kopiak).

## Eguneratu

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

`git pull` komandoak «You are not currently on a branch» erantzuten badu, kodea bertsio jakin batean dago. Aukeratu berria bere etiketaren bidez, adibidez `git fetch --tags && git checkout v2.1.2`, eta exekutatu gero `actualizar.sh`.

Hau egiten du, ordenan:

1. segurtasun-kopia bat (`--sin-copia` saltatzeko);
2. zerbitzuak gelditzen ditu eta programa berria kopiatzen du;
3. Python mendekotasunak (TensorFlow mantentzen du bazegoen) eta datu-basearen eskema eguneratzen ditu;
4. berriro abiarazten du.

Ez du ukitzen `config.toml`, datuak ez Apache gunea. Zerbaitek huts egiten badu, zerbitzuak berriro abiarazten ditu.

## Desinstalatu

```bash
sudo ./instalacion/desinstalar.sh             # programa, zerbitzuak eta gunea kentzen ditu; datuak eta konfigurazioa gordetzen ditu
sudo ./instalacion/desinstalar.sh --purgar    # gainera, datuak, kopiak, konfigurazioa, datu-basearen taulak eta erabiltzailea EZABATZEN ditu
```

`--purgar` gabe, `instalar.sh` berriro exekutatzeak plataforma bere datu guztiekin berreskuratzen du.

## SQLitetik MySQLra geroago pasatzea

Administrazioa → Datu-basea atalean dena MySQLra kopiatzen da. Gero panelak erakusten duen lerroa `config.toml` fitxategian jartzen da eta zerbitzuak berrabiarazten dira. Ikus [administracion.md](administration.md).

## Plataforma ikastetxetik kanpo irekitzea

Lehenik irakurri [Plataforma ikastetxetik kanpo irekitzea](installation.md#plataforma-ikastetxetik-kanpo-irekitzea-nat-eta-https). Gero, domeinu publikoak bideratzailea seinalatzen duela eta 80 eta 443 atakak zerbitzarira birbideratuta:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

Instalatzaileak ziurtagiria certbot-ekin eskatzen du eta Apache HTTPSrako birbideratzearekin uzten du. Ziurtagiria bere kabuz berritzen da `certbot.timer` tenporizadorearekin; hau erabiliz egiazta dezakezu: `sudo certbot renew --dry-run`.

Plataforma dagoeneko autosinatutako ziurtagiriarekin instalatuta bazegoen, instalatzailea berriro exekuta dezakezu aukera horiekin: datuak eta konfigurazioa gordetzen ditu.

### IP helbide batzuk bakarrik baimentzea

Plataforma ikastetxetik bakarrik erabiltzen bada, edo ikastetxetik eta beste leku ezagun batetik, Interneteko gainerakoei itxi dakieke. `/etc/apache2/sites-available/entrenamodelosml.conf` fitxategian, `DocumentRoot` duen `<VirtualHost>` barruan, gehitu `</VirtualHost>` aurretik:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Aldatu helbideak ikastetxeko sarearekin eta sartzen utzi nahi dituzun IP publikoekin, eta aplikatu aldaketa:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Beste edozein helbidetatik, Apachek «Forbidden» (403) erantzuten du. `actualizar.sh` scriptak ez du fitxategi hau ukitzen, baina `instalar.sh` scriptak berriro idazten du: berriro exekutatzen baduzu, errepikatu aldaketa.

## Ohiko arazoak

| Zer gertatzen den | Zer egin |
| --- | --- |
| Nabigatzaileak ez du kamera ez mikrofonoa erabiltzen uzten | Sartu `https://` bidez, ez `http://` bidez. Autosinatutako ziurtagiriarekin, onartu oharra lehen aldian edo instalatu `/etc/entrenamodelosml/tls/certificado.pem` konfiantzazko ziurtagiri gisa ordenagailuetan |
| «Plataformak oraindik ez du erantzuten» instalazioaren amaieran | `sudo journalctl -u entrenamodelosml-web -n 50`. 8000 ataka okupatuta dagoela badio, beste programa batek erabiltzen du: exekutatu berriro `instalar.sh` eta beste bat aukeratuko du (ikus [okupatutako atakak](installation-existing-server.md#3-kasua-okupatutako-atakak)) |
| Apachek «503 Service Unavailable» ematen du | Web-zerbitzua geldirik dago: `sudo systemctl restart entrenamodelosml-web` eta begiratu haren erregistroa |
| Entrenamendu bat «ilaran» geratzen da | `sudo systemctl status entrenamodelosml-trabajador`. Administrazio-panelak (*Zerbitzaria* fitxa) langileek seinalerik ematen duten erakusten du |
| Langileak panelean aldatu ditut eta ez da ezer aldatzen | `sudo systemctl restart entrenamodelosml-trabajador` |
| 413 errorea .zip handi bat inportatzean | Apacheren muga 1 GB da (`LimitRequestBody` gunean). Plataformak, gainera, proiektuaren kuota aplikatzen du |
| pip-ek huts egiten du `CERTIFICATE_VERIFY_FAILED` mezuarekin | Ikastetxeko sareak HTTPS ikuskatzen du. Kopiatu haren ziurtagiria `/usr/local/share/ca-certificates/` karpetara, exekutatu `sudo update-ca-certificates` eta errepikatu honekin: `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` programak ez du ziurtagiria lortzen | Domeinuak ikastetxeko IP publikora seinalatu behar du eta bideratzaileak 80 ataka zerbitzarira pasatu behar du. Egiaztatu ikastetxetik kanpo (adibidez, mugikorreko datuekin) `http://ml.micentro.es` iristen dela |
| Ez dago lekurik diskoan | Datuak `/var/lib/entrenamodelosml` karpetan daude. Berrikusi kopia zaharrak (`copias/`) eta proiektuen iraungitzea panelean |
| Administratzailearen pasahitza ahaztu dut | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` komandoak beste administratzaile bat sortzen du; harekin lehenengoaren pasahitza alda dezakezu |

Erregistroak:

- Plataformak systemd egunkarian (`journalctl -u entrenamodelosml-web` eta `-u entrenamodelosml-trabajador`) eta `/var/lib/entrenamodelosml/registros/entrenamodelosml.log` fitxategian idazten du. Erabiltzaileen jarduera aparte doa, `registros/auditoria-AAAA-MM.log` fitxategian (ikus [Auditoretza](administration.md#auditoretza)).
- Instalazioa `/var/log/entrenamodelosml-instalacion.log` fitxategian geratzen da.
- Apachek `/var/log/apache2/entrenamodelosml-*.log` fitxategietan idazten du.
