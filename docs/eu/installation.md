# EntrenaModelosML instalatzea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../instalacion.md) bat ez badator, jatorrizkoa da baliozkoa.

Bi modu daude plataforma ikastetxeko zerbitzarian instalatzeko. Biek gauza bera uzten dute martxan: weba HTTPSrekin, ereduak entrenatzen dituzten langileak eta segurtasun-kopiak.

- **[Instalazio klasikoa](installation-classic.md)**: Apache eta systemd Debian edo Ubuntun.
- **[Docker bidezko instalazioa](installation-docker.md)**: edukiontziak Caddyrekin.

Zerbitzariak dagoeneko Apache badu beste web batzuekin, MySQL root sarbiderik gabe edo atakak okupatuta, irakurri hau ere: **[Dagoeneko erabiltzen den zerbitzari batean instalatzea](installation-existing-server.md)**.

Plataforma Windows duen PC batean, zerbitzaririk gabe, ezagutzeko, [Windowseko proba azkarra](windows-trial.md) dago. Probatzeko bakarrik da: ez du gelarako balio.

| | Pakete klasikoa | Docker paketea |
|---|---|---|
| Norentzat | Debian/Ubuntu zerbitzari bat, honetarako bakarrik edo beste web batzuekin | Dagoeneko Docker erabiltzen duen zerbitzari bat, edo probatzeko |
| Web-zerbitzaria | Apache HTTPSrekin | Caddy HTTPSrekin |
| Datu-basea | SQLite edo MySQL/MariaDB lokala edo kanpokoa | SQLite edo MariaDB edukiontzian (edo kanpoko MySQL) |
| Zerbitzuak | systemd: `entrenamodelosml-web` eta `entrenamodelosml-trabajador` | edukiontziak: `api`, `trabajadores`, `caddy` eta `mysql` |
| Denbora (probatuta) | 2 min (SQLite, sarerik gabe) · 4 min (MySQL, sareekin) | 4,5 min irudia + minutu 1 baino gutxiago abiaraztea |

Denborak instalatu berri zegoen Ubuntu 26.04 batean neurtu ziren, 4 nukleorekin eta konexio onarekin. Konexio geldo batekin TensorFlow deskargatzeak (600 MB inguru) du garrantzi gehien.

## Eskakizunak

- Ubuntu 24.04 edo berriagoa, edo Debian 12 edo berriagoa. Ubuntu 26.04 bertsioan probatuta dago (Python 3.14).
- 4 GB RAM gutxienez; 8 GB gomendatzen dira neurona-sareetarako eta 16 GB ilaran dauden 30 proiekturako.
- 2 nukleo gutxienez (4 edo gehiago gomendatuta) eta 10 GB libre diskoan, datuez gain.
- Interneteko konexioa instalazioan. Gero plataformak internetik gabe funtzionatzen du.
- Aukeran: NVIDIA GPU bat bere kontrolatzailearekin (`nvidia-smi` komandoak funtzionatu behar du).

**Zergatik behar den HTTPS:** nabigatzaileak HTTPS orrietan (edo `localhost` helbidean) bakarrik uzten du kamera eta mikrofonoa erabiltzen. HTTPSrik gabe ikasleek ezin dute nabigatzailetik audiorik grabatu ez argazkirik atera.

## Plataforma ikastetxetik kanpo irekitzea (NAT eta HTTPS)

Normalena plataforma ikastetxeko sarearen barruan bakarrik erabiltzea da, eta horrela dator instalatuta. Ikasleek etxetik sartu behar badute, zerbitzariak internetetik eskuragarri egon behar du. Ia beti ikastetxeko bideratzailearen atzean dago (NAT), beraz hiru gauza behar dira.

### 1. Izen publiko bat

Zerbitzariak ikastetxeko IP publikora seinalatzen duen domeinu bat behar du, adibidez `ml.micentro.es`.

- Ikastetxeak domeinu propioa badu, eskatu arduradunari `A` erregistro bat sortzeko IP publikoarekin.
- IP publikoa aldatzen bada, erabili bideratzaileak eguneratzen dakien DNS dinamikoko zerbitzu bat.
- IP publikoa ikusteko, sartu zerbitzaritik «zein da nire IPa» moduko edozein orritan.

### 2. Atakak bideratzailean birbideratzea

Bideratzailean (edo ikastetxeko suebakian), birbideratu IP publikoaren **TCP 80 eta 443** atakak zerbitzariaren IP lokalera, adibidez `192.168.1.50`. 80a Let's Encrypt-en ziurtagiria lortzeko eta berritzeko behar da, eta `http://` bidez sartzen dena HTTPSra eramateko.

- Eman zerbitzariari IP lokal finko bat (edo erreserba bat DHCPan), birbideratzea hauts ez dadin.
- **CGNAT:** hornitzaileak IP publikoa hainbat bezeroren artean partekatzen badu, ezin da atakarik ireki. IP publiko bat eskatu behar zaio edo tunel bat erabili (adibidez, Cloudflare Tunnel edo Tailscale Funnel), zerbitzaria atakarik ireki gabe argitaratzen duena.
- **Ikastetxearen barruan:** bideratzaile batzuek ez dute beren IP publikora barrutik sartzen uzten (*NAT loopback* edo *hairpin*). `https://ml.micentro.es` etxetik badabil baina gelatik ez, sortu ikastetxeko DNSan izen hori zerbitzariaren IP lokalera eramaten duen sarrera bat. Probatzeko, ordenagailu bateko `/etc/hosts` fitxategiko lerro batek ere balio du.

