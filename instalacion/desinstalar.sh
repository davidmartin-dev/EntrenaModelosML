#!/usr/bin/env bash
# Desinstala EntrenaModelosML (instalación clásica).
#
#   sudo ./desinstalar.sh             quita el programa, los servicios y el sitio de Apache;
#                                     CONSERVA los datos, las copias, config.toml y la base de datos
#   sudo ./desinstalar.sh --purgar    además BORRA datos, copias, configuración, base de datos MySQL
#                                     y el usuario de sistema (no se puede deshacer)
#   --si                              no preguntar
#
# No desinstala los paquetes del sistema (Apache, ffmpeg, MariaDB...), que pueden usar otros programas.
set -Eeuo pipefail
source "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/comun.sh"
PURGAR=0; SI=${EMML_SI:-0}
for o in "$@"; do case "$o" in
  --purgar) PURGAR=1 ;; --si|-y) SI=1 ;;
  -h|--help|--ayuda) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
  *) error "opción desconocida: $o" ;; esac; done
comprobar_root "$@"

if [[ $SI != 1 ]]; then
  if [[ $PURGAR == 1 ]]; then
    echo "${ROJO}Se BORRARÁN todos los proyectos, modelos, cuentas, copias y la configuración.${NORMAL}"
    read -r -p "Escribe «borrar todo» para seguir: " R; [[ $R == "borrar todo" ]] || error "cancelado"
  else
    read -r -p "¿Desinstalar EntrenaModelosML? Los datos se conservan. [s/N]: " R; [[ ${R,,} == s* ]] || error "cancelado"
  fi
fi

# Antes de borrar el programa, anota la base de datos MySQL (para --purgar).
URL_BD=$(sed -n 's/^url = "\(mysql.*\)"/\1/p' "$CONF" 2>/dev/null | head -1 || true)

paso "Servicios"
if hay_systemd; then
  systemctl disable --now "${SERVICIOS[@]}" >/dev/null 2>&1 || true
fi
rm -f /etc/systemd/system/entrenamodelosml-web.service /etc/systemd/system/entrenamodelosml-trabajador.service
hay_systemd && systemctl daemon-reload || true
bien "Servicios quitados"

paso "Sitio de Apache"
if [[ -f /etc/apache2/sites-available/entrenamodelosml.conf ]]; then
  a2dissite -q entrenamodelosml >/dev/null 2>&1 || true
  rm -f /etc/apache2/sites-available/entrenamodelosml.conf /etc/apache2/sites-available/entrenamodelosml-le-ssl.conf
  a2ensite -q 000-default >/dev/null 2>&1 || true
  if hay_systemd; then systemctl reload apache2 2>/dev/null || true; else apache2ctl graceful 2>/dev/null || true; fi
  bien "Sitio quitado (vuelve el sitio por defecto de Apache)"
fi

paso "Programa"
rm -rf "$APP"
bien "Borrado $APP"

if [[ $PURGAR == 1 ]]; then
  paso "Datos, configuración y base de datos"
  if [[ -n $URL_BD ]] && command -v mysql >/dev/null; then
    BASE=$(echo "$URL_BD" | sed -n 's|.*/\([^/?]*\)\(?.*\)\{0,1\}$|\1|p')
    USU=$(echo "$URL_BD" | sed -n 's|.*://\([^:@]*\).*|\1|p')
    if [[ -n $BASE ]] && mysql -e "DROP DATABASE IF EXISTS \`$BASE\`; DROP USER IF EXISTS '$USU'@'localhost'; DROP USER IF EXISTS '$USU'@'127.0.0.1';" 2>/dev/null; then
      bien "Base de datos MySQL «$BASE» y usuario «$USU» borrados"
    else
      aviso "no he podido borrar la base de datos MySQL «$BASE»; bórrala a mano"
    fi
  fi
  rm -rf "$DATOS" "$CONF_DIR"
  userdel "$USUARIO" 2>/dev/null || true
  bien "Borrados $DATOS, $CONF_DIR y el usuario $USUARIO"
else
  info "Se conservan $DATOS (proyectos y copias en $DATOS/copias), $CONF_DIR y la base de datos."
  info "Para volver a instalar con esos datos: sudo ./instalacion/instalar.sh"
fi
echo
echo "${VERDE}${NEGRITA}EntrenaModelosML desinstalado.${NORMAL}"
