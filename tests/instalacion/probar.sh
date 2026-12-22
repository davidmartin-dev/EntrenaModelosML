#!/usr/bin/env bash
# Prueba instalar.sh en un Ubuntu 26.04 limpio dentro de un contenedor.
#   tests/instalacion/probar.sh sqlite|mysql [opciones de instalar.sh]
# Usa un sustituto de systemctl porque systemd no arranca en todos los anfitriones de Docker.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(cd "$AQUI/../.." && pwd)"
BD=${1:-sqlite}; shift || true
[[ -f $AQUI/systemctl3.py ]] || curl -fsSL -o "$AQUI/systemctl3.py" \
  https://raw.githubusercontent.com/gdraheim/docker-systemctl-replacement/master/files/docker/systemctl3.py
docker build -q -t emml/prueba-instalacion:26.04 "$AQUI" >/dev/null
docker rm -f "emml-prueba-$BD" >/dev/null 2>&1 || true
docker run -d --name "emml-prueba-$BD" --hostname aula-ml -v "$RAIZ":/src:ro emml/prueba-instalacion:26.04 >/dev/null
time docker exec "emml-prueba-$BD" /src/instalacion/instalar.sh --si --bd "$BD" --admin admin "$@"
echo "IP del contenedor: $(docker exec "emml-prueba-$BD" hostname -I)"
