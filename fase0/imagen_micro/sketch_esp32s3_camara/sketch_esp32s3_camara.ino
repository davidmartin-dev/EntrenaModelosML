// EntrenaModelosML - clasificador de imágenes para ESP32-S3 con cámara.
// Probado en compilación (pendiente en placa): XIAO ESP32S3 Sense (OV2640/OV3660).
// Requisitos (Arduino IDE 2):
//   - Placa: "esp32" de Espressif (3.x). Herramientas > PSRAM: "OPI PSRAM".
//   - Librería: Chirale_TensorFlowLite (gestor de librerías).
// El modelo (model_data.h) lo genera la plataforma: MobileNetV2 0.35, 96x96 RGB, int8.

#include <Chirale_TensorFlowLite.h>
#include "esp_camera.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "model_data.h"     // modelo_tflite[] y modelo_tflite_len
#include "clases.h"         // NUM_CLASES y NOMBRES_CLASES[]
#include "camara_xiao_esp32s3.h"

constexpr int LADO = 96;
constexpr size_t TAM_ARENA = 600 * 1024;   // en PSRAM; la plataforma ajustará el valor por modelo
static uint8_t* arena = nullptr;
static tflite::MicroInterpreter* interprete = nullptr;
static TfLiteTensor* entrada = nullptr;
static TfLiteTensor* salida = nullptr;

void setup() {
  Serial.begin(115200);
  delay(1000);
  if (!iniciarCamara()) { Serial.println("Error al iniciar la cámara"); while (true) delay(1000); }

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
  static tflite::MicroInterpreter i(modelo, resolvedor, arena, TAM_ARENA);
  interprete = &i;
  if (interprete->AllocateTensors() != kTfLiteOk) { Serial.println("Memoria insuficiente para el modelo"); while (true) delay(1000); }
  entrada = interprete->input(0);
  salida = interprete->output(0);
  Serial.printf("Modelo cargado. Memoria usada: %u KB\n", (unsigned)(interprete->arena_used_bytes() / 1024));
}

// Recorte cuadrado centrado y reducción por vecino más cercano a 96x96 (RGB565 -> RGB int8).
static void prepararEntrada(const camera_fb_t* fb) {
  const float escala = entrada->params.scale;
  const int cero = entrada->params.zero_point;
  const int lado = min(fb->width, fb->height);
  const int x0 = (fb->width - lado) / 2, y0 = (fb->height - lado) / 2;
  int8_t* dst = entrada->data.int8;
  for (int y = 0; y < LADO; y++) {
    for (int x = 0; x < LADO; x++) {
      int sx = x0 + x * lado / LADO, sy = y0 + y * lado / LADO;
      const uint8_t* p = fb->buf + 2 * (sy * fb->width + sx);
      uint16_t v = (p[0] << 8) | p[1];
      uint8_t rgb[3] = {(uint8_t)((v >> 8) & 0xF8), (uint8_t)((v >> 3) & 0xFC), (uint8_t)((v << 3) & 0xF8)};
      for (int c = 0; c < 3; c++) {
        int q = (int)lroundf(rgb[c] / escala) + cero;
        *dst++ = (int8_t)constrain(q, -128, 127);
      }
    }
  }
}

void loop() {
  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) return;
  prepararEntrada(fb);
  esp_camera_fb_return(fb);

  uint32_t t0 = millis();
  if (interprete->Invoke() != kTfLiteOk) return;
  uint32_t ms = millis() - t0;

  int mejor = 0;
  float conf[NUM_CLASES];
  for (int c = 0; c < NUM_CLASES; c++) {
    conf[c] = (salida->data.int8[c] - salida->params.zero_point) * salida->params.scale;
    if (conf[c] > conf[mejor]) mejor = c;
  }
  Serial.printf("%s (%.0f %%) en %u ms\n", NOMBRES_CLASES[mejor], conf[mejor] * 100, (unsigned)ms);
  // Aquí el alumnado añade su código: encender un LED, mover un servo...
  delay(200);
}