### 3. Benetako ziurtagiri bat

Izena eta atakak prest daudela, eskatu ziurtagiri bat Let's Encrypt-i. Doakoa da eta bere kabuz berritzen da:

- Pakete klasikoa: `--https letsencrypt` (ikus [instalacion-clasica.md](installation-classic.md#plataforma-ikastetxetik-kanpo-irekitzea)).
- Docker: `EMML_TLS=zure-eposta` (ikus [instalacion-docker.md](installation-docker.md#plataforma-ikastetxetik-kanpo-irekitzea)).

Autosinatutako ziurtagiri batekin, kanpoko nabigatzaile bakoitzak ohar bat onartu beharko luke, eta mugikor batzuek ez dute kamera erabiltzen uzten.

### Ireki aurretik: segurtasuna

- Erabili pasahitz luzeak irakasleen eta administrazioaren kontuetarako. Saiakeren mugak (`[seguridad]` atala, `config.toml` fitxategian) pasahitzak probatzen dituena geldiarazten du.
- Desaktibatu ikasleek talde-kodearekin proiektuak sortzea erabiliko ez baduzue: `alta_alumnado = false`, `[general]` atalean.
- Ireki 80 eta 443 atakak bakarrik. Instalazio klasikoan, `ufw` erabiliz: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Ez ireki inoiz 8000 ataka, ezta MySQLren 3306 ere.
- Eduki sistema eta plataforma egunean (`sudo apt upgrade` eta `actualizar.sh`, edo `docker compose up -d --build`).
- Aktibatu eguneroko kopia panelean eta gorde kopiak zerbitzaritik kanpo (`copia.sh exportar`).
- Berrikusi noizean behin administratzailearen panelak erakusten dituen huts egindako sarbideak.
- Gogoratu DBEO: ikasleen argazkiak eta ahotsak datu pertsonalak dira. Konfiguratu proiektuen iraungitzea panelean.

## Ohiko arazoak

Eskuliburu bakoitzak bere arazo-taula du: [klasikoa](installation-classic.md#ohiko-arazoak) eta [Docker](installation-docker.md#ohiko-arazoak). Bietan ohikoenak:

- **Nabigatzaileak ez du kamera edo mikrofonoa erabiltzen uzten:** sartu `https://` bidez, ez `http://` bidez.
- **«Plataformak oraindik ez du erantzuten»:** begiratu `journalctl -u entrenamodelosml-web` (klasikoa) edo `docker compose logs api` (Docker).
- **Entrenamendu bat «ilaran» geratzen da:** egiaztatu langileen zerbitzua martxan dagoela.
- **413 errorea .zip handi bat inportatzean:** Apacheren eta Caddyren muga 1 GB da; plataformak, gainera, proiektuaren kuota aplikatzen du.
- **pip-ek huts egiten du `CERTIFICATE_VERIFY_FAILED` mezuarekin:** sareak HTTPS ikuskatzen du. Instalatu ikastetxearen ziurtagiria sisteman (`/usr/local/share/ca-certificates/` eta `update-ca-certificates`) eta esportatu `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` instalatu aurretik.

## 8. faseko probak

Proba guztiak instalatu berri zegoen Ubuntu 26.04 batean egin ziren, edukiontzietan. Pakete klasikoan `systemctl`-en ordezko bat erabili zen, proba-ekipoak ezin duelako systemd edukiontzi baten barruan abiarazi.

| Proba | Emaitza |
|---|---|
| Klasikoa, SQLite, sarerik gabe, 16 GB | 2 minututan instalatuta. Probatuta: `copia.sh` (sortu, zerrendatu, esportatu eta berrezarri), `actualizar.sh`, `desinstalar.sh`, datuekin berrinstalatzea eta `--purgar` |
| Klasikoa, MySQL (scriptak instalatutako MariaDB 11.8), sareekin, 16 GB | 4 minututan instalatuta. Ibilbide osoa nabigatzailean |
| Docker, SQLite, 8 GB-ko muga | Irudia 4,5 minututan eta abiaraztea 13 segundotan. Profilak 8 GB detektatzen ditu. Ibilbide osoa, kopia eta datuak gordetzea `down`/`up` ondoren |
| Docker, MariaDB, 16 GB | Abiaraztea 21 segundotan. Ibilbide osoa eta kopia |

Ibilbide osoa `tests/e2e/recorrido_fase8.mjs` da eta beti HTTPS bidez doa:

1. Instalatzaileak sortutako administratzailea sartzen da.
2. Irudien proiektu bat sortzen du eta loreen 180 argazki inportatzen ditu.
3. Ikasleak proiektuan sartzen dira.
4. Eredu bat entrenatzen da MobileNet-ekin, 35-45 segundotan.
5. Ekilore baten argazkiarekin probatzen da: «girasol 100 %» ateratzen da.

Nabigatzailearen kontsolak ez du errorerik erakusten.

GPU aldaera ez da probatu: proba-ekipoak ez du GPUrik.
