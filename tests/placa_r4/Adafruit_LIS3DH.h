#pragma once
enum { LIS3DH_RANGE_4_G, LIS3DH_DATARATE_100_HZ };
struct sensors_event_t { struct { float x, y, z; } acceleration; };
struct Adafruit_LIS3DH {
  int n = 0;
  bool begin(int) { return true; }
  void setRange(int) {}
  void setDataRate(int) {}
  bool getEvent(sensors_event_t* e) {
    pasar(2100);
    float f = placa.varia ? millis() / 1000 * 7 % 11 * 1.37f : 1;
    e->acceleration = {n++ % 2 ? f : -f, 0, 9.81f};
    return true;
  }
};
