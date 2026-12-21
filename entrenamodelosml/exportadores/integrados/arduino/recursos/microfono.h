// {{microfono.cabecera}}
// {{microfono.placa}}: {{=placa_nombre}}
#pragma once
#include <ESP_I2S.h>

static I2SClass i2s;
{{=pines}}

static bool iniciarMicrofono() {
#if MIC_PDM
  i2s.setPinsPdmRx(MIC_RELOJ, MIC_DATOS);
  return i2s.begin(I2S_MODE_PDM_RX, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO);
#else
  i2s.setPins(MIC_BCLK, MIC_WS, -1, MIC_DATOS);
  return i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO, I2S_STD_SLOT_LEFT);
#endif
}

// {{microfono.grabar}}
static void grabarSegundo(int16_t* muestras) {
  int n = 0;
  while (n < 16000) {
#if MIC_PDM
    int16_t v[256];
    size_t leidos = i2s.readBytes((char*)v, sizeof(v)) / 2;
    for (size_t i = 0; i < leidos && n < 16000; i++) {
      int32_t s = (int32_t)v[i] * MIC_GANANCIA;
      muestras[n++] = (int16_t)(s > 32767 ? 32767 : (s < -32768 ? -32768 : s));
    }
#else
    int32_t v[128];
    size_t leidos = i2s.readBytes((char*)v, sizeof(v)) / 4;
    for (size_t i = 0; i < leidos && n < 16000; i++) {
      int32_t s = (v[i] >> 16) * MIC_GANANCIA;
      muestras[n++] = (int16_t)(s > 32767 ? 32767 : (s < -32768 ? -32768 : s));
    }
#endif
  }
  // {{microfono.continua}}
  int32_t media = 0;
  for (int i = 0; i < 16000; i++) media += muestras[i];
  media /= 16000;
  for (int i = 0; i < 16000; i++) muestras[i] -= media;
}
