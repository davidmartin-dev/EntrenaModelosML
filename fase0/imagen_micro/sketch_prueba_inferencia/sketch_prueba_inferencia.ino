// EntrenaModelosML - prueba de inferencia sin cámara (ESP32-S3 y ESP32-P4).
// Ejecuta el mismo modelo que sketch_esp32s3_camara con una imagen sintética
// y escribe por el monitor serie (115200) el tiempo por inferencia y la memoria
// de la arena. Sirve para medir placas sin cámara compatible con esp_camera
// (el ESP32-P4 usa cámaras MIPI-CSI, que esp_camera no admite).
// Requisitos: núcleo "esp32" 3.x con PSRAM activada y la librería Chirale_TensorFlowLite.
// Copia aquí el mismo model_data.h que en sketch_esp32s3_camara (no está en git).

#include <Chirale_TensorFlowLite.h>
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "model_data.h"     // modelo_tflite[] y modelo_tflite_len
#include "clases.h"         // NUM_CLASES y NOMBRES_CLASES[]

constexpr size_t TAM_ARENA = 600 * 1024;
static uint8_t* arena = nullptr;
static tflite::MicroInterpreter* interprete = nullptr;

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.printf("PSRAM: %u KB libres\n", (unsigned)(ESP.getFreePsram() / 1024));

  const tflite::Model* modelo = tflite::GetModel(modelo_tflite);
  static tflite::MicroMutableOpResolver<7> resolvedor;
  resolvedor.AddConv2D();
  resolvedor.AddDepthwiseConv2D();
  resolvedor.AddAdd();
  resolvedor.AddMul();
  resolvedor.AddMean();
  resolvedor.AddFullyConnected();
  resolvedor.AddSoftmax();

  arena = (uint8_t*)heap_caps_malloc(TAM_ARENA, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!arena) { Serial.println("Sin PSRAM: activa PSRAM en Herramientas"); while (true) delay(1000); }
  static tflite::MicroInterpreter i(modelo, resolvedor, arena, TAM_ARENA);
  interprete = &i;
  if (interprete->AllocateTensors() != kTfLiteOk) { Serial.println("Memoria insuficiente para el modelo"); while (true) delay(1000); }
  Serial.printf("Arena usada: %u KB\n", (unsigned)(interprete->arena_used_bytes() / 1024));
}

void loop() {
  static uint32_t n = 0;
  TfLiteTensor* entrada = interprete->input(0);
  for (size_t k = 0; k < entrada->bytes; k++) entrada->data.int8[k] = (int8_t)((k * 7 + n) & 0x7F);

  uint32_t t0 = micros();
  if (interprete->Invoke() != kTfLiteOk) { Serial.println("Error en Invoke"); delay(1000); return; }
  uint32_t us = micros() - t0;

  TfLiteTensor* salida = interprete->output(0);
  int mejor = 0;
  for (int c = 1; c < NUM_CLASES; c++) if (salida->data.int8[c] > salida->data.int8[mejor]) mejor = c;
  Serial.printf("Inferencia %u: %.1f ms (clase %s)\n", (unsigned)++n, us / 1000.0f, NOMBRES_CLASES[mejor]);
  delay(500);
}
