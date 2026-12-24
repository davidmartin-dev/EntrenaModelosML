#!/usr/bin/env bash
# Instalación clásica de EntrenaModelosML en Debian 12+ o Ubuntu 24.04+ (probado en Ubuntu 26.04).
#
#   sudo ./instalacion/instalar.sh                 # pregunta lo necesario
#   sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula.local --admin admin
#
# Si el servidor ya tiene Apache con otros sitios, MySQL o puertos ocupados, no los toca: ver
# docs/instalacion-servidor-existente.md.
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
SITIO=/etc/apache2/sites-available/entrenamodelosml.conf
UNIDAD=/etc/systemd/system/entrenamodelosml-web.service
REGISTRO=/var/log/entrenamodelosml-instalacion.log

# Opciones (se pueden dar también como variables de entorno con el prefijo EMML_).
SI=${EMML_SI:-0}                       # 1: no preguntar, usar lo indicado o lo recomendado
BD=${EMML_BD:-}                        # sqlite | mysql
DOMINIO=${EMML_DOMINIO:-}              # nombre con el que se entra (por defecto, el del equipo)
HTTPS=${EMML_HTTPS:-}                  # autofirmado | letsencrypt | propio | no
CERTIFICADO=${EMML_CERTIFICADO:-}      # certificado que ya tiene el servidor (HTTPS=propio)
CLAVE_CERTIFICADO=${EMML_CLAVE_CERTIFICADO:-}  # y su clave privada
PUERTO_WEB=${EMML_PUERTO_WEB:-}        # puerto de la web (443, u 80 sin HTTPS; otro si ese nombre ya lo usa otro sitio)
PUERTO_INTERNO=${EMML_PUERTO_INTERNO:-} # puerto de la API, solo en 127.0.0.1 (8000 o el siguiente libre)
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
MYSQL_PREFIJO=${EMML_MYSQL_PREFIJO:-}  # texto delante del nombre de cada tabla (base de datos compartida)
MYSQL_EXISTENTE=${EMML_MYSQL_EXISTENTE:-}  # 1: usar una base y un usuario ya creados, sin root
SIN_SYSTEMD=${EMML_SIN_SYSTEMD:-0}     # 1: no crear servicios (pruebas, contenedores)

uso() {
  sed -n '2,23p' "$0" | sed 's/^# \{0,1\}//'
  cat <<'EOF'
Opciones:
  --si                    no preguntar (usa lo indicado y, si falta algo, lo recomendado)
  --bd sqlite|mysql       base de datos (por defecto: MySQL si hay un servidor MySQL/MariaDB, si no SQLite)
  --dominio NOMBRE        nombre del servidor en la red (por defecto, el nombre del equipo)
  --https autofirmado|letsencrypt|propio|no
  --certificado ARCHIVO --clave-certificado ARCHIVO
                          usar un certificado que ya tiene el servidor (equivale a --https propio)
  --puerto-web N          puerto de la web (por defecto 443, u 80 sin HTTPS)
  --puerto-interno N      puerto interno de la API (por defecto 8000 o, si está ocupado, el siguiente libre)
  --correo CORREO         correo para Let's Encrypt
  --redes si|no           instalar TensorFlow para las redes neuronales (recomendado con 8 GB o más)
  --gpu auto|si|no        usar la GPU NVIDIA si la hay
  --admin USUARIO         primer administrador (la contraseña, en EMML_CLAVE_ADMIN o se pregunta)
  --sin-pesos             no descargar las redes preentrenadas (se puede hacer luego)
  --mysql-base, --mysql-usuario, --mysql-clave, --mysql-servidor (NOMBRE o NOMBRE:PUERTO)
  --mysql-existente       usar una base de datos y un usuario ya creados (no hace falta el root de MySQL)
  --mysql-prefijo TEXTO   poner TEXTO delante del nombre de cada tabla, por ejemplo ml_
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --si|-y) SI=1 ;;
    --bd) BD="$2"; shift ;;
    --dominio) DOMINIO="$2"; shift ;;
    --https) HTTPS="$2"; shift ;;
    --correo) CORREO="$2"; shift ;;
    --certificado) CERTIFICADO="$2"; shift ;;
    --clave-certificado) CLAVE_CERTIFICADO="$2"; shift ;;
    --puerto-web) PUERTO_WEB="$2"; shift ;;
    --puerto-interno) PUERTO_INTERNO="$2"; shift ;;
    --redes) REDES="$2"; shift ;;
    --gpu) GPU="$2"; shift ;;
    --admin) ADMIN="$2"; shift ;;
    --sin-pesos) PESOS=no ;;
    --mysql-base) MYSQL_BASE="$2"; shift ;;
    --mysql-usuario) MYSQL_USUARIO="$2"; shift ;;
    --mysql-clave) MYSQL_CLAVE="$2"; shift ;;
    --mysql-servidor) MYSQL_SERVIDOR="$2"; shift ;;
    --mysql-prefijo) MYSQL_PREFIJO="$2"; shift ;;
    --mysql-existente) MYSQL_EXISTENTE=1 ;;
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

