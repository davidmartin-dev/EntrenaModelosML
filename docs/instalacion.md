# Instalación de EntrenaModelosML

Hay dos formas de instalar la plataforma en el servidor del centro. Las dos dejan lo mismo funcionando: la web con HTTPS, los trabajadores que entrenan los modelos y las copias de seguridad.

| | Paquete clásico | Paquete Docker |
|---|---|---|
| Para quién | Un servidor Debian/Ubuntu dedicado | Un servidor que ya usa Docker, o para probar |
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

---

## A. Paquete clásico (Apache + systemd)

### Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

El instalador pregunta lo necesario; cada pregunta trae un valor recomendado entre corchetes. Para no contestar nada:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Al terminar enseña la dirección de la web y la contraseña del administrador (si la ha generado). **Cámbiala al entrar.**

Lo que hace, paso a paso:

1. Comprueba el sistema: distribución, Python 3.11 o más nuevo, memoria, disco, núcleos y GPU NVIDIA.
2. Instala los paquetes del sistema: Python, Apache, ffmpeg, MariaDB (si eliges MySQL y no hay) y certbot (si eliges Let's Encrypt).
3. Crea el usuario de sistema `entrenamodelosml` y estas carpetas:
   - `/opt/entrenamodelosml`: el programa y su entorno de Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` y el certificado HTTPS.
   - `/var/lib/entrenamodelosml`: los datos (proyectos, modelos, copias y registros).
4. Instala el programa en el entorno de Python. Si pides las redes, instala también TensorFlow para CPU, o para GPU si la hay.
5. Escribe `config.toml` con el **perfil de recursos** recomendado para el servidor. Por ejemplo, 16 GB y 4 núcleos dan el perfil «medio»: 2 trabajadores, 200 épocas como máximo y 500 MB por proyecto.
6. Crea la base de datos y el administrador, y descarga las redes preentrenadas (MobileNet y YAMNet).
7. Crea los servicios systemd y el sitio de Apache con HTTPS. Apache sirve la web y pasa `/api/` al servidor de Python, en `127.0.0.1:8000`.

Opciones (también como variables de entorno `EMML_*`):

| Opción | Qué hace |
|---|---|
| `--si` | No preguntar: usa lo indicado y, si falta algo, lo recomendado |
| `--bd sqlite\|mysql` | Base de datos. Por defecto, MySQL si ya hay un servidor MySQL o MariaDB; si no, SQLite |
| `--dominio NOMBRE` | Nombre con el que se entra desde el aula. Por defecto, el nombre del equipo |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (por defecto) vale para la red del centro: el navegador pide aceptarlo la primera vez. `letsencrypt` necesita un dominio público y los puertos 80 y 443 abiertos (con `--correo`) |
| `--redes si\|no` | Instala TensorFlow para las redes neuronales. Recomendado con 8 GB de RAM o más |
| `--gpu auto\|si\|no` | Usa la GPU NVIDIA si la hay |
| `--admin USUARIO` | Primer administrador. La contraseña se toma de `EMML_CLAVE_ADMIN`; si no está, se pregunta (o se genera con `--si`) |
| `--sin-pesos` | No descarga las redes preentrenadas (se descargan la primera vez que se usan) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Datos de MySQL. Si el servidor es `localhost`, el instalador crea la base y el usuario |

El instalador se puede volver a ejecutar: conserva `config.toml`, los datos y la base de datos. Su registro queda en `/var/log/entrenamodelosml-instalacion.log`; solo lo puede leer root, porque puede llevar la contraseña generada.

**Certificado autofirmado:** vale para `NOMBRE`, `localhost` y las IP del servidor, y dura 10 años. Para que no salga el aviso, instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confianza en los equipos del aula. También puedes poner el certificado del centro en esa ruta, con su clave en `clave.pem`.

### Uso diario

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # ver los entrenamientos
sudo systemctl restart entrenamodelosml-trabajador     # tras cambiar los trabajadores en el panel
```

### Copias de seguridad

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # crear (con la plataforma en marcha)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # crear y llevarla a un disco
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Las copias se guardan en `/var/lib/entrenamodelosml/copias`. Llevan la base de datos y todos los archivos, y sirven para SQLite y MySQL.
- **Restaurar borra lo que haya ahora:** pide confirmación, para los servicios y los vuelve a arrancar.
- La copia diaria automática se activa en el panel (Administración → Copias).

### Actualizar

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Esto hace, en orden:

1. una copia de seguridad (`--sin-copia` para saltarla);
2. para los servicios y copia el programa nuevo;
3. actualiza las dependencias de Python (mantiene TensorFlow si estaba) y el esquema de la base de datos;
4. vuelve a arrancar.

No toca `config.toml`, los datos ni el sitio de Apache. Si algo falla, vuelve a arrancar los servicios.

### Desinstalar

```bash
sudo ./instalacion/desinstalar.sh             # quita programa, servicios y sitio; conserva datos y configuración
sudo ./instalacion/desinstalar.sh --purgar    # además BORRA datos, copias, configuración, base de datos y usuario
```

Sin `--purgar`, volver a ejecutar `instalar.sh` recupera la plataforma con todos sus datos.

### Pasar de SQLite a MySQL más adelante

En Administración → Base de datos se copia todo a MySQL. Después se pone en `config.toml` la línea que enseña el panel y se reinician los servicios. Ver [administracion.md](administracion.md).

---

## B. Paquete Docker (Caddy + contenedores)

Hace falta Docker con el complemento `compose` (Docker Engine 24 o más nuevo).

### Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # dominio, contraseña del administrador, trabajadores...
docker compose up -d --build               # con SQLite
```

Con MariaDB, pon en `.env` la línea `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4`, donde `CLAVE` es tu `EMML_MYSQL_CLAVE`, y arranca con:

```bash
docker compose --profile mysql up -d --build
```

Con GPU NVIDIA hace falta NVIDIA Container Toolkit. Pon `EMML_VARIANTE=gpu` en `.env` y arranca con:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

La web queda en `https://EMML_DOMINIO/`.

### Contenedores y volúmenes

| Contenedor | Qué hace |
|---|---|
| `api` | La web y la API (puerto 8000, solo dentro de la red de Docker). Al arrancar prepara la base de datos y crea el administrador de `.env` si no existe |
| `trabajadores` | La cola de entrenamiento: `EMML_TRABAJADORES` procesos |
| `caddy` | HTTPS en los puertos 80 y 443. Con `EMML_TLS=internal` usa su propio certificado (red local); con un correo, Let's Encrypt |
| `mysql` | MariaDB 11.8, solo con `--profile mysql` |

| Volumen | Contiene |
|---|---|
| `datos` | Proyectos, modelos, copias, SQLite y redes preentrenadas |
| `config` | `config.toml` (se crea la primera vez) |
| `caddy` | Certificados de Caddy |
| `mysql` | Base de datos de MariaDB |

Lo que va en `.env` manda sobre `config.toml`: la base de datos y los trabajadores. Los ajustes del panel mandan sobre los dos.

### Imágenes

La imagen se construye con `docker/Dockerfile`, a partir de Ubuntu 26.04. Hay tres variantes:

- `cpu`: con TensorFlow para CPU. Ocupa 1 GB comprimida y 4,4 GB en disco.
- `gpu`: con TensorFlow y CUDA.
- `basica`: sin redes neuronales, solo scikit-learn.

Las redes preentrenadas van dentro de la imagen, así que no hace falta internet para usarlas. Si la red del centro inspecciona HTTPS con su propio certificado, pásalo al construir:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

### Uso diario, copias y actualización

```bash
docker compose logs -f trabajadores                    # ver los entrenamientos
docker compose exec api entrenamodelosml copia crear   # copia en el volumen datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # sacar una copia del contenedor

git pull && docker compose up -d --build               # actualizar (el esquema se actualiza al arrancar)

# restaurar (borra lo actual)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Para desinstalar, `docker compose down` conserva los volúmenes. `docker compose down -v` borra también los volúmenes: **todos los datos**.

---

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

## Problemas frecuentes

- **El navegador no deja usar la cámara o el micrófono:** entra por `https://`, no por `http://`.
- **«La plataforma todavía no responde»:** mira `journalctl -u entrenamodelosml-web` (clásico) o `docker compose logs api` (Docker).
- **Un entrenamiento se queda «en cola»:** comprueba que el servicio de trabajadores está en marcha.
- **Error 413 al importar un .zip grande:** el límite de Apache y de Caddy es 1 GB; la plataforma aplica además la cuota del proyecto.
- **pip falla con `CERTIFICATE_VERIFY_FAILED`:** la red inspecciona HTTPS. Instala el certificado del centro en el sistema (`/usr/local/share/ca-certificates/` y `update-ca-certificates`) y exporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` antes de instalar.
