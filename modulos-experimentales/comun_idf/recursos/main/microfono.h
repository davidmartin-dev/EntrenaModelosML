// {{microfono.cabecera}}
#pragma once
#include "driver/i2s_pdm.h"
#include "driver/i2s_std.h"
#include "freertos/FreeRTOS.h"
#include "freertos/stream_buffer.h"
#include "freertos/task.h"
#include "modelo.h"

static i2s_chan_handle_t canalMic = nullptr;
static StreamBufferHandle_t colaMic = nullptr;   // {{microfono.cola}}

// {{microfono.nucleo}}
#if CONFIG_IDF_TARGET_ESP32S31
#define NUCLEO_MICROFONO 0
#else
#define NUCLEO_MICROFONO 1
#endif

static void tareaMicrofono(void *) {
  static int32_t crudo[160];
  static int16_t pcm[320];
  float continua = 0;                            // {{microfono.continua}}
  for (;;) {
    size_t leidos = 0;
    if (i2s_channel_read(canalMic, crudo, sizeof crudo, &leidos, portMAX_DELAY) != ESP_OK) continue;
#if EMML_MIC_PDM
    const int n = leidos / 2;
#else
    const int n = leidos / 4;
#endif
    for (int i = 0; i < n; i++) {
#if EMML_MIC_PDM
      const float v = ((const int16_t *)crudo)[i];
#else
      const float v = crudo[i] / 65536.0f;
#endif
      continua += (v - continua) / 1024.0f;
      const float y = (v - continua) * EMML_MIC_GANANCIA;
      pcm[i] = (int16_t)(y > 32767 ? 32767 : (y < -32768 ? -32768 : y));
    }
    xStreamBufferSend(colaMic, pcm, n * 2, 0);
  }
}

static bool iniciarMicrofono() {
  i2s_chan_config_t canal = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
  canal.dma_frame_num = 160;
  if (i2s_new_channel(&canal, nullptr, &canalMic) != ESP_OK) return false;
#if EMML_MIC_PDM
  i2s_pdm_rx_config_t c = {
      .clk_cfg = I2S_PDM_RX_CLK_DEFAULT_CONFIG(16000),
      .slot_cfg = I2S_PDM_RX_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO),
      .gpio_cfg = {},
  };
  c.gpio_cfg.clk = (gpio_num_t)EMML_MIC_RELOJ;
  c.gpio_cfg.din = (gpio_num_t)EMML_MIC_DATOS;
  if (i2s_channel_init_pdm_rx_mode(canalMic, &c) != ESP_OK) return false;
#else
  i2s_std_config_t c = {
      .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(16000),
      .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO),
      .gpio_cfg = {},
  };
  c.slot_cfg.slot_mask = I2S_STD_SLOT_LEFT;
  c.gpio_cfg.mclk = I2S_GPIO_UNUSED;
  c.gpio_cfg.bclk = (gpio_num_t)EMML_MIC_BCLK;
  c.gpio_cfg.ws = (gpio_num_t)EMML_MIC_WS;
  c.gpio_cfg.dout = I2S_GPIO_UNUSED;
  c.gpio_cfg.din = (gpio_num_t)EMML_MIC_DATOS;
  if (i2s_channel_init_std_mode(canalMic, &c) != ESP_OK) return false;
#endif
  colaMic = xStreamBufferCreate(32000, 320);     // {{microfono.un_segundo}}
  if (!colaMic || i2s_channel_enable(canalMic) != ESP_OK) return false;
  return xTaskCreatePinnedToCore(tareaMicrofono, "microfono", 4096, nullptr, 10, nullptr, NUCLEO_MICROFONO) == pdPASS;
}
