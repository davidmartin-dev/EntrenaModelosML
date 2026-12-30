// Arduino UNO R4 WiFi simulada, con el kit conectado: lo justo para ejecutar en el ordenador el programa del kit.
// El reloj solo avanza con las esperas y las lecturas. Con REAL=1 va a la velocidad real y lee órdenes de la entrada.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
using std::isnan; using std::max; using std::min;
enum { A0 = 14, A1, A2, A3, INPUT = 0, OUTPUT = 1, LOW = 0, HIGH = 1, HEX = 16 };

struct Placa {
  uint64_t us = 0;
  int pote = 0, boton = 0, tono = 0;     // tono: hercios de lo que suena; 0, ruido y silencio cada segundo
  bool acel = true, presion = true, ambiente = true, oled = true, rota = false;
  const bool varia = getenv("VARIA");     // cada segundo, otro movimiento y otra luz; y cuenta lo que hacen el led y el zumbador
  char pendiente[256] = "";              // lo que ha enviado el ordenador y aún no se ha leído
};
extern Placa placa;
void pasar(uint32_t us);                 // avanza el reloj y cumple el guion
inline uint32_t micros() { pasar(1); return placa.us; }
inline uint32_t millis() { return placa.us / 1000; }
inline void delay(int ms) { pasar(ms * 1000); }
inline int analogRead(int pin) {
  pasar(21);
  if (pin == A0) return placa.varia ? millis() / 1000 * 1517 % 4096 : 400;
  if (pin == A1) return placa.pote;
  // El micrófono del kit solo da media onda y se satura.
  if (pin == A2 && placa.tono) return min(4095., 1330 + max(0., 4000 * std::sin(6.283185307 * placa.tono * placa.us / 1e6)));
  if (pin == A2) return millis() / 1000 % 2 ? 2028 : 1400 + (placa.us / 21 % 2) * 2000;   // un segundo de ruido y otro de silencio
  return 7;
}
inline int digitalRead(int) { return placa.boton; }
inline void digitalWrite(int pin, int v) { if (placa.varia) printf("PIN %d %d\r\n", pin, v); }
inline void pinMode(int, int) {}
inline void analogReadResolution(int) {}
struct Cable {
  void begin(int) {}
  void print(const char* s) { fputs(s, stdout); }
  void print(int v) { printf("%d", v); }
  void print(uint32_t v, int base = 10) { printf(base == HEX ? "%X" : "%u", v); }
  void println() { puts("\r"); fflush(stdout); }
  template <class T> void println(T v) { print(v); println(); }
  int available() { return strlen(placa.pendiente); }
  int read() { char c = placa.pendiente[0]; memmove(placa.pendiente, placa.pendiente + 1, strlen(placa.pendiente)); return c; }
};
extern Cable Serial;
