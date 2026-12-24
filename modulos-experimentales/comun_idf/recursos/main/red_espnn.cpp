// {{red.espnn}}
#include "red.h"

#include <cmath>

#include "esp_heap_caps.h"
#include "modelo.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#if __has_include("tensorflow/lite/micro/schema/schema_generated.h")
#include "tensorflow/lite/micro/schema/schema_generated.h"   // esp-tflite-micro 1.4
#else
#include "tensorflow/lite/schema/schema_generated.h"
#endif

extern const uint8_t modelo_tflite[];

static const size_t ARENA_MAXIMA = EMML_ARENA_KB * 1024;
static const size_t MARGEN_INTERNA = 64 * 1024;   // {{red.margen}}
static tflite::MicroInterpreter *interprete = nullptr;

static tflite::MicroInterpreter *crear(const tflite::MicroOpResolver &ops, size_t tam, uint32_t donde, uint8_t **arena) {
  *arena = (uint8_t *)heap_caps_aligned_alloc(16, tam, donde | MALLOC_CAP_8BIT);
  if (!*arena) return nullptr;
  auto *i = new tflite::MicroInterpreter(tflite::GetModel(modelo_tflite), ops, *arena, tam);
  if (i->AllocateTensors() == kTfLiteOk) return i;
  delete i;
  heap_caps_free(*arena);
  *arena = nullptr;
  return nullptr;
}

bool redIniciar() {
  if (tflite::GetModel(modelo_tflite)->version() != TFLITE_SCHEMA_VERSION) return false;
  static tflite::MicroMutableOpResolver<EMML_NUM_OPS> ops;
  EMML_OPS(ops);
  uint8_t *arena = nullptr;
  interprete = crear(ops, ARENA_MAXIMA, MALLOC_CAP_SPIRAM, &arena);
  if (!interprete) return false;
  // {{red.interna}}
  const size_t justa = (interprete->arena_used_bytes() + 1024 + 15) & ~(size_t)15;
  if (heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT) > justa + MARGEN_INTERNA) {
    uint8_t *arenaInterna = nullptr;
    tflite::MicroInterpreter *rapido = crear(ops, justa, MALLOC_CAP_INTERNAL, &arenaInterna);
    if (rapido) {
      delete interprete;
      heap_caps_free(arena);
      interprete = rapido;
    }
  }
  const TfLiteTensor *e = interprete->input(0), *s = interprete->output(0);
  return e->type == kTfLiteInt8 && s->type == kTfLiteInt8 && e->bytes == EMML_ENTRADA && s->bytes == EMML_CLASES;
}

bool redEjecutar(const float *x, float *prob) {
  TfLiteTensor *e = interprete->input(0);
  const float escala = 1.0f / e->params.scale;
  const int cero = e->params.zero_point;
  for (int i = 0; i < EMML_ENTRADA; i++) {
    const int q = (int)lroundf(x[i] * escala) + cero;
    e->data.int8[i] = (int8_t)(q < -128 ? -128 : (q > 127 ? 127 : q));
  }
  if (interprete->Invoke() != kTfLiteOk) return false;
  const TfLiteTensor *s = interprete->output(0);
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = (s->data.int8[c] - s->params.zero_point) * s->params.scale;
  return true;
}

size_t redMemoria() { return interprete ? interprete->arena_used_bytes() : 0; }
