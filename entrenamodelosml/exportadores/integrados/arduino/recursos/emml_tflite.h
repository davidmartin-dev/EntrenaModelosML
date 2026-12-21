// EntrenaModelosML: red int8 con TensorFlow Lite para microcontroladores.
// Necesita la librería Chirale_TensorFlowLite (gestor de librerías de Arduino IDE).
// La memoria de trabajo («arena») va en la PSRAM si la placa la tiene.
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
#pragma once
#include <Chirale_TensorFlowLite.h>
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"
#if defined(ESP32)
#include "esp_heap_caps.h"
#endif

namespace emml {
namespace tfl {

static tflite::MicroInterpreter* interprete = nullptr;

inline size_t arenaUsada() { return interprete ? interprete->arena_used_bytes() : 0; }

static bool iniciar(const char** error) {
  if (interprete) return true;
  const tflite::Model* modelo = tflite::GetModel(EMML_TFLITE_DATOS);
  if (modelo->version() != TFLITE_SCHEMA_VERSION) { *error = "modelo .tflite incompatible"; return false; }
  static tflite::MicroMutableOpResolver<EMML_TFLITE_NUM_OPS> ops;
  EMML_TFLITE_OPS(ops);
  // Arena: la mayor de EMML_ARENA_KB en PSRAM; si no hay PSRAM, en la RAM interna.
  size_t tam = EMML_ARENA_KB * 1024;
  uint8_t* arena = nullptr;
#if defined(ESP32)
  arena = (uint8_t*)heap_caps_aligned_alloc(16, tam, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!arena) arena = (uint8_t*)heap_caps_aligned_alloc(16, tam, MALLOC_CAP_8BIT);
#else
  arena = (uint8_t*)malloc(tam);
#endif
  if (!arena) { *error = "no hay memoria para el modelo (activa la PSRAM en Herramientas)"; return false; }
  static tflite::MicroInterpreter i(modelo, ops, arena, tam);
  if (i.AllocateTensors() != kTfLiteOk) { *error = "el modelo no cabe en la memoria de trabajo"; return false; }
  interprete = &i;
  return true;
}

// Cuantiza los rasgos, ejecuta la red y devuelve las probabilidades.
static bool ejecutar(const float* x, int n, float* prob, int clases) {
  if (!interprete) return false;
  TfLiteTensor* e = interprete->input(0);
  if (e->type == kTfLiteInt8) {
    float s = e->params.scale;
    int z = e->params.zero_point;
    for (int i = 0; i < n; i++) {
      long q = lroundf(x[i] / s) + z;
      e->data.int8[i] = (int8_t)(q < -128 ? -128 : (q > 127 ? 127 : q));
    }
  } else {
    for (int i = 0; i < n; i++) e->data.f[i] = x[i];
  }
  if (interprete->Invoke() != kTfLiteOk) return false;
  TfLiteTensor* o = interprete->output(0);
  for (int c = 0; c < clases; c++)
    prob[c] = o->type == kTfLiteInt8 ? (o->data.int8[c] - o->params.zero_point) * o->params.scale : o->data.f[c];
  return true;
}

}  // namespace tfl
}  // namespace emml
