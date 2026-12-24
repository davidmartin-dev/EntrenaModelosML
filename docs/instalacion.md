# Instalación de EntrenaModelosML

Hay dos formas de instalar la plataforma en el servidor del centro. Las dos dejan lo mismo funcionando: la web con HTTPS, los trabajadores que entrenan los modelos y las copias de seguridad.

- **[Instalación clásica](instalacion-clasica.md)**: Apache y systemd en Debian o Ubuntu.
- **[Instalación con Docker](instalacion-docker.md)**: contenedores con Caddy.

Si el servidor ya tiene Apache con otras webs, MySQL sin acceso a root o puertos ocupados, lee también **[Instalar en un servidor que ya está en uso](instalacion-servidor-existente.md)**.

Para conocer la plataforma en un PC con Windows, sin servidor, está la [prueba rápida en Windows](prueba-windows.md). Es solo para probar: no sirve para el aula.

| | Paquete clásico | Paquete Docker |
|---|---|---|
| Para quién | Un servidor Debian/Ubuntu, dedicado o con otras webs | Un servidor que ya usa Docker, o para probar |
| Servidor web | Apache con HTTPS | Caddy con HTTPS |
| Base de datos | SQLite o MySQL/MariaDB local o externa | SQLite o MariaDB en contenedor (o MySQL externo) |
| Servicios | systemd: `entrenamodelosml-web` y `entrenamodelosml-trabajador` | contenedores `api`, `trabajadores`, `caddy` y `mysql` |
| Tiempo (probado) | 2 min (SQLite, sin redes) · 4 min (MySQL, con redes) | 4,5 min la imagen + menos de 1 min el arranque |

Los tiempos se midieron en Ubuntu 26.04 recién instalado, con 4 núcleos y buena conexión. Con una conexión lenta cuenta sobre todo la descarga de TensorFlow (unos 600 MB).

## Requisitos

- Ubuntu 24.04 o más nuevo, o Debian 12 o más nuevo. Está probado en Ubuntu 26.04 (Python 3.14).
- 4 GB de RAM como mínimo; se recomiendan 8 GB para las redes neuronales y 16 GB para 30 proyectos encolados.
- 2 núcleos como mínimo (4 o más recomendados) y 10 GB libres en disco, más los datos.
- Conexión a internet durante la instalación. Después la plataforma funciona sin internet.
- Opcional: una GPU NVIDIA con su controlador (`nvidia-smi` debe funcionar).

**Por qué hace falta HTTPS:** el navegador solo deja usar la cámara y el micrófono en páginas HTTPS (o en `localhost`). Sin HTTPS el alumnado no puede grabar audio ni hacer fotos desde el navegador.

## Abrir la plataforma fuera del centro (NAT y HTTPS)

Lo normal es usar la plataforma solo dentro de la red del centro, y así viene instalada. Si el alumnado tiene que entrar desde casa, el servidor tiene que ser accesible desde internet. Casi siempre está detrás del router del centro (NAT), así que hacen falta tres cosas.

### 1. Un nombre público

El servidor necesita un dominio que apunte a la IP pública del centro, por ejemplo `ml.micentro.es`.

- Si el centro tiene dominio propio, pide al responsable que cree un registro `A` con la IP pública.
- Si la IP pública cambia, usa un servicio de DNS dinámico que el router sepa actualizar.
- Puedes ver la IP pública entrando desde el servidor a cualquier página de «cuál es mi IP».

### 2. Redirigir los puertos en el router

En el router (o en el cortafuegos del centro), redirige los puertos **TCP 80 y 443** de la IP pública a la IP local del servidor, por ejemplo `192.168.1.50`. El 80 hace falta para obtener y renovar el certificado de Let's Encrypt, y para llevar a HTTPS a quien entre por `http://`.

- Dale al servidor una IP local fija (o una reserva en el DHCP), para que la redirección no se rompa.
- **CGNAT:** si el proveedor comparte la IP pública entre varios clientes, no se pueden abrir puertos. Hay que pedirle una IP pública o usar un túnel (por ejemplo, Cloudflare Tunnel o Tailscale Funnel), que publica el servidor sin abrir puertos.
- **Dentro del centro:** algunos routers no dejan entrar a su propia IP pública desde dentro (*NAT loopback* o *hairpin*). Si `https://ml.micentro.es` funciona desde casa pero no desde el aula, crea en el DNS del centro una entrada que lleve ese nombre a la IP local del servidor. Para probar, sirve también una línea en `/etc/hosts` de un equipo.

