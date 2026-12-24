// {{espectro.dsp}}
#include "esp_dsp.h"
#include "modelo.h"

void fftIniciar() { dsps_fft2r_init_fc32(nullptr, EMML_FFT); }

void fftCompleja(float *reIm) {
  dsps_fft2r_fc32(reIm, EMML_FFT);
  dsps_bit_rev_fc32(reIm, EMML_FFT);
}
