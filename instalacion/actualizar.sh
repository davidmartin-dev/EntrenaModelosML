#!/usr/bin/env bash
# Actualiza una instalación clásica de EntrenaModelosML a la versión de esta carpeta.
#
#   git pull            (o git fetch --tags && git checkout vX.Y.Z, o descomprime la versión nueva)
#   sudo ./instalacion/actualizar.sh
#
# Hace una copia de seguridad, para los servicios, copia el programa nuevo, actualiza las
# dependencias de Python y el esquema de la base de datos, y vuelve a arrancar.
# No toca config.toml, los datos ni el sitio de Apache. Opciones:
#   --sin-copia    no hacer la copia de seguridad previa
#   --si           no preguntar
set -Eeuo pipefail
DIR="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
ORIGEN="$(cd "$DIR/.." && pwd)"
source "$DIR/comun.sh"
COPIA=1; SI=${EMML_SI:-0}
for o in "$@"; do case "$o" in
  --sin-copia) COPIA=0 ;; --si|-y) SI=1 ;;
  -h|--help|--ayuda) sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
  *) error "opción desconocida: $o" ;; esac; done
comprobar_root "$@"
comprobar_instalado
[[ $ORIGEN != "$APP" ]] || error "ejecútalo desde la carpeta de la versión nueva, no desde $APP"
[[ -f $ORIGEN/pyproject.toml && -d $ORIGEN/entrenamodelosml ]] || error "$ORIGEN no parece el código de EntrenaModelosML"
REGISTRO=/var/log/entrenamodelosml-instalacion.log
touch "$REGISTRO"; chmod 600 "$REGISTRO"
exec > >(tee -a "$REGISTRO") 2>&1
echo "Actualización de EntrenaModelosML — $(date)"

VIEJA=$("$APP/venv/bin/python" -c "import importlib.metadata as m; print(m.version('entrenamodelosml'))" 2>/dev/null || echo "?")
NUEVA=$(sed -n 's/^version = "\(.*\)"/\1/p' "$ORIGEN/pyproject.toml" | head -1)
info "Versión instalada: $VIEJA · versión nueva: $NUEVA"
if [[ $SI != 1 && -t 0 ]]; then
  read -r -p "    ¿Actualizar? [S/n]: " R; [[ ${R,,} != n* ]] || error "cancelado"
fi

if [[ $COPIA == 1 ]]; then
  paso "1/4 Copia de seguridad previa"
  emml copia crear | tail -1
fi

paso "2/4 Parando los servicios y copiando el programa"
arrancar_al_fallar
parar_servicios
# El venv no se toca (tiene también las dependencias de los módulos instalados desde el panel).
rsync -a --delete --exclude .git --exclude venv --exclude datos --exclude tests \
  --exclude '__pycache__' --exclude '*.pyc' --exclude node_modules --filter 'P venv/' "$ORIGEN"/ "$APP"/
chown -R root:root "$APP"; chown -R "$USUARIO:$USUARIO" "$APP/venv"
bien "Programa copiado en $APP"

paso "3/4 Dependencias de Python y base de datos"
# Mantiene los extras que había (redes con CPU o GPU).
EXTRA=""
if "$APP/venv/bin/pip" show tensorflow >/dev/null 2>&1; then EXTRA="[redes]"; fi
if "$APP/venv/bin/pip" show nvidia-cudnn-cu12 >/dev/null 2>&1; then EXTRA="[redes-gpu]"; fi
"$APP/venv/bin/pip" install -q --disable-pip-version-check -e "$APP$EXTRA"
chown -R "$USUARIO:$USUARIO" "$APP/venv"
bien "Dependencias al día${EXTRA:+ (con ${EXTRA//[\[\]]/})}"
emml bd-actualizar
bien "Esquema de la base de datos al día"

paso "4/4 Servicios"
PUERTO=$(sed -n 's/.*--puerto \([0-9]*\).*/\1/p' /etc/systemd/system/entrenamodelosml-web.service 2>/dev/null | head -1 || true)
PUERTO=${PUERTO:-8000}
for s in web trabajador; do
  sed -e "s|@APP@|$APP|g" -e "s|@CONF@|$CONF|g" -e "s|@DATOS@|$DATOS|g" -e "s|@USUARIO@|$USUARIO|g" \
      -e "s|@PUERTO@|$PUERTO|g" \
      "$APP/instalacion/plantillas/entrenamodelosml-$s.service" > "/tmp/emml-$s.service"
done
for s in web trabajador; do mv "/tmp/emml-$s.service" "/etc/systemd/system/entrenamodelosml-$s.service"; done
hay_systemd && systemctl daemon-reload
arrancar_servicios
trap - ERR
for _ in $(seq 1 30); do curl -sf "http://127.0.0.1:$PUERTO/api/estado" >/dev/null 2>&1 && break; sleep 1; done
echo
echo "${VERDE}${NEGRITA}EntrenaModelosML actualizado${NORMAL} ($VIEJA → $NUEVA)."
