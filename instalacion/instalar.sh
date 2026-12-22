#!/usr/bin/env bash
# Instalación clásica de EntrenaModelosML en Debian 12+ o Ubuntu 24.04+ (probado en Ubuntu 26.04).
#
#   sudo ./instalacion/instalar.sh                 # pregunta lo necesario
#   sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula.local --admin admin
#
# Hace, en este orden:
#   1. comprueba el sistema (distribución, Python 3.11+, memoria, disco, núcleos y GPU NVIDIA);
#   2. instala los paquetes del sistema (Apache, ffmpeg, Python, MariaDB si se elige MySQL...);
#   3. crea el usuario de sistema «entrenamodelosml» y las carpetas:
#        /opt/entrenamodelosml           programa y entorno virtual de Python (venv)
#        /etc/entrenamodelosml           config.toml y certificado HTTPS
#        /var/lib/entrenamodelosml       datos (proyectos, modelos, copias, registros)
#   4. instala el programa en el venv (con TensorFlow para CPU o GPU si se piden las redes);
#   5. escribe config.toml con el perfil de recursos recomendado y la base de datos elegida;
#   6. crea la base de datos, el administrador y descarga las redes preentrenadas;
#   7. crea los servicios systemd (web y trabajadores) y el sitio de Apache con HTTPS.
#
# Se puede volver a ejecutar: conserva config.toml, los datos y la base de datos.
# Registro de la instalación: /var/log/entrenamodelosml-instalacion.log
set -Eeuo pipefail

ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP=/opt/entrenamodelosml
CONF_DIR=/etc/entrenamodelosml
CONF="$CONF_DIR/config.toml"
DATOS=/var/lib/entrenamodelosml
USUARIO=entrenamodelosml
PUERTO_INTERNO=8000
REGISTRO=/var/log/entrenamodelosml-instalacion.log

# Opciones (se pueden dar también como variables de entorno con el prefijo EMML_).
SI=${EMML_SI:-0}                       # 1: no preguntar, usar lo indicado o lo recomendado
BD=${EMML_BD:-}                        # sqlite | mysql
DOMINIO=${EMML_DOMINIO:-}              # nombre con el que se entra (por defecto, el del equipo)
HTTPS=${EMML_HTTPS:-}                  # autofirmado | letsencrypt | no
CORREO=${EMML_CORREO:-}                # correo para Let's Encrypt
REDES=${EMML_REDES:-}                  # si | no: TensorFlow (MobileNet, YAMNet, CNN...)
GPU=${EMML_GPU:-auto}                  # auto | si | no
ADMIN=${EMML_ADMIN:-}                  # usuario del primer administrador
CLAVE_ADMIN=${EMML_CLAVE_ADMIN:-}      # su contraseña (si no, se pregunta o se genera)
PESOS=${EMML_PESOS:-si}                # si | no: descargar las redes preentrenadas
MYSQL_BASE=${EMML_MYSQL_BASE:-entrenamodelosml}
MYSQL_USUARIO=${EMML_MYSQL_USUARIO:-entrenamodelosml}
MYSQL_CLAVE=${EMML_MYSQL_CLAVE:-}
MYSQL_SERVIDOR=${EMML_MYSQL_SERVIDOR:-localhost}
SIN_SYSTEMD=${EMML_SIN_SYSTEMD:-0}     # 1: no crear servicios (pruebas, contenedores)

uso() {
  sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
  cat <<'EOF'
Opciones:
  --si                    no preguntar (usa lo indicado y, si falta algo, lo recomendado)
  --bd sqlite|mysql       base de datos (por defecto: MySQL si hay un servidor MySQL/MariaDB, si no SQLite)
  --dominio NOMBRE        nombre del servidor en la red (por defecto, el nombre del equipo)
  --https autofirmado|letsencrypt|no
  --correo CORREO         correo para Let's Encrypt
  --redes si|no           instalar TensorFlow para las redes neuronales (recomendado con 8 GB o más)
  --gpu auto|si|no        usar la GPU NVIDIA si la hay
  --admin USUARIO         primer administrador (la contraseña, en EMML_CLAVE_ADMIN o se pregunta)
  --sin-pesos             no descargar las redes preentrenadas (se puede hacer luego)
  --mysql-base, --mysql-usuario, --mysql-clave, --mysql-servidor
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --si|-y) SI=1 ;;
    --bd) BD="$2"; shift ;;
    --dominio) DOMINIO="$2"; shift ;;
    --https) HTTPS="$2"; shift ;;
    --correo) CORREO="$2"; shift ;;
    --redes) REDES="$2"; shift ;;
    --gpu) GPU="$2"; shift ;;
    --admin) ADMIN="$2"; shift ;;
    --sin-pesos) PESOS=no ;;
    --mysql-base) MYSQL_BASE="$2"; shift ;;
    --mysql-usuario) MYSQL_USUARIO="$2"; shift ;;
    --mysql-clave) MYSQL_CLAVE="$2"; shift ;;
    --mysql-servidor) MYSQL_SERVIDOR="$2"; shift ;;
    -h|--help|--ayuda) uso; exit 0 ;;
    *) echo "Opción desconocida: $1" >&2; uso; exit 2 ;;
  esac
  shift
