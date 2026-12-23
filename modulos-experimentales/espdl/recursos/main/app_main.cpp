// {{programa.cabecera}}
// {{programa.licencia}}
//
// {{programa.protocolo}}
//   #IMG <n>\n + n bytes  ->  #RESULTADO <clase> <p0> <p1> ...
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "dl_model_base.hpp"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "modelo.h"

#if CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG
#include "driver/usb_serial_jtag.h"
#include "driver/usb_serial_jtag_vfs.h"
#else
#include "driver/uart.h"
#include "driver/uart_vfs.h"
#endif

#if EMML_CAMARA
#include "esp_camera.h"
#endif

extern const uint8_t modelo_espdl[] asm("_binary_modelo_espdl_start");

static dl::Model *modelo = nullptr;
static dl::TensorBase *entrada = nullptr;    // {{programa.entrada}}
static dl::TensorBase *salida = nullptr;
static dl::TensorBase *entradaReal = nullptr;
static dl::TensorBase *salidaReal = nullptr;
static uint8_t *pixeles = nullptr;           // EMML_LADO x EMML_LADO x EMML_CANALES
static float prob[EMML_CLASES];

// --- {{programa.puerto}} ---------------------------------------------------------------
#if CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG
static void iniciarPuerto() {
  usb_serial_jtag_driver_config_t c = USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT();
  c.rx_buffer_size = 8192;
  usb_serial_jtag_driver_install(&c);
  usb_serial_jtag_vfs_use_driver();
}
static int leerPuerto(uint8_t *b, int n, TickType_t espera) { return usb_serial_jtag_read_bytes(b, n, espera); }
#else
static void iniciarPuerto() {
  uart_driver_install((uart_port_t)CONFIG_ESP_CONSOLE_UART_NUM, 16384, 0, 0, nullptr, 0);
  uart_vfs_dev_use_driver(CONFIG_ESP_CONSOLE_UART_NUM);
}
static int leerPuerto(uint8_t *b, int n, TickType_t espera) {
  return uart_read_bytes((uart_port_t)CONFIG_ESP_CONSOLE_UART_NUM, b, n, espera);
}
#endif

// {{programa.leer_linea}}
static int leerLinea(char *linea, int max, TickType_t espera) {
  int n = 0;
  uint8_t c;
  while (leerPuerto(&c, 1, espera) == 1) {
    if (c == '\n') { linea[n] = 0; return n; }
    if (c != '\r' && n < max - 1) linea[n++] = (char)c;
  }
  linea[n] = 0;
  return n ? n : -1;
}

static bool leerBytes(uint8_t *b, int n) {
  int hechos = 0;
  while (hechos < n) {
    int r = leerPuerto(b + hechos, n - hechos, pdMS_TO_TICKS(2000));
    if (r <= 0) return false;
    hechos += r;
  }
  return true;
}

// --- {{programa.reconocer}} ------------------------------------------------------------
// {{programa.normalizar}}
static int reconocer(int64_t *us) {
  const int64_t t0 = esp_timer_get_time();
  float *x = (float *)entradaReal->data;
  const int n = EMML_LADO * EMML_LADO * EMML_CANALES;
  for (int i = 0; i < n; i++) x[i] = pixeles[i] * EMML_ESCALA + EMML_DESPLAZAMIENTO;
  entrada->assign(entradaReal);          // {{programa.cuantizar}}
  modelo->run();
  salidaReal->assign(salida);
  const float *y = (const float *)salidaReal->data;
  int mejor = 0;
#if EMML_SOFTMAX_EN_PLACA
  float maximo = y[0];
  for (int c = 1; c < EMML_CLASES; c++) maximo = y[c] > maximo ? y[c] : maximo;
  float suma = 0;
  for (int c = 0; c < EMML_CLASES; c++) { prob[c] = expf(y[c] - maximo); suma += prob[c]; }
  for (int c = 0; c < EMML_CLASES; c++) prob[c] /= suma;
#else
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = y[c];
#endif
  for (int c = 1; c < EMML_CLASES; c++) if (prob[c] > prob[mejor]) mejor = c;
  *us = esp_timer_get_time() - t0;
  return mejor;
}

static void mostrar(int clase, int64_t us, bool paraOrdenador) {
  if (paraOrdenador) {  // {{programa.para_ordenador}}
    printf("#RESULTADO %d", clase);
    for (int c = 0; c < EMML_CLASES; c++) printf(" %.6f", prob[c]);
    printf("\n");
  }
  printf("{{programa.clase}}: %s (%.1f %%), %.2f ms\n", EMML_NOMBRES[clase], prob[clase] * 100, us / 1000.0);
  for (int c = 0; c < EMML_CLASES; c++) printf("    %s: %.1f %%\n", EMML_NOMBRES[c], prob[c] * 100);
  fflush(stdout);
}

