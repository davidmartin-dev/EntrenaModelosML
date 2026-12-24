// {{red.espdl}}
#include "red.h"

#include <cmath>
#include <cstring>

#include "dl_model_base.hpp"
#include "esp_heap_caps.h"
#include "modelo.h"

#if CONFIG_IDF_TARGET_ESP32S3
// {{red.fpu}}
__attribute__((constructor(101))) static void activarFpu() {
  const unsigned todos = 0xff;
  __asm__ volatile("wsr %0, cpenable\n rsync" : : "r"(todos));
}
#endif

extern const uint8_t modelo_espdl[] asm("_binary_modelo_espdl_start");

static dl::Model *modelo = nullptr;
static dl::TensorBase *entrada = nullptr;    // {{red.entrada}}
static dl::TensorBase *salida = nullptr;
static dl::TensorBase *entradaReal = nullptr;
static dl::TensorBase *salidaReal = nullptr;
static size_t memoria = 0;

bool redIniciar() {
  const size_t antes = heap_caps_get_free_size(MALLOC_CAP_8BIT);
  modelo = new dl::Model((const char *)modelo_espdl, fbs::MODEL_LOCATION_IN_FLASH_RODATA);
  if (modelo->get_inputs().empty() || modelo->get_outputs().empty()) return false;
  entrada = modelo->get_inputs().begin()->second;
  salida = modelo->get_outputs().begin()->second;
  entradaReal = new dl::TensorBase(entrada->shape, nullptr, 0, dl::DATA_TYPE_FLOAT);
  salidaReal = new dl::TensorBase(salida->shape, nullptr, 0, dl::DATA_TYPE_FLOAT);
  memoria = antes - heap_caps_get_free_size(MALLOC_CAP_8BIT);
  return entradaReal->size == EMML_ENTRADA && salidaReal->size == EMML_CLASES;
}

bool redEjecutar(const float *x, float *prob) {
  memcpy(entradaReal->data, x, sizeof(float) * EMML_ENTRADA);
  entrada->assign(entradaReal);          // {{red.cuantizar}}
  modelo->run();
  salidaReal->assign(salida);
  const float *y = (const float *)salidaReal->data;
#if EMML_SOFTMAX_EN_PLACA
  float maximo = y[0], suma = 0;
  for (int c = 1; c < EMML_CLASES; c++) maximo = y[c] > maximo ? y[c] : maximo;
  for (int c = 0; c < EMML_CLASES; c++) { prob[c] = expf(y[c] - maximo); suma += prob[c]; }
  for (int c = 0; c < EMML_CLASES; c++) prob[c] /= suma;
#else
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = y[c];
#endif
  return true;
}

size_t redMemoria() { return memoria; }