done

# --- Utilidades ---------------------------------------------------------------------------------
VERDE=$'\e[32m'; AMARILLO=$'\e[33m'; ROJO=$'\e[31m'; NEGRITA=$'\e[1m'; NORMAL=$'\e[0m'
[[ -t 1 ]] || { VERDE=; AMARILLO=; ROJO=; NEGRITA=; NORMAL=; }
paso()  { echo; echo "${NEGRITA}==> $*${NORMAL}"; }
info()  { echo "    $*"; }
bien()  { echo "    ${VERDE}✓${NORMAL} $*"; }
aviso() { echo "    ${AMARILLO}!${NORMAL} $*"; }
error() { echo "${ROJO}ERROR:${NORMAL} $*" >&2; exit 1; }
trap 'echo "${ROJO}La instalación se ha detenido (línea $LINENO). Mira $REGISTRO.${NORMAL}" >&2' ERR

preguntar() { # preguntar VARIABLE "texto" "valor por defecto"
  local var=$1 texto=$2 defecto=$3 respuesta
  if [[ $SI == 1 || ! -t 0 ]]; then printf -v "$var" '%s' "$defecto"; return; fi
  read -r -p "    $texto [$defecto]: " respuesta
  printf -v "$var" '%s' "${respuesta:-$defecto}"
}
aleatoria() { tr -dc 'A-Za-z0-9' < /dev/urandom | head -c "${1:-24}" || true; }
como_usuario() { runuser -u "$USUARIO" -- env ENTRENAMODELOSML_CONFIG="$CONF" HOME="$DATOS" "$@"; }
emml() { como_usuario "$APP/venv/bin/entrenamodelosml" "$@"; }
hay_systemd() { [[ $SIN_SYSTEMD != 1 ]] && command -v systemctl >/dev/null && { [[ -d /run/systemd/system ]] || systemctl --version >/dev/null 2>&1; }; }

[[ $EUID -eq 0 ]] || error "ejecuta el instalador como administrador: sudo $0"
mkdir -p "$(dirname "$REGISTRO")"
# El registro puede llevar la contraseña generada del administrador: solo lo lee root.
touch "$REGISTRO"; chmod 600 "$REGISTRO"
exec > >(tee -a "$REGISTRO") 2>&1
INICIO=$(date +%s)
echo "Instalación de EntrenaModelosML — $(date)"

# --- 1. Comprobar el sistema -----------------------------------------------------------------------
paso "1/7 Comprobando el sistema"
[[ -r /etc/os-release ]] || error "no encuentro /etc/os-release"
. /etc/os-release
case "${ID:-} ${ID_LIKE:-}" in
  *debian*|*ubuntu*) bien "Sistema: $PRETTY_NAME" ;;
  *) error "este instalador es para Debian o Ubuntu (encontrado: ${PRETTY_NAME:-desconocido}). Usa el paquete Docker." ;;
esac
[[ $(uname -m) == x86_64 || $(uname -m) == aarch64 ]] || aviso "arquitectura $(uname -m) no probada"
HILOS=$(nproc)
RAM_GB=$(awk '/MemTotal/ {printf "%d", $2/1024/1024 + 0.5}' /proc/meminfo)
LIBRE_GB=$(df -BG --output=avail "$(dirname "$DATOS")" | tail -1 | tr -dc '0-9')
info "Núcleos: $HILOS · Memoria: ${RAM_GB} GB · Disco libre en $(dirname "$DATOS"): ${LIBRE_GB} GB"
(( RAM_GB >= 4 )) || aviso "con menos de 4 GB de memoria la plataforma irá muy justa"
(( LIBRE_GB >= 8 )) || aviso "hay poco disco libre (se recomiendan 20 GB o más para los proyectos y las redes)"
TIENE_GPU=no
if command -v nvidia-smi >/dev/null && nvidia-smi -L >/dev/null 2>&1; then
  TIENE_GPU=si; bien "GPU NVIDIA: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"
