#!/usr/bin/env bash
# Arranque de los contenedores de EntrenaModelosML.
#   web          servidor web (API y páginas) sin trabajadores: prepara la base de datos y el administrador
#   trabajador   trabajadores de la cola de entrenamiento
#   todo         web y trabajadores en un solo contenedor (para probar)
#   otra cosa    se pasa a la orden «entrenamodelosml» (p. ej. «copia crear», «recursos»)
set -euo pipefail
CONF=${ENTRENAMODELOSML_CONFIG:-/config/config.toml}

# Primera vez: config.toml a partir del ejemplo. Lo que va en variables de entorno (base de datos,
# trabajadores, cookie segura) manda sobre él, y los ajustes del panel mandan sobre los dos.
if [[ ! -f $CONF ]]; then
  sed -e 's|^datos = .*|datos = "/datos"|' /opt/entrenamodelosml/config.ejemplo.toml > "$CONF"
  echo "Creado $CONF a partir de config.ejemplo.toml"
fi

# Imagen sin GPU: que TensorFlow no busque CUDA (evita avisos en el registro).
[[ ${EMML_VARIANTE:-cpu} == gpu ]] || export CUDA_VISIBLE_DEVICES=-1

esperar_bd() { # La base de datos MySQL puede tardar en aceptar conexiones la primera vez.
  for i in $(seq 1 60); do
    entrenamodelosml bd-actualizar >/tmp/bd.log 2>&1 && { cat /tmp/bd.log; return 0; }
    (( i == 1 )) && echo "Esperando a la base de datos..."
    sleep 2
  done
  cat /tmp/bd.log >&2; echo "La base de datos no responde." >&2; exit 1
}

preparar() {
  esperar_bd
  if [[ -n ${EMML_ADMIN:-} && -n ${EMML_CLAVE_ADMIN:-} ]]; then
    ENTRENAMODELOSML_CLAVE_ADMIN="$EMML_CLAVE_ADMIN" entrenamodelosml crear-admin "$EMML_ADMIN" \
      --nombre "Administración" --si-no-existe
  fi
}

case "${1:-web}" in
  web)
    preparar
    exec entrenamodelosml servir --host 0.0.0.0 --puerto 8000 --sin-trabajadores
    ;;
  todo)
    preparar
    exec entrenamodelosml servir --host 0.0.0.0 --puerto 8000
    ;;
  trabajador)
    # La web ya ha preparado el esquema (docker compose espera a que esté sana).
    exec entrenamodelosml trabajador
    ;;
  *)
    exec entrenamodelosml "$@"
    ;;
esac
