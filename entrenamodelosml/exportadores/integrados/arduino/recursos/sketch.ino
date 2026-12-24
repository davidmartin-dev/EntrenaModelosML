// {{=proyecto}}: {{sketch.titulo}}
// {{sketch.hecho_con}}
//
{{=requisitos}}
//
// {{sketch.como_funciona}}
{{=como_funciona}}

#include "emml.h"
{{=includes}}

// {{sketch.al_reconocer}}
// {{sketch.clases}}: {{=lista_clases}}
void alReconocer(int clase, float confianza) {
  // {{sketch.ejemplo}}
  // if (clase == 0 && confianza > 0.8) {
  //   digitalWrite(LED_BUILTIN, HIGH);
  // } else {
  //   digitalWrite(LED_BUILTIN, LOW);
  // }
}

static float prob[EMML_CLASES];
#if EMML_TIPO_IMAGEN
static uint8_t pixeles[EMML_LADO * EMML_LADO * EMML_CANALES];
#endif
#if EMML_TIPO_AUDIO
static int16_t muestras[16000];
#endif
#if EMML_TIPO_NUMEROS
static float valores[EMML_RASGOS];
#endif

// {{sketch.mostrar}}
// us: microsegundos que ha tardado en reconocer ({{sketch.tiempo}}).
static void mostrar(int clase, unsigned long us, bool paraOrdenador) {
  if (paraOrdenador) {  // {{sketch.para_ordenador}}
    Serial.print("#RESULTADO ");
    Serial.print(clase);
    for (int c = 0; c < EMML_CLASES; c++) { Serial.print(' '); Serial.print(prob[c], 6); }
    Serial.println();
  }
  Serial.print("{{sketch.clase}}: ");
  Serial.print(EMML_NOMBRES[clase]);
  Serial.print(" (");
  Serial.print(prob[clase] * 100, 1);
  Serial.print(" %), ");
  Serial.print(us / 1000.0, 2);
  Serial.println(" ms");
  for (int c = 0; c < EMML_CLASES; c++) {
    Serial.print("   ");
    Serial.print(EMML_NOMBRES[c]);
    Serial.print(": ");
    Serial.print(prob[c] * 100, 1);
    Serial.println(" %");
  }
  alReconocer(clase, prob[clase]);
}

// {{sketch.leer_bytes}}
static bool leerBytes(uint8_t* destino, size_t n) {
  return Serial.readBytes((char*)destino, n) == n;
}

// {{sketch.procesar_linea}}
static void procesarLinea(char* linea) {
  unsigned long t0 = micros();
  int clase;
#if EMML_TIPO_TEXTO
  bool ordenador = strncmp(linea, "#TXT ", 5) == 0;
  const char* frase = ordenador ? linea + 5 : linea;
  if (!*frase) return;
  if (!ordenador) { Serial.print("> "); Serial.println(frase); }
  clase = emml::clasificarTexto(frase, prob);
#elif EMML_TIPO_NUMEROS
  // {{sketch.columnas}}: {{=columnas}}
  bool ordenador = strncmp(linea, "#NUM ", 5) == 0;
  const char* fila = ordenador ? linea + 5 : linea;
  if (!*fila) return;
  if (!ordenador) { Serial.print("> "); Serial.println(fila); }
  if (emml::leerNumeros(fila, valores) != EMML_RASGOS) {
    Serial.print(ordenador ? "#ERROR " : "");
    Serial.print("{{sketch.fila_no_valida}} ");
    Serial.println(EMML_RASGOS);
    return;
  }
  t0 = micros();
  clase = emml::clasificarNumeros(valores, prob);
#elif EMML_TIPO_IMAGEN
  if (strncmp(linea, "#IMG ", 5) != 0) { Serial.println("{{sketch.usa_enviar}}"); return; }
  if ((size_t)atol(linea + 5) != sizeof(pixeles) || !leerBytes(pixeles, sizeof(pixeles))) {
    Serial.println("#ERROR {{sketch.imagen_no_valida}}");
    return;
  }
  t0 = micros();
  clase = emml::clasificarImagen(pixeles, prob);
  const bool ordenador = true;
#else
  if (strncmp(linea, "#AUD ", 5) != 0) { Serial.println("{{sketch.usa_enviar}}"); return; }
  if ((size_t)atol(linea + 5) != sizeof(muestras) || !leerBytes((uint8_t*)muestras, sizeof(muestras))) {
    Serial.println("#ERROR {{sketch.sonido_no_valido}}");
    return;
  }
  t0 = micros();
  clase = emml::clasificarAudio(muestras, prob);
  const bool ordenador = true;
#endif
  mostrar(clase, micros() - t0, ordenador);
}

static void leerSerie() {
  static char linea[256];
  static int largo = 0;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (largo < (int)sizeof(linea) - 1) linea[largo++] = c;
      continue;
    }
    linea[largo] = 0;
    largo = 0;
    procesarLinea(linea);
  }
}

static void detener(const char* mensaje) {
  while (true) {
    Serial.print("{{sketch.error}}: ");
    Serial.println(mensaje);
    delay(3000);
  }
}

void setup() {
#if defined(ESP32)
  Serial.setRxBufferSize(4096);
#endif
  Serial.begin(115200);
  Serial.setTimeout(3000);
  for (unsigned long t = millis(); !Serial && millis() - t < 3000;) delay(10);
  delay(500);
  Serial.println();
  Serial.println("{{=proyecto_c}}");
  if (!emml::iniciar()) detener(emml::error());
#if EMML_TFLITE
  Serial.print("{{sketch.memoria_modelo}}: ");
  Serial.print(emml::tfl::arenaUsada() / 1024);
  Serial.println(" KB");
#endif
#if EMML_ENTRADA_CAMARA
  if (!iniciarCamara()) detener("{{sketch.sin_camara}}");
#endif
#if EMML_ENTRADA_MICROFONO
  if (!iniciarMicrofono()) detener("{{sketch.sin_microfono}}");
#endif
#if EMML_ENTRADA_SENSORES
  if (!iniciarSensores()) detener("{{sketch.sin_sensores}}");
#endif
  Serial.println("{{=mensaje_listo}}");
}

void loop() {
  leerSerie();
#if EMML_ENTRADA_CAMARA
  if (leerCamara(pixeles, EMML_LADO, EMML_CANALES == 1)) {
    unsigned long t0 = micros();
    int clase = emml::clasificarImagen(pixeles, prob);
    mostrar(clase, micros() - t0, false);
  }
  delay(300);
#elif EMML_ENTRADA_SENSORES
  if (leerSensores(valores)) {
    unsigned long t0 = micros();
    int clase = emml::clasificarNumeros(valores, prob);
    mostrar(clase, micros() - t0, false);
  }
  delay(PAUSA_SENSORES_MS);
#elif EMML_ENTRADA_MICROFONO
  grabarSegundo(muestras);
  unsigned long t0 = micros();
  int clase = emml::clasificarAudio(muestras, prob);
  mostrar(clase, micros() - t0, false);
#else
  delay(5);
#endif
}