### 3. Un certificado de verdad

Con el nombre y los puertos listos, pide un certificado de Let's Encrypt. Es gratuito y se renueva solo:

- Paquete clásico: `--https letsencrypt` (ver [instalacion-clasica.md](instalacion-clasica.md#abrir-la-plataforma-fuera-del-centro)).
- Docker: `EMML_TLS=tu-correo` (ver [instalacion-docker.md](instalacion-docker.md#abrir-la-plataforma-fuera-del-centro)).

Con un certificado autofirmado, cada navegador de fuera tendría que aceptar un aviso, y algunos móviles no dejan usar la cámara.

### Antes de abrirla: seguridad

- Usa contraseñas largas para las cuentas de docente y de administración. El límite de intentos (`[seguridad]` en `config.toml`) frena a quien pruebe contraseñas.
- Desactiva que el alumnado cree proyectos con el código del grupo si no lo vais a usar: `alta_alumnado = false` en `[general]`.
- Abre solo los puertos 80 y 443. En la instalación clásica, con `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. No abras nunca el 8000, ni el 3306 de MySQL.
- Mantén el sistema y la plataforma al día (`sudo apt upgrade` y `actualizar.sh`, o `docker compose up -d --build`).
- Activa la copia diaria en el panel y guarda copias fuera del servidor (`copia.sh exportar`).
- Revisa de vez en cuando los accesos fallidos que muestra el panel del administrador.
- Recuerda el RGPD: las fotos y las voces del alumnado son datos personales. Configura la caducidad de los proyectos en el panel.

## Problemas frecuentes

Cada manual tiene su tabla de problemas: [clásica](instalacion-clasica.md#problemas-frecuentes) y [Docker](instalacion-docker.md#problemas-frecuentes). Los más habituales en las dos:

- **El navegador no deja usar la cámara o el micrófono:** entra por `https://`, no por `http://`.
- **«La plataforma todavía no responde»:** mira `journalctl -u entrenamodelosml-web` (clásico) o `docker compose logs api` (Docker).
- **Un entrenamiento se queda «en cola»:** comprueba que el servicio de trabajadores está en marcha.
- **Error 413 al importar un .zip grande:** el límite de Apache y de Caddy es 1 GB; la plataforma aplica además la cuota del proyecto.
- **pip falla con `CERTIFICATE_VERIFY_FAILED`:** la red inspecciona HTTPS. Instala el certificado del centro en el sistema (`/usr/local/share/ca-certificates/` y `update-ca-certificates`) y exporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` antes de instalar.

## Pruebas de la fase 8

Todas las pruebas se hicieron en Ubuntu 26.04 recién instalado, en contenedores. En el paquete clásico se usó un sustituto de `systemctl`, porque el equipo de pruebas no puede arrancar systemd dentro de un contenedor.

| Prueba | Resultado |
|---|---|
| Clásico, SQLite, sin redes, 16 GB | Instalado en 2 min. Probados `copia.sh` (crear, listar, exportar y restaurar), `actualizar.sh`, `desinstalar.sh`, reinstalación con los datos y `--purgar` |
| Clásico, MySQL (MariaDB 11.8 instalada por el script), con redes, 16 GB | Instalado en 4 min. Recorrido completo en el navegador |
| Docker, SQLite, límite de 8 GB | Imagen en 4,5 min y arranque en 13 s. El perfil detecta 8 GB. Recorrido completo, copia y persistencia tras `down`/`up` |
| Docker, MariaDB, 16 GB | Arranque en 21 s. Recorrido completo y copia |

El recorrido completo es `tests/e2e/recorrido_fase8.mjs` y va siempre por HTTPS:

1. Entra el administrador creado por el instalador.
2. Crea un proyecto de imágenes e importa 180 fotos de flores.
3. El alumnado entra en el proyecto.
4. Se entrena un modelo con MobileNet, en 35 a 45 s.
5. Se prueba con una foto de un girasol: sale «girasol 100 %».

La consola del navegador no muestra errores.

La variante GPU no se ha probado: el equipo de pruebas no tiene GPU.
