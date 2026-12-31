# Instalación de EntrenaModelosML

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../instalacion.md), vale o orixinal.

Hai dúas formas de instalar a plataforma no servidor do centro. As dúas deixan o mesmo funcionando: a web con HTTPS, os traballadores que adestran os modelos e as copias de seguridade.

- **[Instalación clásica](installation-classic.md)**: Apache e systemd en Debian ou Ubuntu.
- **[Instalación con Docker](installation-docker.md)**: contedores con Caddy.

Se o servidor xa ten Apache con outras webs, MySQL sen acceso a root ou portos ocupados, le tamén **[Instalar nun servidor que xa está en uso](installation-existing-server.md)**.

Para coñecer a plataforma nun PC con Windows, sen servidor, está a [proba rápida en Windows](windows-trial.md). É só para probar: non serve para a aula.

| | Paquete clásico | Paquete Docker |
|---|---|---|
| Para quen | Un servidor Debian/Ubuntu, dedicado ou con outras webs | Un servidor que xa usa Docker, ou para probar |
| Servidor web | Apache con HTTPS | Caddy con HTTPS |
| Base de datos | SQLite ou MySQL/MariaDB local ou externa | SQLite ou MariaDB en contedor (ou MySQL externo) |
| Servizos | systemd: `entrenamodelosml-web` e `entrenamodelosml-trabajador` | contedores `api`, `trabajadores`, `caddy` e `mysql` |
| Tempo (probado) | 2 min (SQLite, sen redes) · 4 min (MySQL, con redes) | 4,5 min a imaxe + menos de 1 min o arranque |

Os tempos medíronse en Ubuntu 26.04 acabado de instalar, con 4 núcleos e boa conexión. Cunha conexión lenta conta sobre todo a descarga de TensorFlow (uns 600 MB).

## Requisitos

- Ubuntu 24.04 ou máis novo, ou Debian 12 ou máis novo. Está probado en Ubuntu 26.04 (Python 3.14).
- 4 GB de RAM como mínimo; recoméndanse 8 GB para as redes neuronais e 16 GB para 30 proxectos na cola.
- 2 núcleos como mínimo (4 ou máis recomendados) e 10 GB libres no disco, máis os datos.
- Conexión a internet durante a instalación. Despois a plataforma funciona sen internet.
- Opcional: unha GPU NVIDIA co seu controlador (`nvidia-smi` debe funcionar).

**Por que fai falta HTTPS:** o navegador só deixa usar a cámara e o micrófono en páxinas HTTPS (ou en `localhost`). Sen HTTPS o alumnado non pode gravar audio nin facer fotos desde o navegador.

## Abrir a plataforma fóra do centro (NAT e HTTPS)

O normal é usar a plataforma só dentro da rede do centro, e así vén instalada. Se o alumnado ten que entrar desde a casa, o servidor ten que ser accesible desde internet. Case sempre está detrás do router do centro (NAT), así que fan falta tres cousas.

### 1. Un nome público

O servidor necesita un dominio que apunte á IP pública do centro, por exemplo `ml.micentro.es`.

- Se o centro ten dominio propio, pídelle ao responsable que cree un rexistro `A` coa IP pública.
- Se a IP pública cambia, usa un servizo de DNS dinámico que o router saiba actualizar.
- Podes ver a IP pública entrando desde o servidor en calquera páxina de «cal é a miña IP».

### 2. Redirixir os portos no router

No router (ou na devasa do centro), redirixe os portos **TCP 80 e 443** da IP pública á IP local do servidor, por exemplo `192.168.1.50`. O 80 fai falta para obter e renovar o certificado de Let's Encrypt, e para levar a HTTPS a quen entre por `http://`.

- Dálle ao servidor unha IP local fixa (ou unha reserva no DHCP), para que a redirección non rompa.
- **CGNAT:** se o provedor comparte a IP pública entre varios clientes, non se poden abrir portos. Hai que pedirlle unha IP pública ou usar un túnel (por exemplo, Cloudflare Tunnel ou Tailscale Funnel), que publica o servidor sen abrir portos.
- **Dentro do centro:** algúns routers non deixan entrar á súa propia IP pública desde dentro (*NAT loopback* ou *hairpin*). Se `https://ml.micentro.es` funciona desde a casa pero non desde a aula, crea no DNS do centro unha entrada que leve ese nome á IP local do servidor. Para probar, serve tamén unha liña en `/etc/hosts` dun equipo.

