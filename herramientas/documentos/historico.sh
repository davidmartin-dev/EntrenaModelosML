#!/bin/sh
# Guarda en docs/historico/ los PDF de la documentación de una versión ya publicada, a partir de su etiqueta.
# Uso: sh historico.sh ETIQUETA CARPETA [idiomas]     (p. ej. «sh historico.sh v2.1.2 v2.1»)
# Después hay que añadir la versión a la tabla de docs/historico/README.md.
set -e
[ $# -ge 2 ] || { sed -n '2,4p' "$0"; exit 2; }
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
copia=$(mktemp -d)
trap 'rm -rf "$copia"' EXIT
git -C "$raiz" archive "$1" | tar x -C "$copia"
DOCS="$copia/docs" SALIDA="$raiz/docs/historico/$2" REF="$1" VERSION="${1#v}" node "$aqui/pdf.mjs" "${3:-todos}"