elif command -v lspci >/dev/null && lspci 2>/dev/null | grep -qi 'nvidia'; then
  aviso "hay una tarjeta NVIDIA pero no su controlador (nvidia-smi): se usará la CPU. Instala el controlador y vuelve a ejecutar."
else
  info "Sin GPU NVIDIA: se entrenará con la CPU."
fi
[[ $GPU == auto ]] && GPU=$TIENE_GPU

# Respuestas (preguntas solo si hace falta).
HAY_MYSQL=no
if command -v mysqld >/dev/null || command -v mariadbd >/dev/null || systemctl list-unit-files 2>/dev/null | grep -qE '^(mysql|mariadb)\.service'; then
  HAY_MYSQL=si
fi
if [[ -f $CONF ]]; then
  info "Ya hay una configuración en $CONF: se conserva (base de datos y opciones)."
  BD=$(grep -qE '^\s*url\s*=\s*"mysql' "$CONF" && echo mysql || echo sqlite)
fi
[[ -n $BD ]] || preguntar BD "Base de datos (sqlite o mysql)" "$([[ $HAY_MYSQL == si ]] && echo mysql || echo sqlite)"
[[ $BD == sqlite || $BD == mysql ]] || error "--bd debe ser sqlite o mysql"
[[ -n $DOMINIO ]] || preguntar DOMINIO "Nombre del servidor en la red" "$(hostname -f 2>/dev/null || hostname)"
[[ -n $HTTPS ]] || preguntar HTTPS "HTTPS (autofirmado, letsencrypt o no)" "autofirmado"
[[ $HTTPS =~ ^(autofirmado|letsencrypt|no)$ ]] || error "--https debe ser autofirmado, letsencrypt o no"
[[ $HTTPS != letsencrypt || -n $CORREO ]] || preguntar CORREO "Correo para Let's Encrypt" "admin@$DOMINIO"
[[ -n $REDES ]] || preguntar REDES "¿Instalar las redes neuronales (TensorFlow, unos 2 GB)? (si/no)" "$( (( RAM_GB >= 6 )) && echo si || echo no)"
info "Base de datos: $BD · Servidor: $DOMINIO · HTTPS: $HTTPS · Redes: $REDES · GPU: $GPU"

# --- 2. Paquetes del sistema -------------------------------------------------------------------------
paso "2/7 Instalando los paquetes del sistema"
export DEBIAN_FRONTEND=noninteractive
PAQUETES=(python3 python3-venv python3-pip python3-dev build-essential apache2 ffmpeg openssl ca-certificates curl rsync)
[[ $BD == mysql && $HAY_MYSQL == no && $MYSQL_SERVIDOR == localhost ]] && PAQUETES+=(mariadb-server)
[[ $HTTPS == letsencrypt ]] && PAQUETES+=(certbot python3-certbot-apache)
apt-get update -qq
apt-get install -y -qq --no-install-recommends "${PAQUETES[@]}" >/dev/null
bien "Paquetes instalados: ${PAQUETES[*]}"
PY=$(command -v python3)
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' || error "hace falta Python 3.11 o más nuevo (hay $("$PY" -V))"
bien "$("$PY" -V)"

# --- 3. Usuario y carpetas ---------------------------------------------------------------------------
paso "3/7 Creando el usuario de sistema y las carpetas"
if ! id "$USUARIO" >/dev/null 2>&1; then
  useradd --system --home-dir "$DATOS" --shell /usr/sbin/nologin --user-group "$USUARIO"
  bien "Usuario $USUARIO creado"
else
  info "El usuario $USUARIO ya existe"
fi
install -d -o "$USUARIO" -g "$USUARIO" -m 750 "$DATOS"
install -d -o root -g "$USUARIO" -m 750 "$CONF_DIR"
install -d -o root -g root -m 755 "$APP"
# Programa: se copia todo menos lo que solo sirve para desarrollar.
rsync -a --delete --exclude .git --exclude venv --exclude datos --exclude tests --exclude fase0 \
  --exclude '__pycache__' --exclude '*.pyc' --exclude node_modules "$ORIGEN"/ "$APP"/ --filter 'P venv/'
