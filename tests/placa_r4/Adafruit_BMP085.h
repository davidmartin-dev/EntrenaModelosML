#pragma once
struct Adafruit_BMP085 { bool begin() { return true; } int32_t readPressure() { pasar(20000); return 93456; } };