### 3. Un certificado de verdade

Co nome e os portos listos, pide un certificado de Let's Encrypt. É gratuíto e renóvase só:

- Paquete clásico: `--https letsencrypt` (ver [instalacion-clasica.md](installation-classic.md#abrir-a-plataforma-fóra-do-centro)).
- Docker: `EMML_TLS=o-teu-correo` (ver [instalacion-docker.md](installation-docker.md#abrir-a-plataforma-fóra-do-centro)).

Cun certificado autoasinado, cada navegador de fóra tería que aceptar un aviso, e algúns móbiles non deixan usar a cámara.

### Antes de abrila: seguridade

- Usa contrasinais longos para as contas de docente e de administración. O límite de intentos (`[seguridad]` en `config.toml`) frea a quen probe contrasinais.
- Desactiva que o alumnado cree proxectos co código do grupo se non o ides usar: `alta_alumnado = false` en `[general]`.
- Abre só os portos 80 e 443. Na instalación clásica, con `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Non abras nunca o 8000, nin o 3306 de MySQL.
- Mantén o sistema e a plataforma ao día (`sudo apt upgrade` e `actualizar.sh`, ou `docker compose up -d --build`).
- Activa a copia diaria no panel e garda copias fóra do servidor (`copia.sh exportar`).
- Revisa de cando en vez os accesos errados que mostra o panel do administrador.
- Lembra o RXPD: as fotos e as voces do alumnado son datos persoais. Configura a caducidade dos proxectos no panel.

## Problemas frecuentes

Cada manual ten a súa táboa de problemas: [clásica](installation-classic.md#problemas-frecuentes) e [Docker](installation-docker.md#problemas-frecuentes). Os máis habituais nas dúas:

- **O navegador non deixa usar a cámara ou o micrófono:** entra por `https://`, non por `http://`.
- **«A plataforma aínda non responde»:** mira `journalctl -u entrenamodelosml-web` (clásico) ou `docker compose logs api` (Docker).
- **Un adestramento queda «na cola»:** comproba que o servizo de traballadores está en marcha.
- **Erro 413 ao importar un .zip grande:** o límite de Apache e de Caddy é 1 GB; a plataforma aplica ademais a cota do proxecto.
- **pip falla con `CERTIFICATE_VERIFY_FAILED`:** a rede inspecciona HTTPS. Instala o certificado do centro no sistema (`/usr/local/share/ca-certificates/` e `update-ca-certificates`) e exporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` antes de instalar.

## Probas da fase 8

Todas as probas se fixeron en Ubuntu 26.04 acabado de instalar, en contedores. No paquete clásico usouse un substituto de `systemctl`, porque o equipo de probas non pode arrancar systemd dentro dun contedor.

| Proba | Resultado |
|---|---|
| Clásico, SQLite, sen redes, 16 GB | Instalado en 2 min. Probados `copia.sh` (crear, listar, exportar e restaurar), `actualizar.sh`, `desinstalar.sh`, reinstalación cos datos e `--purgar` |
| Clásico, MySQL (MariaDB 11.8 instalada polo script), con redes, 16 GB | Instalado en 4 min. Percorrido completo no navegador |
| Docker, SQLite, límite de 8 GB | Imaxe en 4,5 min e arranque en 13 s. O perfil detecta 8 GB. Percorrido completo, copia e persistencia tras `down`/`up` |
| Docker, MariaDB, 16 GB | Arranque en 21 s. Percorrido completo e copia |

O percorrido completo é `tests/e2e/recorrido_fase8.mjs` e vai sempre por HTTPS:

1. Entra o administrador creado polo instalador.
2. Crea un proxecto de imaxes e importa 180 fotos de flores.
3. O alumnado entra no proxecto.
4. Adéstrase un modelo con MobileNet, en 35 a 45 s.
5. Próbase cunha foto dun xirasol: sae «girasol 100 %».

A consola do navegador non mostra erros.

A variante GPU non se probou: o equipo de probas non ten GPU.
