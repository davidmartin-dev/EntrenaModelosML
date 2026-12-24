// {{programa.cabecera}}
// {{programa.licencia}}
//
// {{programa.protocolo}}
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "modelo.h"
#include "red.h"

#if CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG
#include "driver/usb_serial_jtag.h"
#include "driver/usb_serial_jtag_vfs.h"
#else
#include "driver/uart.h"
#include "driver/uart_vfs.h"
#endif

#if EMML_AUDIO
#include "espectro.h"
#define EMML_ORDEN "#AUD "
#define EMML_BYTES (16000 * 2)               // {{programa.un_segundo}}
#else
#define EMML_ORDEN "#IMG "
#define EMML_BYTES EMML_ENTRADA
#endif
#if EMML_PRUEBA
#include "prueba.h"
#endif
#if EMML_CAMARA
#include "camara.h"
#endif
#if EMML_MICROFONO
#include "detector.h"
#include "microfono.h"
#endif

static uint8_t *datos = nullptr;             // {{programa.datos}}
static float *x = nullptr;                   // {{programa.x}}
static float prob[EMML_CLASES];

#if EMML_MICROFONO
// {{programa.al_detectar}}
static void alDetectar(int clase, bool empieza) {
  // {{programa.al_detectar_ejemplo}}
}
#endif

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
static bool leerLinea(char *linea, int max, TickType_t espera) {
  static int n = 0;
  uint8_t c;
  while (leerPuerto(&c, 1, espera) == 1) {
    if (c == '\n') { linea[n] = 0; n = 0; return true; }
    if (c != '\r' && n < max - 1) linea[n++] = (char)c;
  }
  return false;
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
static int clasificar() {
  int mejor = 0;
  if (!redEjecutar(x, prob)) printf("#ERROR {{programa.fallo_red}}\n");
  for (int c = 1; c < EMML_CLASES; c++) if (prob[c] > prob[mejor]) mejor = c;
  return mejor;
}

// {{programa.normalizar}}
static int reconocer(int64_t *us) {
  const int64_t t0 = esp_timer_get_time();
#if EMML_AUDIO
  espectroSonido((const int16_t *)datos, 16000, x);
#else
  for (int i = 0; i < EMML_ENTRADA; i++) x[i] = datos[i] * EMML_ESCALA + EMML_DESPLAZAMIENTO;
#endif
  const int clase = clasificar();
  *us = esp_timer_get_time() - t0;
  return clase;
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

#if EMML_MICROFONO
// {{programa.escuchar}}
static void escuchar() {
  static EspectroContinuo espectro;
  static Detector detector;
  static int nuevas = 0;
  static int16_t pcm[160];
  const int n = xStreamBufferReceive(colaMic, pcm, sizeof pcm, pdMS_TO_TICKS(50)) / 2;
  for (int i = 0; i < n; i++) nuevas += espectro.anadir(pcm[i]);
  if (!espectro.lleno() || nuevas * EMML_SALTO < EMML_CADA_MS * 16) return;
  nuevas = 0;
  const int ms = (int)(esp_timer_get_time() / 1000);
  const float nivel = espectro.nivel();
  const bool suena = nivel >= EMML_NIVEL_MINIMO || detector.activa() >= 0;
  if (suena) {                               // {{programa.silencio}}
    espectro.copiar(x);
    clasificar();
  }
  const Evento e = detector.nuevo(suena ? prob : nullptr, ms);
  if (e.tipo == Evento::INICIO) {
    printf("#EVENTO INICIO %d %.3f\n>> %s (%.0f %%, %.0f dB)\n", e.clase, e.prob, EMML_NOMBRES[e.clase], e.prob * 100, nivel);
    alDetectar(e.clase, true);
  } else if (e.tipo == Evento::FIN) {
    printf("#EVENTO FIN %d %d\n<< %s: %.1f s\n", e.clase, e.duracionMs, EMML_NOMBRES[e.clase], e.duracionMs / 1000.0);
    alDetectar(e.clase, false);
  }
  if (e.tipo != Evento::NADA) fflush(stdout);
}
#endif

#if EMML_PRUEBA
// {{prueba.funcion}}
static void comprobar() {
  for (int i = 0; i < EMML_ENTRADA; i++) x[i] = EMML_PRUEBA_X[i] * EMML_PRUEBA_PASO + EMML_PRUEBA_CERO;
  const int64_t t0 = esp_timer_get_time();
  const int clase = clasificar();
  const int64_t us = esp_timer_get_time() - t0;
  float diferencia = 0;
  int esperada = 0;
  for (int c = 0; c < EMML_CLASES; c++) {
    diferencia = fmaxf(diferencia, fabsf(prob[c] - EMML_PRUEBA_PROB[c]));
    if (EMML_PRUEBA_PROB[c] > EMML_PRUEBA_PROB[esperada]) esperada = c;
  }
  if (clase == esperada && diferencia < 0.3f) printf("{{prueba.bien}}: %.2f ms\n", us / 1000.0);
  else printf("#ERROR {{prueba.mal}} (%s, %.2f)\n", EMML_NOMBRES[clase], diferencia);
}
#endif

static void detener(const char *mensaje) {
  for (;;) {
    printf("#ERROR %s\n", mensaje);
    fflush(stdout);
    vTaskDelay(pdMS_TO_TICKS(3000));
  }
}

extern "C" void app_main(void) {
  iniciarPuerto();
  datos = (uint8_t *)heap_caps_malloc(EMML_BYTES, MALLOC_CAP_8BIT);
  x = (float *)heap_caps_malloc(sizeof(float) * EMML_ENTRADA, MALLOC_CAP_8BIT);
  if (!datos || !x) detener("{{programa.sin_memoria}}");
#if EMML_AUDIO
  fftIniciar();
#endif
  if (!redIniciar()) detener("{{programa.sin_red}}");
  printf("\n%s: {{programa.listo}}\n", EMML_PROYECTO);
  printf("{{programa.clases}}: ");
  for (int c = 0; c < EMML_CLASES; c++) printf(c ? ", %s" : "%s", EMML_NOMBRES[c]);
  printf("\n{{programa.memoria_red}}: %u KB. {{programa.memoria}}: %u KB\n", (unsigned)(redMemoria() / 1024),
         (unsigned)(heap_caps_get_free_size(MALLOC_CAP_8BIT) / 1024));
#if EMML_PRUEBA
  comprobar();
#endif
#if EMML_CAMARA
  if (!iniciarCamara()) printf("#ERROR {{programa.sin_camara}}\n");
  int64_t ultima = 0;
#endif
#if EMML_MICROFONO
  if (!iniciarMicrofono()) detener("{{programa.sin_microfono}}");
#endif
  fflush(stdout);

  static char linea[64];
  for (;;) {
#if EMML_MICROFONO
    escuchar();
    if (!leerLinea(linea, sizeof linea, 0)) continue;
#elif EMML_CAMARA
    // {{programa.camara_cada}}
    if (!leerLinea(linea, sizeof linea, pdMS_TO_TICKS(20))) {
      int64_t us;
      if (esp_timer_get_time() - ultima >= EMML_CADA_MS * 1000LL && leerCamara(datos)) {
        ultima = esp_timer_get_time();
        mostrar(reconocer(&us), us, false);
      }
      continue;
    }
#else
    if (!leerLinea(linea, sizeof linea, portMAX_DELAY)) continue;
#endif
    if (strncmp(linea, EMML_ORDEN, 5) == 0) {
      if (atoi(linea + 5) != EMML_BYTES) {
        printf("#ERROR {{programa.tamano}} %d\n", EMML_BYTES);
      } else if (!leerBytes(datos, EMML_BYTES)) {
        printf("#ERROR {{programa.cortado}}\n");
      } else {
        int64_t us;
        const int clase = reconocer(&us);
        mostrar(clase, us, true);
      }
    } else if (linea[0]) {
      printf("{{programa.ayuda}}\n");
    }
    fflush(stdout);
  }
}
