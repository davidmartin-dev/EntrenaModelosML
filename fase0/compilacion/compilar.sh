#!/usr/bin/env bash
# Compila los sketches de la fase 0 con arduino-cli y muestra flash y RAM.
# Requisitos: arduino-cli 1.x con los núcleos esp32:esp32 (3.x) y arduino:renesas_uno,
# y la librería Chirale_TensorFlowLite. Uso: ./compilar.sh RUTA/model_data.h
# (model_data.h lo genera ../imagen_micro/prueba_imagen.py en imagen_micro/salida/mobilenet_96_model_data.h).
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
MODELO="${1:?Indica la ruta de model_data.h}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# arduino-cli exige que la carpeta del sketch se llame como el .ino.
mkdir -p "$TMP/arduino_ejemplo"
cp "$AQUI/../texto_clasico/arduino_ejemplo.ino" "$AQUI/../texto_clasico/clasificador_texto.h" "$TMP/arduino_ejemplo/"
cp "$AQUI/../texto_clasico/modelo_regresion_logistica.h" "$TMP/arduino_ejemplo/modelo_texto.h"
cp -r "$AQUI/../imagen_micro/sketch_esp32s3_camara" "$AQUI/../imagen_micro/sketch_prueba_inferencia" "$TMP/"
cp "$MODELO" "$TMP/sketch_esp32s3_camara/model_data.h"
cp "$MODELO" "$TMP/sketch_prueba_inferencia/model_data.h"

compilar() {  # placa sketch
  echo "== $2 en $1"
  arduino-cli compile -b "$1" ${EXTRA_PROPS:-} "$TMP/$2" 2>&1 | grep -iE "sketch uses|global variables|error" || true
}

compilar arduino:renesas_uno:minima arduino_ejemplo
compilar arduino:renesas_uno:unor4wifi arduino_ejemplo
compilar esp32:esp32:esp32s3 arduino_ejemplo
compilar esp32:esp32:XIAO_ESP32S3:PSRAM=opi sketch_esp32s3_camara
compilar esp32:esp32:XIAO_ESP32S3:PSRAM=opi sketch_prueba_inferencia
compilar esp32:esp32:esp32p4:PSRAM=enabled sketch_prueba_inferencia
compilar esp32:esp32:esp32p4:PSRAM=enabled,FlashSize=16M,PartitionScheme=app3M_fat9M_16MB sketch_prueba_inferencia
