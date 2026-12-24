// {{espectro.cabecera}}
#pragma once
#include <cmath>
#include <cstdint>

#include "modelo.h"

// {{espectro.fft}}
void fftIniciar();
void fftCompleja(float *reIm);

// {{espectro.trama}}
static void espectroTrama(const float *muestras, float *bandas) {
  alignas(16) static float z[2 * EMML_FFT];
  static float hann[EMML_VENTANA];
  if (hann[1] == 0.0f)
    for (int i = 0; i < EMML_VENTANA; i++) hann[i] = 0.5f - 0.5f * cosf(2.0f * (float)M_PI * i / EMML_VENTANA);
  for (int i = 0; i < EMML_FFT; i++) {
    z[2 * i] = i < EMML_VENTANA ? muestras[i] * hann[i] : 0.0f;
    z[2 * i + 1] = 0.0f;
  }
  fftCompleja(z);
  static float energia[EMML_FFT / 2 + 1];
  for (int k = 0; k <= EMML_FFT / 2; k++) {
    const float p = z[2 * k] * z[2 * k] + z[2 * k + 1] * z[2 * k + 1];
    energia[k] = EMML_MAGNITUD ? sqrtf(p) : p;
  }
  const float *peso = EMML_MEL_PESOS;
  for (int b = 0; b < EMML_BANDAS; b++) {
    float suma = 0;
    for (int k = 0; k < EMML_MEL_LARGO[b]; k++) suma += energia[EMML_MEL_INICIO[b] + k] * *peso++;
    bandas[b] = (logf(suma + EMML_EPS) - EMML_MEDIA) / EMML_DESVIACION;
  }
}

// {{espectro.sonido}}
static void espectroSonido(const int16_t *pcm, int n, float *x) {
  static float v[EMML_VENTANA];
  for (int t = 0; t < EMML_TRAMAS; t++) {
    for (int i = 0; i < EMML_VENTANA; i++) {
      const int j = t * EMML_SALTO + i;
      v[i] = j < n ? pcm[j] / 32768.0f : 0.0f;
    }
    espectroTrama(v, x + t * EMML_BANDAS);
  }
}

// {{espectro.continuo}}
class EspectroContinuo {
 public:
  // {{espectro.anadir}}
  bool anadir(int16_t muestra) {
    audio_[n_++] = muestra / 32768.0f;
    if (n_ < EMML_VENTANA) return false;
    espectroTrama(audio_, tramas_[sig_]);
    float suma = 0;
    for (int i = 0; i < EMML_SALTO; i++) suma += audio_[i] * audio_[i];
    potencia_[sig_] = suma / EMML_SALTO;
    sig_ = (sig_ + 1) % EMML_TRAMAS;
    if (llenas_ < EMML_TRAMAS) llenas_++;
    n_ = EMML_VENTANA - EMML_SALTO;
    for (int i = 0; i < n_; i++) audio_[i] = audio_[i + EMML_SALTO];
    return true;
  }
  bool lleno() const { return llenas_ == EMML_TRAMAS; }
  // {{espectro.copiar}}
  void copiar(float *x) const {
    for (int t = 0; t < EMML_TRAMAS; t++)
      for (int b = 0; b < EMML_BANDAS; b++) *x++ = tramas_[(sig_ + t) % EMML_TRAMAS][b];
  }
  // {{espectro.nivel}}
  float nivel() const {
    float suma = 0;
    for (int t = 0; t < EMML_TRAMAS; t++) suma += potencia_[t];
    return 10.0f * log10f(suma / EMML_TRAMAS + 1e-10f);
  }

 private:
  float audio_[EMML_VENTANA] = {};
  float tramas_[EMML_TRAMAS][EMML_BANDAS] = {};
  float potencia_[EMML_TRAMAS] = {};
  int n_ = 0, sig_ = 0, llenas_ = 0;
};
