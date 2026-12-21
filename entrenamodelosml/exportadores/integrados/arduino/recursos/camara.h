// {{camara.cabecera}}
// {{camara.placa}}: {{=placa_nombre}}
#pragma once
#include "esp_camera.h"

static bool iniciarCamara() {
  camera_config_t c = {};
{{=pines}}
  c.xclk_freq_hz = 20000000;
  c.ledc_timer = LEDC_TIMER_0;
  c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_RGB565;
  c.frame_size = FRAMESIZE_QVGA;  // 320 x 240
  c.fb_count = 1;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  return esp_camera_init(&c) == ESP_OK;
}

// {{camara.preparar}}
static bool leerCamara(uint8_t* pixeles, int lado, bool gris) {
  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) return false;
  const int corte = fb->width < fb->height ? fb->width : fb->height;
  const int x0 = (fb->width - corte) / 2, y0 = (fb->height - corte) / 2;
  for (int y = 0; y < lado; y++) {
    int ya = y0 + y * corte / lado, yb = y0 + (y + 1) * corte / lado;
    for (int x = 0; x < lado; x++) {
      int xa = x0 + x * corte / lado, xb = x0 + (x + 1) * corte / lado;
      uint32_t r = 0, g = 0, b = 0, n = 0;
      for (int sy = ya; sy < yb; sy++)
        for (int sx = xa; sx < xb; sx++) {
          const uint8_t* p = fb->buf + 2 * (sy * fb->width + sx);
          uint16_t v = (p[0] << 8) | p[1];
          r += ((v >> 11) & 0x1F) * 255 / 31;
          g += ((v >> 5) & 0x3F) * 255 / 63;
          b += (v & 0x1F) * 255 / 31;
          n++;
        }
      r /= n; g /= n; b /= n;
      if (gris) {
        *pixeles++ = (uint8_t)((r * 19595 + g * 38470 + b * 7471 + 0x8000) >> 16);
      } else {
        *pixeles++ = r; *pixeles++ = g; *pixeles++ = b;
      }
    }
  }
  esp_camera_fb_return(fb);
  return true;
}
