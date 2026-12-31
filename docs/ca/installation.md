# Instal·lació d'EntrenaModelosML

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../instalacion.md), val l'original.

Hi ha dues maneres d'instal·lar la plataforma al servidor del centre. Totes dues deixen el mateix en funcionament: el web amb HTTPS, els treballadors que entrenen els models i les còpies de seguretat.

- **[Instal·lació clàssica](installation-classic.md)**: Apache i systemd en Debian o Ubuntu.
- **[Instal·lació amb Docker](installation-docker.md)**: contenidors amb Caddy.

Si el servidor ja té Apache amb altres webs, MySQL sense accés a root o ports ocupats, llegeix també **[Instal·lar en un servidor que ja està en ús](installation-existing-server.md)**.

Per conèixer la plataforma en un PC amb Windows, sense servidor, hi ha la [prova ràpida en Windows](windows-trial.md). És només per provar: no serveix per a l'aula.

| | Paquet clàssic | Paquet Docker |
|---|---|---|
| Per a qui | Un servidor Debian/Ubuntu, dedicat o amb altres webs | Un servidor que ja fa servir Docker, o per provar |
| Servidor web | Apache amb HTTPS | Caddy amb HTTPS |
| Base de dades | SQLite o MySQL/MariaDB local o externa | SQLite o MariaDB en contenidor (o MySQL extern) |
| Serveis | systemd: `entrenamodelosml-web` i `entrenamodelosml-trabajador` | contenidors `api`, `trabajadores`, `caddy` i `mysql` |
| Temps (provat) | 2 min (SQLite, sense xarxes) · 4 min (MySQL, amb xarxes) | 4,5 min la imatge + menys d'1 min l'arrencada |

Els temps es van mesurar en Ubuntu 26.04 acabat d'instal·lar, amb 4 nuclis i bona connexió. Amb una connexió lenta compta sobretot la baixada de TensorFlow (uns 600 MB).

## Requisits

- Ubuntu 24.04 o més nou, o Debian 12 o més nou. Està provat en Ubuntu 26.04 (Python 3.14).
- 4 GB de RAM com a mínim; es recomanen 8 GB per a les xarxes neuronals i 16 GB per a 30 projectes en cua.
- 2 nuclis com a mínim (4 o més recomanats) i 10 GB lliures al disc, més les dades.
- Connexió a internet durant la instal·lació. Després la plataforma funciona sense internet.
- Opcional: una GPU NVIDIA amb el seu controlador (`nvidia-smi` ha de funcionar).

**Per què cal HTTPS:** el navegador només deixa fer servir la càmera i el micròfon en pàgines HTTPS (o a `localhost`). Sense HTTPS l'alumnat no pot gravar àudio ni fer fotos des del navegador.

## Obrir la plataforma fora del centre (NAT i HTTPS)

El més normal és fer servir la plataforma només dins de la xarxa del centre, i així ve instal·lada. Si l'alumnat ha d'entrar des de casa, el servidor ha de ser accessible des d'internet. Gairebé sempre és darrere de l'encaminador del centre (NAT), així que calen tres coses.

### 1. Un nom públic

El servidor necessita un domini que apunti a la IP pública del centre, per exemple `ml.micentro.es`.

- Si el centre té domini propi, demana al responsable que creï un registre `A` amb la IP pública.
- Si la IP pública canvia, fes servir un servei de DNS dinàmic que l'encaminador sàpiga actualitzar.
- Pots veure la IP pública entrant des del servidor a qualsevol pàgina de «quina és la meva IP».

### 2. Redirigir els ports a l'encaminador

A l'encaminador (o al tallafoc del centre), redirigeix els ports **TCP 80 i 443** de la IP pública a la IP local del servidor, per exemple `192.168.1.50`. El 80 cal per obtenir i renovar el certificat de Let's Encrypt, i per portar a HTTPS qui entri per `http://`.

- Dona al servidor una IP local fixa (o una reserva al DHCP), perquè la redirecció no es trenqui.
- **CGNAT:** si el proveïdor comparteix la IP pública entre diversos clients, no es poden obrir ports. Cal demanar-li una IP pública o fer servir un túnel (per exemple, Cloudflare Tunnel o Tailscale Funnel), que publica el servidor sense obrir ports.
- **Dins del centre:** alguns encaminadors no deixen entrar a la seva pròpia IP pública des de dins (*NAT loopback* o *hairpin*). Si `https://ml.micentro.es` funciona des de casa però no des de l'aula, crea al DNS del centre una entrada que porti aquest nom a la IP local del servidor. Per provar, serveix també una línia a `/etc/hosts` d'un equip.

