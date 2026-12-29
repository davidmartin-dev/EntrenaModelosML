#pragma once
#include "Arduino.h"
struct Hilos {
  int d = 0;
  void begin() {}
  void setWireTimeout(int) {}
  void beginTransmission(int x) { d = x; }
  int endTransmission() { return (d == 0x19 ? placa.acel : d == 0x77 ? placa.presion : placa.oled) ? 0 : 2; }
};
extern Hilos Wire;
