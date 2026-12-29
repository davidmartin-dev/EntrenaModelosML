// Lo que se ve en la placa: la matriz de ledes siempre y la pantalla OLED si está conectada.
#pragma once
#include "Arduino_LED_Matrix.h"
#include "sensores.h"
#if CON_PANTALLA
#include <Adafruit_SSD1306.h>
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
bool hayOled = false;
#endif

ArduinoLEDMatrix matriz;

// Cifras de 3 x 5 y un signo de interrogación: cada fila son tres bits.
const uint8_t CIFRAS[11][5] = {{7, 5, 5, 5, 7}, {2, 6, 2, 2, 7}, {7, 1, 7, 4, 7}, {7, 1, 7, 1, 7}, {5, 5, 7, 1, 1},
                               {7, 4, 7, 1, 7}, {7, 4, 7, 5, 7}, {7, 1, 1, 1, 1}, {7, 5, 7, 5, 7}, {7, 5, 7, 1, 7}, {7, 1, 3, 0, 2}};

void prepararPantalla() { matriz.begin(); }

// El número de la clase (-1: ?) y, abajo, una barra de hasta 10 puntos. Un aspa si algo falla.
void dibujarMatriz(int numero, int puntos, bool falla) {
  uint8_t d[8][12] = {};
  if (falla) for (int i = 0; i < 7; i++) d[i][2 + i] = d[i][8 - i] = 1;
  else {
    int x = numero > 9 ? 2 : 4;
    if (numero > 9) {
      for (int f = 0; f < 5; f++) for (int c = 0; c < 3; c++) d[f][x + c] = CIFRAS[numero / 10 % 10][f] >> (2 - c) & 1;
      x += 4;
    }
    for (int f = 0; f < 5; f++) for (int c = 0; c < 3; c++) d[f][x + c] = CIFRAS[numero < 0 ? 10 : numero % 10][f] >> (2 - c) & 1;
    for (int c = 0; c < puntos && c < 10; c++) d[7][1 + c] = 1;
  }
  matriz.renderBitmap(d, 8, 12);
}

// Hasta ocho líneas de 21 letras. Las que empiezan por '*' van con el fondo encendido.
void escribirPantalla(const char* const* lineas, int n) {
#if CON_PANTALLA
  if (!contesta(0x3C)) { hayOled = false; return; }
  if (!hayOled) hayOled = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!hayOled) return;
  oled.clearDisplay();
  oled.setTextSize(1);
  for (int i = 0; i < n && i < 8; i++) {
    bool fuerte = lineas[i][0] == '*';
    if (fuerte) oled.fillRect(0, i * 8, 128, 8, SSD1306_WHITE);
    oled.setTextColor(fuerte ? SSD1306_BLACK : SSD1306_WHITE);
    oled.setCursor(0, i * 8);
    char corta[22];
    snprintf(corta, sizeof corta, "%s", lineas[i] + fuerte);
    oled.print(corta);
  }
  oled.display();
#endif
}