### 3. Un certificat de debò

Amb el nom i els ports a punt, demana un certificat de Let's Encrypt. És gratuït i es renova sol:

- Paquet clàssic: `--https letsencrypt` (vegeu [instalacion-clasica.md](installation-classic.md#obrir-la-plataforma-fora-del-centre)).
- Docker: `EMML_TLS=el-teu-correu` (vegeu [instalacion-docker.md](installation-docker.md#obrir-la-plataforma-fora-del-centre)).

Amb un certificat autosignat, cada navegador de fora hauria d'acceptar un avís, i alguns mòbils no deixen fer servir la càmera.

### Abans d'obrir-la: seguretat

- Fes servir contrasenyes llargues per als comptes de docent i d'administració. El límit d'intents (`[seguridad]` a `config.toml`) frena qui provi contrasenyes.
- Desactiva que l'alumnat creï projectes amb el codi del grup si no ho fareu servir: `alta_alumnado = false` a `[general]`.
- Obre només els ports 80 i 443. A la instal·lació clàssica, amb `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. No obris mai el 8000, ni el 3306 de MySQL.
- Mantén el sistema i la plataforma al dia (`sudo apt upgrade` i `actualizar.sh`, o `docker compose up -d --build`).
- Activa la còpia diària al tauler i guarda còpies fora del servidor (`copia.sh exportar`).
- Revisa de tant en tant els accessos fallits que mostra el tauler de l'administrador.
- Recorda l'RGPD: les fotos i les veus de l'alumnat són dades personals. Configura la caducitat dels projectes al tauler.

## Problemes freqüents

Cada manual té la seva taula de problemes: [clàssica](installation-classic.md#problemes-freqüents) i [Docker](installation-docker.md#problemes-freqüents). Els més habituals en totes dues:

- **El navegador no deixa fer servir la càmera o el micròfon:** entra per `https://`, no per `http://`.
- **«La plataforma encara no respon»:** mira `journalctl -u entrenamodelosml-web` (clàssic) o `docker compose logs api` (Docker).
- **Un entrenament es queda «en cua»:** comprova que el servei de treballadors està en marxa.
- **Error 413 en importar un .zip gran:** el límit d'Apache i de Caddy és 1 GB; la plataforma aplica a més la quota del projecte.
- **pip falla amb `CERTIFICATE_VERIFY_FAILED`:** la xarxa inspecciona HTTPS. Instal·la el certificat del centre al sistema (`/usr/local/share/ca-certificates/` i `update-ca-certificates`) i exporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` abans d'instal·lar.

## Proves de la fase 8

Totes les proves es van fer en Ubuntu 26.04 acabat d'instal·lar, en contenidors. Al paquet clàssic es va fer servir un substitut de `systemctl`, perquè l'equip de proves no pot arrencar systemd dins d'un contenidor.

| Prova | Resultat |
|---|---|
| Clàssic, SQLite, sense xarxes, 16 GB | Instal·lat en 2 min. Provats `copia.sh` (crear, llistar, exportar i restaurar), `actualizar.sh`, `desinstalar.sh`, reinstal·lació amb les dades i `--purgar` |
| Clàssic, MySQL (MariaDB 11.8 instal·lada per l'script), amb xarxes, 16 GB | Instal·lat en 4 min. Recorregut complet al navegador |
| Docker, SQLite, límit de 8 GB | Imatge en 4,5 min i arrencada en 13 s. El perfil detecta 8 GB. Recorregut complet, còpia i persistència després de `down`/`up` |
| Docker, MariaDB, 16 GB | Arrencada en 21 s. Recorregut complet i còpia |

El recorregut complet és `tests/e2e/recorrido_fase8.mjs` i va sempre per HTTPS:

1. Entra l'administrador creat per l'instal·lador.
2. Crea un projecte d'imatges i importa 180 fotos de flors.
3. L'alumnat entra al projecte.
4. S'entrena un model amb MobileNet, en 35 a 45 s.
5. Es prova amb una foto d'un gira-sol: surt «girasol 100 %».

La consola del navegador no mostra errors.

La variant GPU no s'ha provat: l'equip de proves no té GPU.
