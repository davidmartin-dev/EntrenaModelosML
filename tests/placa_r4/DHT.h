#pragma once
enum { DHT11 = 11 };
struct DHT {
  DHT(int, int) {}
  void begin() {}
  float readTemperature() { return placa.ambiente && millis() > 1000 ? 21.4f : NAN; }
  float readHumidity() { return placa.ambiente && millis() > 1000 ? 45 : NAN; }
};
