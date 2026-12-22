#!/usr/bin/env bash
# Copias de seguridad de una instalación clásica de EntrenaModelosML.
#
#   sudo ./copia.sh                      crea una copia (base de datos + datos) en /var/lib/entrenamodelosml/copias
#   sudo ./copia.sh listar               lista las copias guardadas
#   sudo ./copia.sh restaurar ARCHIVO    restaura una copia (para los servicios y BORRA lo que haya ahora)
#   sudo ./copia.sh exportar DESTINO     crea una copia y la deja también en DESTINO (disco USB, NAS...)
#
# Para copias automáticas, el panel de administración tiene la opción de copia diaria; o añade a cron:
#   30 2 * * *  root  /opt/entrenamodelosml/instalacion/copia.sh >/dev/null
set -Eeuo pipefail
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/comun.sh"
comprobar_root "$@"
comprobar_instalado

ORDEN=${1:-crear}
case "$ORDEN" in
  crear)
    paso "Creando una copia de seguridad"
    # La copia es coherente con la plataforma en marcha: lee todo en una transacción.
    emml copia crear
    ;;
  listar)
    emml copia listar
    ;;
  exportar)
    DESTINO=${2:?indica la carpeta de destino: copia.sh exportar /media/usb}
    [[ -d $DESTINO ]] || error "no existe la carpeta $DESTINO"
    paso "Creando una copia de seguridad y llevándola a $DESTINO"
    SALIDA=$(emml copia crear | tee /dev/stderr | grep -o '/[^ ]*\.zip' | tail -1)
    [[ -f $SALIDA ]] || error "no se ha encontrado la copia creada"
    cp "$SALIDA" "$DESTINO/"
    bien "Copia exportada: $DESTINO/$(basename "$SALIDA")"
    ;;
  restaurar)
    ARCHIVO=${2:?indica la copia: copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip (mira «copia.sh listar»)}
    if [[ -f $ARCHIVO && $ARCHIVO != "$DATOS"/copias/* ]]; then
      # Una copia traída de fuera: se pone en la carpeta de copias para que el servicio pueda leerla.
      install -d -o "$USUARIO" -g "$USUARIO" -m 750 "$DATOS/copias"
      install -o "$USUARIO" -g "$USUARIO" -m 640 "$ARCHIVO" "$DATOS/copias/"
      ARCHIVO=$(basename "$ARCHIVO")
    fi
    echo "${AMARILLO}Se borrarán los proyectos, cuentas y modelos actuales y se pondrán los de la copia.${NORMAL}"
    if [[ ${EMML_SI:-0} != 1 ]]; then
      read -r -p "¿Seguro? Escribe «restaurar» para seguir: " R
      [[ $R == restaurar ]] || error "cancelado"
    fi
    paso "Restaurando $ARCHIVO"
    arrancar_al_fallar
    parar_servicios
    emml copia restaurar "$(basename "$ARCHIVO")" --forzar
    emml bd-actualizar
    arrancar_servicios
    bien "Copia restaurada"
    ;;
  -h|--help|--ayuda) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//' ;;
  *) error "orden desconocida: $ORDEN (crear, listar, exportar, restaurar)" ;;
esac
