# Rutas y utilidades compartidas por actualizar.sh, copia.sh y desinstalar.sh.
# (instalar.sh lleva las suyas para poder ejecutarse sin nada más.)
APP=${EMML_APP:-/opt/entrenamodelosml}
CONF_DIR=/etc/entrenamodelosml
CONF="$CONF_DIR/config.toml"
DATOS=/var/lib/entrenamodelosml
USUARIO=entrenamodelosml
SERVICIOS=(entrenamodelosml-trabajador entrenamodelosml-web)
SIN_SYSTEMD=${EMML_SIN_SYSTEMD:-0}

VERDE=$'\e[32m'; AMARILLO=$'\e[33m'; ROJO=$'\e[31m'; NEGRITA=$'\e[1m'; NORMAL=$'\e[0m'
[[ -t 1 ]] || { VERDE=; AMARILLO=; ROJO=; NEGRITA=; NORMAL=; }
paso()  { echo; echo "${NEGRITA}==> $*${NORMAL}"; }
info()  { echo "    $*"; }
bien()  { echo "    ${VERDE}✓${NORMAL} $*"; }
aviso() { echo "    ${AMARILLO}!${NORMAL} $*"; }
error() { echo "${ROJO}ERROR:${NORMAL} $*" >&2; exit 1; }

como_usuario() { runuser -u "$USUARIO" -- env ENTRENAMODELOSML_CONFIG="$CONF" HOME="$DATOS" "$@"; }
emml() { como_usuario "$APP/venv/bin/entrenamodelosml" "$@"; }
hay_systemd() { [[ $SIN_SYSTEMD != 1 ]] && command -v systemctl >/dev/null && { [[ -d /run/systemd/system ]] || systemctl --version >/dev/null 2>&1; }; }

comprobar_root() { [[ $EUID -eq 0 ]] || error "ejecútalo como administrador: sudo $0 $*"; }
comprobar_instalado() {
  [[ -x $APP/venv/bin/entrenamodelosml && -f $CONF ]] \
    || error "EntrenaModelosML no está instalado en $APP (falta el programa o $CONF). Usa instalar.sh."
}

# Servicios: parar antes de tocar datos o programa y volver a arrancar después.
parar_servicios() {
  if hay_systemd; then
    systemctl stop "${SERVICIOS[@]}" 2>/dev/null || true
    bien "Servicios parados"
  else
    aviso "sin systemd: para tú los procesos «entrenamodelosml servir/trabajador» si están en marcha"
  fi
}
arrancar_servicios() {
  if hay_systemd; then
    systemctl start entrenamodelosml-web entrenamodelosml-trabajador
    bien "Servicios en marcha"
  fi
}
# Si algo falla con los servicios parados, se vuelven a arrancar para no dejar la plataforma caída.
arrancar_al_fallar() { trap 'echo "${ROJO}Se ha detenido; mira el mensaje de arriba.${NORMAL}" >&2; arrancar_servicios || true' ERR; }
