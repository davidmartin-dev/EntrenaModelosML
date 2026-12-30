// Medida: EntrenaModelosML usa estas mismas cuentas con el modelo. No las cambies.
#pragma once
#include <Wire.h>
#include "sensores.h"
#if CON_AMBIENTE
#include <DHT.h>
#endif
#if CON_ACELEROMETRO
#include <Adafruit_LIS3DH.h>
#endif
#if CON_PRESION
#include <Adafruit_BMP085.h>
#endif

#if CON_BANDAS
#define TONOS_N 64
#include "tonos.h"
#endif

const int PIN_LUZ = A0, PIN_SONIDO = A2, PIN_AMBIENTE = 4;
const uint8_t DIR_ACEL = 0x19, DIR_PRESION = 0x77;

const int LECTURAS = 50;                 // en un segundo
const int EJES = CON_ACELEROMETRO ? 4 : 0;   // x, y, z y la fuerza total
const int S_RUIDO = EJES, S_LUZ = S_RUIDO + CON_SONIDO, SENALES = S_LUZ + CON_LUZ;
static float lecturas[SENALES + 1][LECTURAS];

#if CON_AMBIENTE
DHT dht(PIN_AMBIENTE, DHT11);
float ambienteTemp = NAN, ambienteHumedad = NAN;
uint32_t ambienteBien = 0;               // cuándo contestó por última vez
#endif
#if CON_ACELEROMETRO
Adafruit_LIS3DH acel;
bool hayAcel = false;
#endif
#if CON_PRESION
Adafruit_BMP085 barometro;
bool hayPresion = false;
#endif

bool contesta(uint8_t direccion) {
  Wire.beginTransmission(direccion);
  return Wire.endTransmission() == 0;
}

void prepararMedida() {
  analogReadResolution(12);
#if CON_AMBIENTE
  dht.begin();
#endif
}

// Nombre del primer sensor que no contesta, o "" si están todos. Los de luz y sonido no pueden saberse.
const char* sensorQueFalta() {
#if CON_ACELEROMETRO
  if (!contesta(DIR_ACEL)) hayAcel = false;
  else if (!hayAcel && acel.begin(DIR_ACEL)) {
    acel.setRange(LIS3DH_RANGE_4_G);
    acel.setDataRate(LIS3DH_DATARATE_100_HZ);
    hayAcel = true;
  }
  if (!hayAcel) return "acelerometro";
#endif
#if CON_PRESION
  if (!contesta(DIR_PRESION)) hayPresion = false;
  else if (!hayPresion) hayPresion = barometro.begin();
  if (!hayPresion) return "presion";
#endif
#if CON_AMBIENTE
  // La biblioteca solo pregunta al sensor cada dos segundos; entre medias repite el valor.
  float t = dht.readTemperature(), h = dht.readHumidity();
  if (!isnan(t) && !isnan(h)) { ambienteTemp = t; ambienteHumedad = h; ambienteBien = millis(); }
  if (isnan(ambienteTemp) || millis() - ambienteBien > 10000) return "ambiente";
#endif
  return "";
}

// Los valores se guardan como enteros, con uno o dos decimales según ESCALA.
int16_t redondear(float valor, int columna) {
  float v = roundf(valor * ESCALA[columna]);
  return (int16_t)(v > 32767 ? 32767 : v < -32768 ? -32768 : v);
}

struct Resumen { float media, var, menor, mayor; };

Resumen resumir(int senal) {
  const float* v = lecturas[senal];
  Resumen r = {0, 0, v[0], v[0]};
  for (int i = 0; i < LECTURAS; i++) {
    r.media += v[i] / LECTURAS;
    if (v[i] < r.menor) r.menor = v[i];
    if (v[i] > r.mayor) r.mayor = v[i];
  }
  for (int i = 0; i < LECTURAS; i++) r.var += fabsf(v[i] - r.media) / LECTURAS;
  return r;
}

#if CON_BANDAS
// 64 muestras del micrófono, una cada 125 millonésimas de segundo.
void escuchar(int& menor, int& mayor) {
  static int16_t muestras[TONOS_N];
  uint32_t t = micros();
  for (int i = 0; i < TONOS_N; i++, t += 125) {
    while ((int32_t)(micros() - t) < 0) {}
    int s = muestras[i] = analogRead(PIN_SONIDO);
    if (s < menor) menor = s;
    if (s > mayor) mayor = s;
  }
  tonosML::sumarTrama(muestras);
}
#endif

// Mide un segundo y deja una fila en `fila`. Cada 20 ms llama a `seguir`; si da false, lo deja a medias.
bool medir(int16_t* fila, bool (*seguir)()) {
  uint32_t t0 = millis();
#if CON_BANDAS
  tonosML::empezarSegundo();
#endif
  for (int i = 0; i < LECTURAS; i++) {
#if CON_ACELEROMETRO
    sensors_event_t e;
    acel.getEvent(&e);
    float x = e.acceleration.x, y = e.acceleration.y, z = e.acceleration.z;
    lecturas[0][i] = x; lecturas[1][i] = y; lecturas[2][i] = z;
    lecturas[3][i] = sqrtf(x * x + y * y + z * z);
#endif
#if CON_LUZ
    lecturas[S_LUZ][i] = analogRead(PIN_LUZ) / 4.0f;       // de 0 a 1023, como en el manual del kit
#endif
    if (!seguir()) return false;
#if CON_BANDAS
    // Una trama siempre, y otra si queda tiempo en estos 20 ms.
    int menor = 4095, mayor = 0;
    do escuchar(menor, mayor); while (millis() - t0 + 10 <= (uint32_t)(i + 1) * 20);
#if CON_SONIDO
    lecturas[S_RUIDO][i] = (mayor - menor) / 4.0f;
#endif
    while (millis() - t0 < (uint32_t)(i + 1) * 20) delay(1);
#elif CON_SONIDO
    // El ruido es lo que sube y baja la señal del micrófono en lo que queda de estos 20 ms.
    int menor = 4095, mayor = 0;
    do {
      int s = analogRead(PIN_SONIDO);
      if (s < menor) menor = s;
      if (s > mayor) mayor = s;
    } while (millis() - t0 < (uint32_t)(i + 1) * 20);
    lecturas[S_RUIDO][i] = (mayor - menor) / 4.0f;
#else
    while (millis() - t0 < (uint32_t)(i + 1) * 20) delay(1);
#endif
  }
  int c = 0;
  for (int s = 0; s < SENALES; s++) {
    Resumen r = resumir(s);
    fila[c] = redondear(r.media, c); c++;
    fila[c] = redondear(r.var, c); c++;
    if (s < EJES - 1) { fila[c] = redondear(r.menor, c); c++; }          // solo los tres ejes
    if (s < EJES - 1 || (CON_SONIDO && s == S_RUIDO)) { fila[c] = redondear(r.mayor, c); c++; }
  }
#if CON_AMBIENTE
  fila[c] = redondear(ambienteTemp, c); c++;
  fila[c] = redondear(ambienteHumedad, c); c++;
#endif
#if CON_PRESION
  fila[c] = redondear(barometro.readPressure() / 100.0f, c); c++;
#endif
#if CON_BANDAS
  float tonos[tonosML::VALORES];
  tonosML::resumirSegundo(tonos);
  for (float v : tonos) { fila[c] = redondear(v, c); c++; }
#endif
  return true;
}
// Fin de la medida.