chown -R root:root "$APP"
bien "Programa copiado en $APP"

# --- 4. Entorno de Python ----------------------------------------------------------------------------
paso "4/7 Instalando el programa en un entorno virtual de Python (puede tardar varios minutos)"
[[ -x $APP/venv/bin/python ]] || "$PY" -m venv "$APP/venv"
EXTRA=""
if [[ $REDES == si ]]; then EXTRA=$([[ $GPU == si ]] && echo "[redes-gpu]" || echo "[redes]"); fi
# Instalación «editable»: el programa se usa desde $APP, donde están también la web y las traducciones.
"$APP/venv/bin/pip" install -q --disable-pip-version-check --upgrade pip setuptools wheel
"$APP/venv/bin/pip" install -q --disable-pip-version-check -e "$APP$EXTRA"
# El venv es del usuario del servicio para que el panel pueda instalar dependencias de módulos.
chown -R "$USUARIO:$USUARIO" "$APP/venv"
bien "EntrenaModelosML $(como_usuario "$APP/venv/bin/python" -c 'import entrenamodelosml as e; print(e.__version__)') instalado${EXTRA:+ con $EXTRA}"

# --- 5. Configuración -------------------------------------------------------------------------------
paso "5/7 Configuración"
if [[ ! -f $CONF ]]; then
  RECURSOS=$(ENTRENAMODELOSML_CONFIG=/dev/null "$APP/venv/bin/python" -c '
import json
from entrenamodelosml.ajustes import recomendacion
r = recomendacion()
print(r["perfil"], r["trabajadores"], r["max_epocas"], r["cuota_proyecto_mb"], r["pruebas_max_entradas"])')
  read -r PERFIL TRABAJADORES MAX_EPOCAS CUOTA PRUEBAS <<< "$RECURSOS"
  URL_BD=""
  if [[ $BD == mysql ]]; then
    [[ -n $MYSQL_CLAVE ]] || MYSQL_CLAVE=$(aleatoria 24)
    URL_BD="mysql+pymysql://$MYSQL_USUARIO:$MYSQL_CLAVE@$MYSQL_SERVIDOR/$MYSQL_BASE?charset=utf8mb4"
  fi
  COOKIE=$([[ $HTTPS == no ]] && echo false || echo true)
  sed -e "s|^datos = .*|datos = \"$DATOS\"|" \
      -e "s|^cookie_segura = .*|cookie_segura = $COOKIE|" \
      -e "s|^trabajadores = .*|trabajadores = $TRABAJADORES|" \
      -e "s|^max_epocas = .*|max_epocas = $MAX_EPOCAS|" \
      -e "s|^cuota_proyecto_mb = .*|cuota_proyecto_mb = $CUOTA|" \
      -e "s|^max_entradas = .*|max_entradas = $PRUEBAS|" \
      "$APP/config.ejemplo.toml" > "$CONF.nuevo"
  if [[ -n $URL_BD ]]; then
    sed -i "s|^url = .*|url = \"$URL_BD\"|; s|^# *url = \"mysql.*|url = \"$URL_BD\"|" "$CONF.nuevo"
    grep -q "^url = \"mysql" "$CONF.nuevo" || error "no he podido escribir la base de datos en config.toml"
  fi
  install -o root -g "$USUARIO" -m 640 "$CONF.nuevo" "$CONF"; rm -f "$CONF.nuevo"
  bien "Configuración escrita en $CONF (perfil $PERFIL: $TRABAJADORES trabajadores, cuota $CUOTA MB)"
else
  info "Se conserva $CONF"
fi

# --- 6. Base de datos, administrador y redes preentrenadas -----------------------------------------------
paso "6/7 Base de datos, administrador y redes preentrenadas"
if [[ $BD == mysql && $MYSQL_SERVIDOR == localhost ]]; then
  if hay_systemd; then systemctl enable --now mariadb >/dev/null 2>&1 || systemctl enable --now mysql >/dev/null 2>&1 || true
  else (service mariadb start || service mysql start) >/dev/null 2>&1 || true; fi
  for _ in $(seq 1 30); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
  URL_ACTUAL=$(grep -E '^url = "mysql' "$CONF" | sed 's/^url = "//; s/"$//')
  MYSQL_USUARIO=$(sed -E 's|mysql\+pymysql://([^:]+):.*|\1|' <<< "$URL_ACTUAL")
  MYSQL_CLAVE=$(sed -E 's|mysql\+pymysql://[^:]+:([^@]*)@.*|\1|' <<< "$URL_ACTUAL")
  MYSQL_BASE=$(sed -E 's|.*/([^/?]+)\?.*|\1|' <<< "$URL_ACTUAL")
  mysql --protocol=socket -uroot <<SQL
CREATE DATABASE IF NOT EXISTS \`$MYSQL_BASE\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$MYSQL_USUARIO'@'localhost' IDENTIFIED BY '$MYSQL_CLAVE';
CREATE USER IF NOT EXISTS '$MYSQL_USUARIO'@'127.0.0.1' IDENTIFIED BY '$MYSQL_CLAVE';
GRANT ALL PRIVILEGES ON \`$MYSQL_BASE\`.* TO '$MYSQL_USUARIO'@'localhost';
GRANT ALL PRIVILEGES ON \`$MYSQL_BASE\`.* TO '$MYSQL_USUARIO'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
  bien "Base de datos MySQL/MariaDB «$MYSQL_BASE» lista para el usuario $MYSQL_USUARIO"
fi
emml bd-actualizar >/dev/null
bien "Esquema de la base de datos al día"
NUEVO_ADMIN=no
if ! como_usuario "$APP/venv/bin/python" - <<'PY'
import sys
from sqlalchemy import select
from entrenamodelosml.config import cargar
from entrenamodelosml.db import crear_motor, fabrica_sesiones
from entrenamodelosml.modelos import Usuario
with fabrica_sesiones(crear_motor(cargar().url_bd))() as s:
    sys.exit(0 if s.scalar(select(Usuario).where(Usuario.rol == "admin")) else 1)
PY
then
  [[ -n $ADMIN ]] || preguntar ADMIN "Usuario del administrador" "admin"
  if [[ -z $CLAVE_ADMIN ]]; then
    if [[ $SI == 1 || ! -t 0 ]]; then CLAVE_ADMIN=$(aleatoria 16); NUEVO_ADMIN=generada
    else
      while :; do
        read -r -s -p "    Contraseña del administrador (mínimo 8 caracteres): " CLAVE_ADMIN; echo
        read -r -s -p "    Repítela: " CLAVE2; echo
        [[ ${#CLAVE_ADMIN} -ge 8 && $CLAVE_ADMIN == "$CLAVE2" ]] && break
        aviso "no coinciden o son demasiado cortas"
      done
    fi
  fi
  # La contraseña va en el entorno (runuser lo conserva), no en la línea de órdenes.
  export ENTRENAMODELOSML_CLAVE_ADMIN="$CLAVE_ADMIN"
  emml crear-admin "$ADMIN" --nombre "Administración" >/dev/null
  unset ENTRENAMODELOSML_CLAVE_ADMIN
  [[ $NUEVO_ADMIN == no ]] && NUEVO_ADMIN=si
  bien "Administrador «$ADMIN» creado"
else
  info "Ya hay un administrador"
fi
if [[ $REDES == si && $PESOS == si ]]; then
  if emml descargar-pesos >/dev/null 2>&1; then bien "Redes preentrenadas descargadas (MobileNet y YAMNet)"
  else aviso "no se han podido descargar las redes preentrenadas; hazlo luego con: sudo -u $USUARIO ENTRENAMODELOSML_CONFIG=$CONF $APP/venv/bin/entrenamodelosml descargar-pesos"; fi
fi

# --- 7. Servicios y Apache ----------------------------------------------------------------------------
paso "7/7 Servicios systemd y sitio de Apache"
sustituir() { # plantilla -> destino
  sed -e "s|@APP@|$APP|g" -e "s|@CONF@|$CONF|g" -e "s|@DATOS@|$DATOS|g" -e "s|@USUARIO@|$USUARIO|g" \
      -e "s|@PUERTO@|$PUERTO_INTERNO|g" -e "s|@DOMINIO@|$DOMINIO|g" -e "s|@TLS@|$CONF_DIR/tls|g" "$1" > "$2"
}
for s in web trabajador; do sustituir "$APP/instalacion/plantillas/entrenamodelosml-$s.service" "/etc/systemd/system/entrenamodelosml-$s.service"; done
if hay_systemd; then
  systemctl daemon-reload
  systemctl enable entrenamodelosml-web entrenamodelosml-trabajador >/dev/null 2>&1
  systemctl restart entrenamodelosml-web entrenamodelosml-trabajador
  bien "Servicios entrenamodelosml-web y entrenamodelosml-trabajador en marcha"
else
  aviso "sin systemd: arranca a mano «entrenamodelosml servir» (ver docs/instalacion.md)"
fi

a2enmod -q proxy proxy_http headers rewrite ssl expires >/dev/null
if [[ $HTTPS == autofirmado && ! -f $CONF_DIR/tls/certificado.pem ]]; then
  install -d -m 750 -o root -g root "$CONF_DIR/tls"
  NOMBRES="DNS:$DOMINIO,DNS:localhost,IP:127.0.0.1"
  for ip in $(hostname -I 2>/dev/null); do [[ $ip == *:* ]] || NOMBRES+=",IP:$ip"; done
  openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$DOMINIO/O=EntrenaModelosML" \
    -addext "subjectAltName=$NOMBRES" -keyout "$CONF_DIR/tls/clave.pem" -out "$CONF_DIR/tls/certificado.pem" 2>/dev/null
  chmod 600 "$CONF_DIR/tls/clave.pem"
  bien "Certificado autofirmado para $NOMBRES (10 años)"
fi
PLANTILLA=$([[ $HTTPS == no ]] && echo apache-http.conf || echo apache-https.conf)
sustituir "$APP/instalacion/plantillas/$PLANTILLA" /etc/apache2/sites-available/entrenamodelosml.conf
a2dissite -q 000-default >/dev/null 2>&1 || true
a2ensite -q entrenamodelosml >/dev/null
if [[ $HTTPS == letsencrypt ]]; then
  # Primero el sitio en HTTP para que certbot pueda comprobar el dominio; certbot añade el HTTPS.
  sustituir "$APP/instalacion/plantillas/apache-http.conf" /etc/apache2/sites-available/entrenamodelosml.conf
  apache2ctl configtest >/dev/null 2>&1 && { hay_systemd && systemctl reload apache2 || apache2ctl graceful; }
  certbot --apache --non-interactive --agree-tos -m "$CORREO" -d "$DOMINIO" --redirect \
    || aviso "certbot no ha podido obtener el certificado (¿el dominio apunta a este servidor y el puerto 80 está abierto?). El sitio queda en HTTP."
fi
apache2ctl configtest 2>&1 | grep -v "Syntax OK" || true
if hay_systemd; then systemctl enable apache2 >/dev/null 2>&1; systemctl restart apache2; else apache2ctl -k restart 2>/dev/null || apache2ctl start; fi
bien "Apache sirve la web en $([[ $HTTPS == no ]] && echo http || echo https)://$DOMINIO/"

# Comprobación final: la API responde a través de Apache.
URL_LOCAL="$([[ $HTTPS == no ]] && echo http || echo https)://127.0.0.1/api/estado"
for _ in $(seq 1 30); do curl -ksf "$URL_LOCAL" >/dev/null 2>&1 && break; sleep 1; done
if curl -ksf "$URL_LOCAL" >/dev/null 2>&1; then bien "La plataforma responde ($URL_LOCAL)"
else aviso "la plataforma todavía no responde en $URL_LOCAL; mira: journalctl -u entrenamodelosml-web"; fi

MINUTOS=$(( ($(date +%s) - INICIO + 59) / 60 ))
echo
echo "${VERDE}${NEGRITA}EntrenaModelosML está instalado${NORMAL} (en unos $MINUTOS min)."
echo "  Web:            $([[ $HTTPS == no ]] && echo http || echo https)://$DOMINIO/"
if [[ $NUEVO_ADMIN == generada ]]; then
  echo "  Administrador:  $ADMIN   Contraseña: $CLAVE_ADMIN   (cámbiala al entrar)"
elif [[ $NUEVO_ADMIN == si ]]; then
  echo "  Administrador:  $ADMIN"
fi
echo "  Configuración:  $CONF"
echo "  Datos:          $DATOS"
echo "  Copias:         sudo $APP/instalacion/copia.sh"
echo "  Actualizar:     sudo ./instalacion/actualizar.sh   (desde la carpeta de la versión nueva)"
[[ $HTTPS == autofirmado ]] && echo "  El certificado es autofirmado: el navegador pedirá aceptarlo la primera vez."
exit 0
