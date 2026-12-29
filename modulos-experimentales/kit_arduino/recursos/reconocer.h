// {{t.reconocer_h}}
#pragma once
#include "sensores.h"
#include "medida.h"
#include "pantalla.h"
#include "emml.h"

static_assert(N_COLUMNAS == EMML_RASGOS && N_CLASES == EMML_CLASES, "modelo.h es de otro modelo");

const int KIT_LED = 3, KIT_ZUMBADOR = 5;

int clase = -1, seguridad = 0;         // clase reconocida (-1: no lo sé) y su porcentaje
bool haCambiado = false;               // la clase es distinta de la de antes
float probabilidades[N_CLASES];        // de 0 a 1
int16_t fila[N_COLUMNAS];              // lo medido, multiplicado por ESCALA
bool saludo = true;                    // el ordenador ha pedido los datos

void led(bool encendido) { digitalWrite(KIT_LED, encendido); }

// Se para mientras pita, para que el micrófono no lo oiga.
void pitar(int veces) {
  for (int i = 0; i < veces; i++) {
    digitalWrite(KIT_ZUMBADOR, HIGH); delay(80);
    digitalWrite(KIT_ZUMBADOR, LOW); delay(120);
  }
}

// Lo medido en el último segundo, por el nombre de la columna.
float valorDe(const char* columna) {
  for (int c = 0; c < N_COLUMNAS; c++) if (!strcmp(EMML_COLUMNAS[c], columna)) return (float)fila[c] / ESCALA[c];
  return NAN;
}

// --- Por el cable: el mismo lenguaje que el programa de registrar datos ---------------------

void escribirNumero(char* donde, size_t sitio, int16_t v, int escala) {
  long a = labs((long)v);
  snprintf(donde, sitio, escala == 100 ? "%s%ld.%02ld" : "%s%ld.%01ld", v < 0 ? "-" : "", a / escala, a % escala);
}

void enviarValores() {
  char n[12];
  for (int c = 0; c < N_COLUMNAS; c++) {
    if (c) Serial.print(",");
    escribirNumero(n, sizeof n, fila[c], ESCALA[c]);
    Serial.print(n);
  }
  Serial.println();
}

// ? : enviar las clases y las columnas.
bool atenderCable() {
  while (Serial.available()) if (Serial.read() == '?') saludo = true;
  return true;
}

void enviarSaludo() {
  Serial.print("EMML|K|");
  for (int i = 0; i < N_CLASES; i++) { if (i) Serial.print(","); Serial.print(CLASES[i]); }
  Serial.println();
  Serial.print("EMML|COL|"); Serial.println(CABECERA);
}

void enviarEstado(const char* falta) {
  Serial.print("EMML|H|placa=r4;modelo=1;clase="); Serial.print(clase);
  Serial.print(";seguridad="); Serial.print(seguridad);
  Serial.print(";falta="); Serial.println(falta);
}

// La fila lleva la clase más probable, aunque sea poco segura: sirve para compararla en «Pruebas».
// Cada una es un bloque con su cabecera, y así el lector puede conectarse en cualquier momento.
void enviarMedida(int mejor) {
  static uint32_t id = (uint32_t)(micros() * 2654435761UL) ^ ((uint32_t)analogRead(A3) << 20);
  char marca[16], n[12];
  snprintf(marca, sizeof marca, "EMML|%lX|", (unsigned long)++id);
  Serial.print("EMML|V|"); enviarValores();
  Serial.print("EMML|P|");
  for (int c = 0; c < N_CLASES; c++) {
    long p = lroundf(probabilidades[c] * 10000);
    snprintf(n, sizeof n, "%s%ld.%04ld", c ? "," : "", p / 10000, p % 10000);
    Serial.print(n);
  }
  Serial.println();
  Serial.print(marca); Serial.print("0|"); Serial.println(CABECERA);
  Serial.print(marca); Serial.print("1|"); Serial.print(CLASES[mejor]); Serial.print(","); enviarValores();
  Serial.print(marca); Serial.println("FIN|1");
}

// --- Medir y decidir ------------------------------------------------------------------------

void mostrar(const char* falta) {
  char t[8][32], n[12];
  const char* lineas[8];
  int k = 0;
  if (falta[0]) snprintf(t[k++], 32, {{t.pantalla_falta}} " %s", falta);
  else {
    snprintf(t[k++], 32, "*%.15s %d%%", clase < 0 ? {{t.pantalla_no_lo_se}} : CLASES[clase], seguridad);
    for (int c = 0; c < N_CLASES && c < 5; c++)
      snprintf(t[k++], 32, "%-15.15s%5d%%", CLASES[c], (int)lroundf(probabilidades[c] * 100));
    for (int i = 0; i < N_VISTAS && k < 8; i++) {
      escribirNumero(n, sizeof n, fila[VISTAS[i]], ESCALA[VISTAS[i]]);
      snprintf(t[k++], 32, "%-13s%7s", NOMBRES_VISTAS[i], n);
    }
  }
  for (int i = 0; i < k; i++) lineas[i] = t[i];
  escribirPantalla(lineas, k);
  dibujarMatriz(clase < 0 ? -1 : clase + 1, clase < 0 ? 0 : seguridad / 10, falta[0]);
}

void prepararPlaca() {
  Serial.begin(115200);
  pinMode(KIT_LED, OUTPUT);
  pinMode(KIT_ZUMBADOR, OUTPUT);
  Wire.begin();
  Wire.setWireTimeout(10000);
  prepararPantalla();
  prepararMedida();
  emml::iniciar();
  delay(1200);                         // el sensor de temperatura necesita un segundo para arrancar
}

// Mide un segundo y pone en `clase` lo que dice el modelo. Da false si no contesta un sensor.
bool reconocer(int minima) {
  int antes = clase;
  atenderCable();
  if (saludo) { saludo = false; enviarSaludo(); }
  const char* falta = sensorQueFalta();
  if (falta[0]) {
    clase = -1;
    seguridad = 0;
    delay(500);
  } else {
    medir(fila, atenderCable);
    float valores[N_COLUMNAS];
    for (int c = 0; c < N_COLUMNAS; c++) valores[c] = (float)fila[c] / ESCALA[c];
    int mejor = emml::clasificarNumeros(valores, probabilidades);
    seguridad = lroundf(probabilidades[mejor] * 100);
    clase = seguridad < minima ? -1 : mejor;
    enviarMedida(mejor);
  }
  haCambiado = clase != antes;
  enviarEstado(falta);
  mostrar(falta);
  return !falta[0];
}