#if EMML_CAMARA
// --- {{programa.camara}} ---------------------------------------------------------------
static bool iniciarCamara() {
  camera_config_t c = {};
  EMML_PINES_CAMARA(c);
  c.xclk_freq_hz = 20000000;
  c.ledc_timer = LEDC_TIMER_0;
  c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_RGB565;
  c.frame_size = FRAMESIZE_QVGA;  // 320 x 240
  c.fb_count = 1;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  return esp_camera_init(&c) == ESP_OK;
}

// {{programa.recortar}}
static bool leerCamara() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) return false;
  const int lado = EMML_LADO;
  const int corte = fb->width < fb->height ? fb->width : fb->height;
  const int x0 = (fb->width - corte) / 2, y0 = (fb->height - corte) / 2;
  uint8_t *p8 = pixeles;
  for (int y = 0; y < lado; y++) {
    int ya = y0 + y * corte / lado, yb = y0 + (y + 1) * corte / lado;
    for (int x = 0; x < lado; x++) {
      int xa = x0 + x * corte / lado, xb = x0 + (x + 1) * corte / lado;
      uint32_t r = 0, g = 0, b = 0, n = 0;
      for (int sy = ya; sy < yb; sy++)
        for (int sx = xa; sx < xb; sx++) {
          const uint8_t *p = fb->buf + 2 * (sy * fb->width + sx);
          uint16_t v = (p[0] << 8) | p[1];
          r += ((v >> 11) & 0x1F) * 255 / 31;
          g += ((v >> 5) & 0x3F) * 255 / 63;
          b += (v & 0x1F) * 255 / 31;
          n++;
        }
      r /= n; g /= n; b /= n;
      if (EMML_CANALES == 1) {
        *p8++ = (uint8_t)((r * 19595 + g * 38470 + b * 7471 + 0x8000) >> 16);
      } else {
        *p8++ = r; *p8++ = g; *p8++ = b;
      }
    }
  }
  esp_camera_fb_return(fb);
  return true;
}
#endif

extern "C" void app_main(void) {
  iniciarPuerto();
  modelo = new dl::Model((const char *)modelo_espdl, fbs::MODEL_LOCATION_IN_FLASH_RODATA);
  entrada = modelo->get_inputs().begin()->second;
  salida = modelo->get_outputs().begin()->second;
  entradaReal = new dl::TensorBase(entrada->shape, nullptr, 0, dl::DATA_TYPE_FLOAT);
  salidaReal = new dl::TensorBase(salida->shape, nullptr, 0, dl::DATA_TYPE_FLOAT);
  pixeles = (uint8_t *)heap_caps_malloc(EMML_LADO * EMML_LADO * EMML_CANALES, MALLOC_CAP_8BIT);
  printf("\n%s: {{programa.listo}}\n", EMML_PROYECTO);
  printf("{{programa.clases}}: ");
  for (int c = 0; c < EMML_CLASES; c++) printf(c ? ", %s" : "%s", EMML_NOMBRES[c]);
  printf("\n{{programa.memoria}}: %u KB\n", (unsigned)(heap_caps_get_free_size(MALLOC_CAP_8BIT) / 1024));
#if EMML_CAMARA
  if (!iniciarCamara()) printf("#ERROR {{programa.sin_camara}}\n");
#endif
  fflush(stdout);

  static char linea[64];
  for (;;) {
#if EMML_CAMARA
    // {{programa.camara_cada}}
    if (leerLinea(linea, sizeof linea, pdMS_TO_TICKS(EMML_CADA_MS)) < 0) {
      int64_t us;
      if (leerCamara()) mostrar(reconocer(&us), us, false);
      continue;
    }
#else
    if (leerLinea(linea, sizeof linea, portMAX_DELAY) < 0) continue;
#endif
    if (strncmp(linea, "#IMG ", 5) == 0) {
      const int n = atoi(linea + 5);
      if (n != EMML_LADO * EMML_LADO * EMML_CANALES) {
        printf("#ERROR {{programa.tamano_imagen}} %d\n", EMML_LADO * EMML_LADO * EMML_CANALES);
        fflush(stdout);
        continue;
      }
      if (!leerBytes(pixeles, n)) {
        printf("#ERROR {{programa.imagen_cortada}}\n");
        fflush(stdout);
        continue;
      }
      int64_t us;
      int clase = reconocer(&us);
      mostrar(clase, us, true);
    } else if (linea[0]) {
      printf("{{programa.ayuda}}\n");
      fflush(stdout);
    }
  }
}
