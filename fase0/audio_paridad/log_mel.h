// Preprocesado log-mel para microcontroladores (ESP32-S3/P4).
// Misma especificación que referencia.py. Solo float32 y sin memoria dinámica:
// unos 4,2 KB de pila/estático además de las constantes (~4 KB en flash).
#pragma once
#include <math.h>
#include <stdint.h>
#include "mel_constantes.h"

namespace logmel {

struct Complejo { float re, im; };

// FFT radix-2 iterativa in situ (n potencia de 2).
static void fft(Complejo* x, int n) {
  for (int i = 1, j = 0; i < n; i++) {
    int bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { Complejo t = x[i]; x[i] = x[j]; x[j] = t; }
  }
  for (int len = 2; len <= n; len <<= 1) {
    float ang = -2.0f * (float)M_PI / len;
    for (int i = 0; i < n; i += len) {
      for (int k = 0; k < len / 2; k++) {
        float c = cosf(ang * k), s = sinf(ang * k);
        Complejo a = x[i + k], b = x[i + k + len / 2];
        Complejo t = {b.re * c - b.im * s, b.re * s + b.im * c};
        x[i + k] = {a.re + t.re, a.im + t.im};
        x[i + k + len / 2] = {a.re - t.re, a.im - t.im};
      }
    }
  }
}

// audio: MEL_FS muestras int16. salida: MEL_TRAMAS * MEL_BANDAS floats.
static void calcular(const int16_t* audio, float* salida) {
  static Complejo buf[MEL_FFT];
  for (int t = 0; t < MEL_TRAMAS; t++) {
    for (int i = 0; i < MEL_FFT; i++) {
      float v = 0.0f;
      if (i < MEL_VENTANA) v = (audio[t * MEL_SALTO + i] / 32768.0f) * MEL_HANN[i];
      buf[i] = {v, 0.0f};
    }
    fft(buf, MEL_FFT);
    int p = 0;
    for (int b = 0; b < MEL_BANDAS; b++) {
      float e = 0.0f;
      for (int k = 0; k < MEL_LONGITUD[b]; k++) {
        const Complejo& c = buf[MEL_INICIO[b] + k];
        e += MEL_PESOS[p + k] * (c.re * c.re + c.im * c.im);
      }
      p += MEL_LONGITUD[b];
      salida[t * MEL_BANDAS + b] = logf(e + MEL_EPS);
    }
  }
}

}  // namespace logmel
