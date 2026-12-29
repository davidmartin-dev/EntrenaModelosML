#pragma once
enum { SSD1306_SWITCHCAPVCC, SSD1306_WHITE, SSD1306_BLACK };
struct Adafruit_SSD1306 {
  char texto[400] = "";
  Adafruit_SSD1306(int, int, Hilos*, int) {}
  bool begin(int, int) { return true; }
  void clearDisplay() { texto[0] = 0; }
  void setTextColor(int) {}
  void setTextSize(int) {}
  void fillRect(int, int, int, int, int) {}
  void setCursor(int, int) {}
  void print(const char* s) { strcat(strcat(texto, s), " / "); }
  void display() { pasar(24000); printf("OLED %s\r\n", texto); }
};
