// Cómo suena un segundo: qué parte del sonido es grave o aguda, y con cuánta fuerza. No guarda el sonido.
// EntrenaModelosML usa estas mismas cuentas con el modelo. No las cambies.
#pragma once
#ifdef TONOS_N         // lo define quien lo usa; MakeCode incluye además este archivo por su cuenta
#include <math.h>
#include <stdint.h>

namespace tonosML {

#if TONOS_N == 64          // Arduino UNO R4: 8000 muestras por segundo
const uint8_t BORDES[] = {1, 3, 6, 11, 18, 26, 33};
#elif TONOS_N == 128       // micro:bit V2: 11111 muestras por segundo
const uint8_t BORDES[] = {2, 5, 9, 16, 25, 37, 65};
#else
#error "TONOS_N: 64 o 128 muestras por trama"
#endif
// En hercios, más o menos: 125, 400, 780, 1400, 2200, 3200 y hasta 4000 (Arduino) o 5500 (micro:bit).
const int BANDAS = 6, VALORES = BANDAS + 4, MAX_TRAMAS = 128;

static float re[TONOS_N], im[TONOS_N], coseno[TONOS_N];
static float energia[BANDAS], fuerza[MAX_TRAMAS];
static int tramas;

void empezarSegundo() {
  if (coseno[0] == 0) for (int i = 0; i < TONOS_N; i++) coseno[i] = cosf(6.2831853f * i / TONOS_N);
  for (int b = 0; b < BANDAS; b++) energia[b] = 0;
  tramas = 0;
}

// Transformada rápida de Fourier de `re`, con `im` a cero.
static void fourier() {
  for (int i = 1, j = 0; i < TONOS_N; i++) {
    int bit = TONOS_N >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { float t = re[i]; re[i] = re[j]; re[j] = t; }
  }
  for (int i = 0; i < TONOS_N; i++) im[i] = 0;
  for (int largo = 2; largo <= TONOS_N; largo <<= 1) {
    const int mitad = largo >> 1, paso = TONOS_N / largo;
    for (int k = 0; k < mitad; k++) {
      const float c = coseno[k * paso], s = -coseno[(k * paso + TONOS_N * 3 / 4) % TONOS_N];
      for (int i = k; i < TONOS_N; i += largo) {
        const int j = i + mitad;
        const float tr = re[j] * c - im[j] * s, ti = re[j] * s + im[j] * c;
        re[j] = re[i] - tr; im[j] = im[i] - ti;
        re[i] += tr; im[i] += ti;
      }
    }
  }
}

// Suma una trama de TONOS_N muestras seguidas.
void sumarTrama(const int16_t* muestras) {
  if (tramas == MAX_TRAMAS) return;
  float media = 0;
  for (int i = 0; i < TONOS_N; i++) media += muestras[i];
  media /= TONOS_N;
  for (int i = 0; i < TONOS_N; i++) re[i] = (muestras[i] - media) * (0.5f - 0.5f * coseno[i]);
  fourier();
  float total = 0;
  for (int b = 0; b < BANDAS; b++) {
    float e = 0;
    for (int k = BORDES[b]; k < BORDES[b + 1]; k++) e += re[k] * re[k] + im[k] * im[k];
    e /= TONOS_N;
    energia[b] += e;
    total += e;
  }
  fuerza[tramas++] = 10 * log10f(total + 1);        // en decibelios, desde 0
}

// Tanto por ciento de cada banda; fuerza media, máxima y variación; y tanto por ciento del segundo que suena
// casi tan fuerte como el máximo: poco en una palmada, mucho en un silbido largo.
void resumirSegundo(float* v) {
  float total = 0, media = 0, tope = 0, var = 0;
  int suena = 0;
  for (int b = 0; b < BANDAS; b++) total += energia[b];
  for (int b = 0; b < BANDAS; b++) v[b] = total > 0 ? 100 * energia[b] / total : 0;
  for (int i = 0; i < tramas; i++) {
    media += fuerza[i] / tramas;
    if (fuerza[i] > tope) tope = fuerza[i];
  }
  for (int i = 0; i < tramas; i++) {
    var += fabsf(fuerza[i] - media) / tramas;
    if (fuerza[i] > tope - 10) suena++;
  }
  v[BANDAS] = media; v[BANDAS + 1] = tope; v[BANDAS + 2] = var;
  v[BANDAS + 3] = tramas ? 100.0f * suena / tramas : 0;
}

}  // namespace tonosML
#endif