# --- Puertos, Apache y MySQL que ya están en el servidor ---
quien_usa() { # programa que escucha en un puerto TCP; nada si está libre
  local linea nombre
  if command -v ss >/dev/null; then
    linea=$(ss -Hltnp "sport = :$1" 2>/dev/null | head -1 || true)
    [[ -n $linea ]] || return 0
    nombre=$(sed -n 's/.*users:(("\([^"]*\)".*/\1/p' <<< "$linea")
    echo "${nombre:-otro programa}"
  elif (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; then echo "otro programa"; fi
}
ajeno() { # como quien_usa, pero sin contar la propia plataforma ya instalada
  local q; q=$(quien_usa "$1")
  if [[ -n $q ]] && curl -s --noproxy '*' --max-time 5 "http://127.0.0.1:$1/api/estado" 2>/dev/null | grep -q '"alta_alumnado"'; then q=""; fi
  [[ $q == entrenamodelos* ]] || echo "$q"
}
libre_desde() { # primer puerto libre a partir de uno
  local p; for (( p = $1; p < $1 + 100; p++ )); do [[ -n $(quien_usa "$p") ]] || { echo "$p"; return; }; done
  error "no encuentro ningún puerto libre entre $1 y $(( $1 + 99 ))"
}
es_puerto() { [[ $1 =~ ^[0-9]{1,5}$ ]] && (( 10#$1 >= 1 && 10#$1 <= 65535 )); }
anotado() { # opción de la instalación anterior, guardada en el sitio de Apache
  [[ ! -f $SITIO ]] || sed -n "s/^# Opciones de instalar.sh:.* $1=\([^ ]*\).*/\1/p" "$SITIO" | head -1
}
otros_sitios() { # sitios de Apache activos que no son de la plataforma
  local f; for f in /etc/apache2/sites-enabled/*; do
    [[ -e $f && $(basename "$f") != entrenamodelosml* ]] && basename "$f"; done; true
}
defecto_intacto() { # el sitio por defecto de Apache está como viene en el paquete, con su página de bienvenida
  local f=/etc/apache2/sites-available/000-default.conf suma
  suma=$(dpkg-query -W -f='${Conffiles}\n' apache2 2>/dev/null | awk -v f="$f" '$1 == f {print $2}')
  [[ -n $suma && $(md5sum < "$f" | cut -d' ' -f1) == "$suma" ]] || return 1
  [[ -z $(find -L /var/www/html -mindepth 1 ! -path /var/www/html/index.html -print -quit 2>/dev/null) ]] || return 1
  [[ ! -e /var/www/html/index.html ]] || cmp -s /var/www/html/index.html /usr/share/apache2/default-site/index.html
}
sitio_con_nombre() { # archivo de otro sitio de Apache que ya atiende NOMBRE en PUERTO
  apache2ctl -S 2>/dev/null | awk -v puerto="$1" -v nombre="${2,,}" '
    function ver(n, archivo) {
      n = tolower(n); gsub(/[.]/, "[.]", n); gsub(/[*]/, ".*", n); gsub(/[?]/, ".", n)
      gsub(/[()]/, "", archivo); sub(/:[0-9]+$/, "", archivo)
      if (!hecho && nombre ~ ("^" n "$") && archivo !~ /\/entrenamodelosml[^\/]*$/) { print archivo; hecho = 1 }
    }
    function alias(archivo,   linea, partes, i) { # si es el único sitio del puerto, Apache no enseña sus alias
      gsub(/[()]/, "", archivo); sub(/:[0-9]+$/, "", archivo)
      while ((getline linea < archivo) > 0) if (tolower(linea) ~ /^[ \t]*serveralias[ \t]/) {
        split(linea, partes); for (i = 2; i in partes; i++) ver(partes[i], archivo) }
      close(archivo)
    }
    /^[^ \t]/ { p = $1; sub(/.*:/, "", p); dentro = (p == puerto || p == "*")
                if (dentro && $3 ~ /^\(/) { actual = $3; ver($2, $3); alias(actual) } next }
    !dentro { next }
    $1 == "port" && $3 == "namevhost" { actual = $5; ver($4, $5) }
    $1 == "alias" { ver($2, actual) }
    $1 == "wild" && $2 == "alias" { ver($3, actual) }'
}
mysql_root() { mysql --protocol=socket -uroot "$@"; }
AYUDA_MYSQL="Si solo tienes una base de datos y un usuario ya creados, añade: --mysql-existente --mysql-base BASE --mysql-usuario USUARIO --mysql-clave CLAVE (y --mysql-prefijo ml_ si la base de datos se comparte). Ver docs/instalacion-servidor-existente.md."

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
  if grep -q '^# instalar.sh: base de datos ya existente' "$CONF"; then MYSQL_EXISTENTE=1; fi
fi
[[ -n $BD ]] || preguntar BD "Base de datos (sqlite o mysql)" "$([[ $HAY_MYSQL == si ]] && echo mysql || echo sqlite)"
[[ $BD == sqlite || $BD == mysql ]] || error "--bd debe ser sqlite o mysql"
if [[ $BD == mysql && ! -f $CONF ]]; then
  [[ $MYSQL_SERVIDOR == localhost ]] || MYSQL_EXISTENTE=1
  # ¿Se puede entrar como root de MySQL? Si no, hace falta una base de datos ya creada.
  SIN_ROOT=no
  if [[ $HAY_MYSQL == si && $MYSQL_EXISTENTE != 1 ]] && mysql_root -e 'SELECT 1' 2>&1 | grep -qi 'access denied'; then SIN_ROOT=si; fi
  if [[ -z $MYSQL_EXISTENTE && $HAY_MYSQL == si && $SI != 1 && -t 0 ]]; then
    preguntar MODO "¿Crear la base de datos (nueva) o usar una que ya te han dado (existente)?" "$([[ $SIN_ROOT == si ]] && echo existente || echo nueva)"
    [[ $MODO == existente ]] && MYSQL_EXISTENTE=1
  fi
  if [[ $MYSQL_EXISTENTE == 1 ]]; then
    if [[ $SI != 1 && -t 0 && -z $MYSQL_CLAVE ]]; then
      preguntar MYSQL_SERVIDOR "Servidor de MySQL (NOMBRE o NOMBRE:PUERTO)" "$MYSQL_SERVIDOR"
      preguntar MYSQL_BASE "Nombre de la base de datos" "$MYSQL_BASE"
      preguntar MYSQL_USUARIO "Usuario de la base de datos" "$MYSQL_USUARIO"
      read -r -s -p "    Contraseña de $MYSQL_USUARIO: " MYSQL_CLAVE; echo
      if [[ -z $MYSQL_PREFIJO ]]; then
        preguntar MYSQL_PREFIJO "Prefijo de las tablas (escribe - para no poner ninguno)" "ml_"
        [[ $MYSQL_PREFIJO != - ]] || MYSQL_PREFIJO=""
      fi
    fi
    [[ -n $MYSQL_CLAVE ]] || error "falta la contraseña de la base de datos (--mysql-clave o EMML_MYSQL_CLAVE)"
  elif [[ $SIN_ROOT == si ]]; then error "no puedo entrar en MySQL como root para crear la base de datos. $AYUDA_MYSQL"; fi
fi
[[ -z $MYSQL_PREFIJO || $MYSQL_PREFIJO =~ ^[a-z][a-z0-9_]{0,19}$ ]] \
  || error "--mysql-prefijo: de 1 a 20 letras minúsculas sin tilde, números o _, empezando por letra (por ejemplo, ml_)"

# Al repetir la instalación se proponen las opciones de la vez anterior.
[[ -n $DOMINIO ]] || preguntar DOMINIO "Nombre del servidor en la red" "$(D=$(anotado dominio); echo "${D:-$(hostname -f 2>/dev/null || hostname)}")"
if [[ -n $CERTIFICADO$CLAVE_CERTIFICADO ]]; then
  [[ -z $HTTPS || $HTTPS == propio ]] || error "--certificado no se combina con --https $HTTPS"
  HTTPS=propio
fi
[[ -n $HTTPS ]] || preguntar HTTPS "HTTPS (autofirmado, letsencrypt, propio o no)" "$(H=$(anotado https); echo "${H:-autofirmado}")"
[[ $HTTPS =~ ^(autofirmado|letsencrypt|propio|no)$ ]] || error "--https debe ser autofirmado, letsencrypt, propio o no"
if [[ $HTTPS == propio ]]; then
  [[ -n $CERTIFICADO ]] || preguntar CERTIFICADO "Archivo del certificado" "$(anotado certificado)"
  [[ -n $CLAVE_CERTIFICADO ]] || preguntar CLAVE_CERTIFICADO "Archivo de su clave privada" "$(anotado clave)"
  for f in "$CERTIFICADO" "$CLAVE_CERTIFICADO"; do
    [[ $f == /* && $f != *[[:space:]\|\&\"]* && -r $f ]] || error "no encuentro «$f» (con --https propio hacen falta --certificado y --clave-certificado, con la ruta completa y sin espacios)"
  done
elif [[ $HTTPS == autofirmado ]]; then
  CERTIFICADO="$CONF_DIR/tls/certificado.pem"; CLAVE_CERTIFICADO="$CONF_DIR/tls/clave.pem"
fi
[[ $HTTPS != letsencrypt || -n $CORREO ]] || preguntar CORREO "Correo para Let's Encrypt" "admin@$DOMINIO"
[[ -n $REDES ]] || preguntar REDES "¿Instalar las redes neuronales (TensorFlow, unos 2 GB)? (si/no)" "$( (( RAM_GB >= 6 )) && echo si || echo no)"

# Apache que ya estaba: sus sitios no se tocan. Si no hay ninguno (solo la página de bienvenida), la
# plataforma ocupa el sitio por defecto y se entra también con la IP.
APACHE_COMPARTIDO=no
ESQUEMA=https; ESTANDAR=443; ALTERNATIVO=8443
if [[ $HTTPS == no ]]; then ESQUEMA=http; ESTANDAR=80; ALTERNATIVO=8080; fi
[[ -n $PUERTO_WEB || $(anotado https) != "$HTTPS" ]] || PUERTO_WEB=$(anotado puerto-web)
if command -v apache2ctl >/dev/null; then
  REVISION=$(apache2ctl configtest 2>&1) || error "la configuración actual de Apache tiene errores; corrígelos antes de instalar:
$REVISION"
  OTROS=$(otros_sitios)
  if [[ -n $OTROS ]] && { [[ $OTROS != 000-default.conf ]] || ! defecto_intacto; }; then
    APACHE_COMPARTIDO=si
    info "Apache ya sirve otros sitios, que no se tocan: $(tr '\n' ' ' <<< "$OTROS")"
    CHOQUE=$(sitio_con_nombre "${PUERTO_WEB:-$ESTANDAR}" "$DOMINIO")
    # Let's Encrypt comprueba el dominio por el puerto 80, así que ahí tampoco puede haber otro sitio.
    [[ -n $CHOQUE || $HTTPS != letsencrypt ]] || CHOQUE=$(sitio_con_nombre 80 "$DOMINIO")
    if [[ -n $CHOQUE ]]; then
      if [[ $HTTPS == letsencrypt ]]; then
        error "el sitio $CHOQUE ya usa el nombre $DOMINIO. Usa otro nombre (--dominio) o el certificado que ya tiene ese sitio, en otro puerto (--certificado, --clave-certificado y --puerto-web $ALTERNATIVO)."
      elif [[ -n $PUERTO_WEB ]]; then
        error "el sitio $CHOQUE ya usa el nombre $DOMINIO en el puerto $PUERTO_WEB. Usa otro nombre (--dominio) u otro puerto (--puerto-web)."
      fi
      aviso "el sitio $CHOQUE ya usa el nombre $DOMINIO en el puerto $ESTANDAR"
      preguntar PUERTO_WEB "Puerto para la plataforma (para usar el $ESTANDAR hace falta otro nombre: --dominio)" "$(libre_desde $ALTERNATIVO)"
      [[ $PUERTO_WEB != "$ESTANDAR" ]] || error "con el puerto $ESTANDAR hace falta otro nombre: repite con --dominio OTRO-NOMBRE"
    fi
  fi
fi
PUERTO_WEB=${PUERTO_WEB:-$ESTANDAR}
es_puerto "$PUERTO_WEB" || error "--puerto-web debe ser un número de 1 a 65535"
[[ $HTTPS != letsencrypt || $PUERTO_WEB == 443 ]] || error "--https letsencrypt usa los puertos 80 y 443. Para otro puerto, indica un certificado con --certificado y --clave-certificado"
[[ $HTTPS == no || $PUERTO_WEB != 80 ]] || error "el puerto 80 es el de HTTP: elige otro para HTTPS"
[[ $HTTPS != no || $PUERTO_WEB != 443 ]] || error "el puerto 443 es el de HTTPS: elige otro para HTTP"
# Apache escucha en el 80 siempre, y en el 443 en cuanto se activa el módulo ssl.
for p in $(printf '%s\n' 80 "$PUERTO_WEB" $([[ $HTTPS == no ]] || echo 443) | sort -un); do
  Q=$(ajeno "$p")
  [[ -z $Q || $Q == apache2* ]] || error "el puerto $p lo usa «$Q» y Apache lo necesita. $( [[ $p == "$PUERTO_WEB" && $p != 80 && $p != 443 ]] && echo "Elige otro con --puerto-web." || echo "Mira docs/instalacion-servidor-existente.md (otro servidor web).")"
done
# En un puerto propio hace falta un Listen, salvo que otro sitio de Apache ya lo tenga abierto.
LISTEN=""
if [[ $PUERTO_WEB != 80 && $PUERTO_WEB != 443 ]]; then
  if [[ -z $(quien_usa "$PUERTO_WEB") ]] || grep -q "^Listen $PUERTO_WEB\$" "$SITIO" 2>/dev/null; then LISTEN="Listen $PUERTO_WEB"; fi
fi
URL_WEB="$ESQUEMA://$DOMINIO$([[ $PUERTO_WEB == "$ESTANDAR" ]] || echo ":$PUERTO_WEB")"

# Puerto interno de la API: el de la instalación anterior, 8000 o el siguiente libre.
if [[ -n $PUERTO_INTERNO ]]; then
  es_puerto "$PUERTO_INTERNO" && (( 10#$PUERTO_INTERNO >= 1024 )) || error "--puerto-interno debe ser un número de 1024 a 65535"
  Q=$(ajeno "$PUERTO_INTERNO"); [[ -z $Q ]] || error "el puerto interno $PUERTO_INTERNO ya lo usa «$Q»; elige otro o quita la opción --puerto-interno para que lo busque el instalador"
else
  [[ ! -f $UNIDAD ]] || PUERTO_INTERNO=$(sed -n 's/.*--puerto \([0-9]*\).*/\1/p' "$UNIDAD" | head -1)
  PUERTO_INTERNO=${PUERTO_INTERNO:-8000}
  Q=$(ajeno "$PUERTO_INTERNO")
  if [[ -n $Q ]]; then
    ANTES=$PUERTO_INTERNO; PUERTO_INTERNO=$(libre_desde $(( ANTES + 1 )))
    aviso "el puerto $ANTES lo usa «$Q»: la plataforma usará el $PUERTO_INTERNO por dentro (no cambia la dirección de la web)"
  fi
fi
[[ $PUERTO_INTERNO != "$PUERTO_WEB" ]] || error "--puerto-interno y --puerto-web no pueden ser iguales"
info "Base de datos: $BD${MYSQL_PREFIJO:+ (prefijo $MYSQL_PREFIJO)} · Web: $URL_WEB · HTTPS: $HTTPS · Puerto interno: $PUERTO_INTERNO · Redes: $REDES · GPU: $GPU"

# --- 2. Paquetes del sistema -------------------------------------------------------------------------
paso "2/7 Instalando los paquetes del sistema"
export DEBIAN_FRONTEND=noninteractive
PAQUETES=(iproute2 python3 python3-venv python3-pip python3-dev build-essential apache2 ffmpeg openssl ca-certificates curl rsync)
[[ $BD == mysql && $HAY_MYSQL == no && $MYSQL_EXISTENTE != 1 ]] && PAQUETES+=(mariadb-server)
[[ $HTTPS == letsencrypt ]] && PAQUETES+=(certbot python3-certbot-apache)
apt-get update -qq
apt-get install -y -qq --no-install-recommends "${PAQUETES[@]}" >/dev/null
bien "Paquetes instalados: ${PAQUETES[*]}"
if [[ $HTTPS == propio ]]; then
  [[ $(openssl x509 -in "$CERTIFICADO" -noout -pubkey 2>/dev/null) == "$(openssl pkey -in "$CLAVE_CERTIFICADO" -pubout 2>/dev/null)" ]] \
    || error "el certificado $CERTIFICADO y la clave $CLAVE_CERTIFICADO no son pareja (o la clave tiene contraseña)"
  openssl x509 -in "$CERTIFICADO" -noout -checkhost "$DOMINIO" 2>/dev/null | grep -q 'does match' \
    || aviso "el certificado no es para el nombre $DOMINIO: el navegador avisará. Entra con un nombre que esté en el certificado."
fi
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
rsync -a --delete --exclude .git --exclude venv --exclude datos --exclude tests \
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
arrancar_mysql() { # solo el servidor MySQL de este equipo que gestiona el instalador
  if hay_systemd; then systemctl enable --now mariadb >/dev/null 2>&1 || systemctl enable --now mysql >/dev/null 2>&1 || true
  else (service mariadb start || service mysql start) >/dev/null 2>&1 || true; fi
  for _ in $(seq 1 30); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
}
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
    # La contraseña puede llevar cualquier signo: se escribe codificada para que la URL sea válida.
    URL_BD=$(U="$MYSQL_USUARIO" C="$MYSQL_CLAVE" S="$MYSQL_SERVIDOR" B="$MYSQL_BASE" "$APP/venv/bin/python" -c '
from os import environ as e
from urllib.parse import quote
print("mysql+pymysql://%s:%s@%s/%s?charset=utf8mb4" % (quote(e["U"], ""), quote(e["C"], ""), e["S"], quote(e["B"], "")))')
    if [[ $MYSQL_EXISTENTE == 1 ]]; then NOTA_BD="base de datos ya existente (desinstalar.sh solo borra las tablas de la plataforma)"
    else
      arrancar_mysql
      HABIA=$(mysql_root -N -e "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name = '$MYSQL_BASE'" 2>/dev/null) \
        || error "no puedo entrar en MySQL como root para crear la base de datos. $AYUDA_MYSQL"
      if [[ $HABIA == 0 ]]; then NOTA_BD="base de datos creada por el instalador (desinstalar.sh --purgar la borra)"; else NOTA_BD="la base de datos ya estaba creada"; fi
    fi
  fi
  COOKIE=$([[ $HTTPS == no ]] && echo false || echo true)
  sed -e "s|^datos = .*|datos = \"$DATOS\"|" \
      -e "s|^cookie_segura = .*|cookie_segura = $COOKIE|" \
      -e "s|^trabajadores = .*|trabajadores = $TRABAJADORES|" \
      -e "s|^max_epocas = .*|max_epocas = $MAX_EPOCAS|" \
      -e "s|^cuota_proyecto_mb = .*|cuota_proyecto_mb = $CUOTA|" \
      -e "s|^max_entradas = .*|max_entradas = $PRUEBAS|" \
      "$APP/config.ejemplo.toml" > "$CONF.nuevo.tmp"
  # Lleva la contraseña de la base de datos: nunca legible por otros usuarios.
  install -m 600 "$CONF.nuevo.tmp" "$CONF.nuevo"; rm -f "$CONF.nuevo.tmp"
  if [[ -n $URL_BD ]]; then
    sed -i "s|^url = .*|url = \"$URL_BD\"|; s|^# *url = \"mysql.*|url = \"$URL_BD\"|" "$CONF.nuevo"
    sed -i "s|^prefijo = .*|prefijo = \"$MYSQL_PREFIJO\"|; s|^\[base_datos\]|&\n# instalar.sh: $NOTA_BD|" "$CONF.nuevo"
    grep -q "^url = \"mysql" "$CONF.nuevo" || error "no he podido escribir la base de datos en config.toml"
  fi
  chown "root:$USUARIO" "$CONF.nuevo"; chmod 640 "$CONF.nuevo"
  if [[ $BD == mysql && $MYSQL_EXISTENTE == 1 ]]; then
    # Se prueba antes de guardar la configuración: si algo está mal, basta con repetir el instalador.
    if PRUEBA=$(emml --config "$CONF.nuevo" probar-bd 2>&1); then bien "$PRUEBA"
    else rm -f "$CONF.nuevo"; error "no se puede usar la base de datos «$MYSQL_BASE» en $MYSQL_SERVIDOR con el usuario «$MYSQL_USUARIO».
$PRUEBA$([[ $PRUEBA != *"Pon un prefijo"* ]] || echo "
Con el instalador: repite la misma orden y añade --mysql-prefijo ml_")"; fi
  fi
  mv "$CONF.nuevo" "$CONF"
  bien "Configuración escrita en $CONF (perfil $PERFIL: $TRABAJADORES trabajadores, cuota $CUOTA MB)"
else
  info "Se conserva $CONF"
fi

# --- 6. Base de datos, administrador y redes preentrenadas -----------------------------------------------
paso "6/7 Base de datos, administrador y redes preentrenadas"
if [[ $BD == mysql && $MYSQL_EXISTENTE != 1 ]]; then
  URL_ACTUAL=$(grep -E '^url = "mysql' "$CONF" | sed 's/^url = "//; s/"$//')
  if [[ $URL_ACTUAL == *@localhost[/:]* ]]; then arrancar_mysql; fi
  # Si la conexión de config.toml ya funciona no hace falta root (se repite la instalación).
  if [[ $URL_ACTUAL == *@localhost[/:]* ]] && ! emml probar-bd >/dev/null 2>&1; then
    # Los datos salen de config.toml, con la contraseña descodificada y lista para ir entre comillas en SQL.
    { read -r MYSQL_USUARIO; read -r MYSQL_CLAVE; read -r MYSQL_BASE; } < <(U="$URL_ACTUAL" "$APP/venv/bin/python" -c '
from os import environ
from sqlalchemy.engine import make_url
u = make_url(environ["U"])
sql = lambda v: (v or "").replace("\\", "\\\\").replace(chr(39), chr(39) * 2)
print(sql(u.username), sql(u.password), u.database, sep="\n")')
    mysql_root <<SQL || error "no puedo entrar en MySQL como root para crear la base de datos. $AYUDA_MYSQL"
CREATE DATABASE IF NOT EXISTS \`$MYSQL_BASE\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$MYSQL_USUARIO'@'localhost' IDENTIFIED BY '$MYSQL_CLAVE';
CREATE USER IF NOT EXISTS '$MYSQL_USUARIO'@'127.0.0.1' IDENTIFIED BY '$MYSQL_CLAVE';
GRANT ALL PRIVILEGES ON \`$MYSQL_BASE\`.* TO '$MYSQL_USUARIO'@'localhost';
GRANT ALL PRIVILEGES ON \`$MYSQL_BASE\`.* TO '$MYSQL_USUARIO'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
    bien "Base de datos MySQL/MariaDB «$MYSQL_BASE» lista para el usuario $MYSQL_USUARIO"
  fi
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
      -e "s|@PUERTO@|$PUERTO_INTERNO|g" -e "s|@DOMINIO@|$DOMINIO|g" -e "s|@LISTEN@|$LISTEN|g" \
      -e "s|@PUERTO_WEB@|${PUERTO_SITIO:-}|g" -e "s|@CERTIFICADO@|$CERTIFICADO|g" -e "s|@CLAVE@|$CLAVE_CERTIFICADO|g" \
      -e "s|@OPCIONES@|dominio=$DOMINIO https=$HTTPS puerto-web=$PUERTO_WEB certificado=$CERTIFICADO clave=$CLAVE_CERTIFICADO|g" "$1" > "$2"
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

a2enmod -q proxy proxy_http headers rewrite expires >/dev/null
[[ $HTTPS == no ]] || a2enmod -q ssl >/dev/null
if [[ $HTTPS == autofirmado && ! -f $CERTIFICADO ]]; then
  install -d -m 750 -o root -g root "$CONF_DIR/tls"
  NOMBRES="DNS:$DOMINIO,DNS:localhost,IP:127.0.0.1"
  for ip in $(hostname -I 2>/dev/null); do [[ $ip == *:* ]] || NOMBRES+=",IP:$ip"; done
  openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$DOMINIO/O=EntrenaModelosML" \
    -addext "subjectAltName=$NOMBRES" -keyout "$CLAVE_CERTIFICADO" -out "$CERTIFICADO" 2>/dev/null
  chmod 600 "$CLAVE_CERTIFICADO"
  bien "Certificado autofirmado para $NOMBRES (10 años)"
fi
recargar_apache() { # sin cortar los demás sitios: solo se reinicia si estaba parado
  if hay_systemd; then systemctl enable apache2 >/dev/null 2>&1 || true; systemctl reload-or-restart apache2
  else apache2ctl graceful 2>/dev/null || apache2ctl start; fi
}
activar_sitio() { # plantilla. Si Apache no la acepta, deja todo como estaba.
  local antes="" revision
  if [[ -f $SITIO ]]; then antes=$(mktemp); cp -p "$SITIO" "$antes"; fi
  sustituir "$1" "$SITIO"
  if [[ $PUERTO_WEB != 443 ]]; then sed -i '/^# INICIO redirección/,/^# FIN redirección/d' "$SITIO"; fi
  a2ensite -q entrenamodelosml >/dev/null
  if ! revision=$(apache2ctl configtest 2>&1); then
    if [[ -n $antes ]]; then mv "$antes" "$SITIO"; else a2dissite -q entrenamodelosml >/dev/null; rm -f "$SITIO"; fi
    error "Apache no acepta la configuración de la plataforma; se ha quitado y los demás sitios siguen igual:
$revision"
  fi
  rm -f "$antes"
}
if [[ $APACHE_COMPARTIDO == no ]]; then a2dissite -q 000-default >/dev/null 2>&1 || true; fi
if [[ $HTTPS == no || $HTTPS == letsencrypt ]]; then
  # Con Let's Encrypt, primero el sitio en HTTP para que certbot pueda comprobar el dominio; certbot añade el HTTPS.
  PUERTO_SITIO=$([[ $HTTPS == no ]] && echo "$PUERTO_WEB" || echo 80)
  activar_sitio "$APP/instalacion/plantillas/apache-http.conf"
else
  PUERTO_SITIO=$PUERTO_WEB
  activar_sitio "$APP/instalacion/plantillas/apache-https.conf"
fi
recargar_apache
if [[ $HTTPS == letsencrypt ]]; then
  certbot --apache --non-interactive --agree-tos -m "$CORREO" -d "$DOMINIO" --redirect \
    || aviso "certbot no ha podido obtener el certificado (¿el dominio apunta a este servidor y el puerto 80 está abierto?). El sitio queda en HTTP."
  recargar_apache
fi
bien "Apache sirve la web en $URL_WEB/"

# Comprobación final: la API responde a través de Apache, con su nombre (otros sitios pueden responder a la IP).
responde() { curl -ks --noproxy '*' --max-time 5 --resolve "$DOMINIO:$PUERTO_WEB:127.0.0.1" "$URL_WEB/api/estado" 2>/dev/null | grep -q '"version"'; }
for _ in $(seq 1 30); do responde && break; sleep 1; done
if responde; then bien "La plataforma responde ($URL_WEB/api/estado)"
else aviso "la plataforma todavía no responde en $URL_WEB/api/estado; mira: journalctl -u entrenamodelosml-web"; fi

MINUTOS=$(( ($(date +%s) - INICIO + 59) / 60 ))
echo
echo "${VERDE}${NEGRITA}EntrenaModelosML está instalado${NORMAL} (en unos $MINUTOS min)."
echo "  Web:            $URL_WEB/"
if [[ $NUEVO_ADMIN == generada ]]; then
  echo "  Administrador:  $ADMIN   Contraseña: $CLAVE_ADMIN   (cámbiala al entrar)"
elif [[ $NUEVO_ADMIN == si ]]; then
  echo "  Administrador:  $ADMIN"
fi
echo "  Configuración:  $CONF"
echo "  Datos:          $DATOS"
[[ $APACHE_COMPARTIDO == no ]] || echo "  Los demás sitios de Apache siguen igual. Entra con esa dirección, no con la IP: los equipos del aula deben resolver el nombre $DOMINIO."
echo "  Copias:         sudo $APP/instalacion/copia.sh"
echo "  Actualizar:     sudo ./instalacion/actualizar.sh   (desde la carpeta de la versión nueva)"
[[ $HTTPS == autofirmado ]] && echo "  El certificado es autofirmado: el navegador pedirá aceptarlo la primera vez."
exit 0
