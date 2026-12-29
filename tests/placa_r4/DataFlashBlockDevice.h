// Los 8 KB que se conservan: en el archivo FLASH. Como en la placa, escribir solo puede poner bits a 0.
#pragma once
#include "Arduino.h"
struct DataFlashBlockDevice {
  uint8_t m[8192];
  static DataFlashBlockDevice& getInstance() { static DataFlashBlockDevice d; return d; }
  void init() {
    memset(m, 0xFF, sizeof m);
    if (FILE* f = fopen(getenv("FLASH"), "rb")) { if (fread(m, 1, sizeof m, f)) {} fclose(f); }
  }
  void guardar() { FILE* f = fopen(getenv("FLASH"), "wb"); fwrite(m, 1, sizeof m, f); fclose(f); }
  int read(void* b, uint32_t a, uint32_t n) { memcpy(b, m + a, n); return 0; }
  int program(const void* b, uint32_t a, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
      if (m[a + i] != 0xFF) printf("ERROR escribe sin borrar %u\n", a + i);
      if (!placa.rota) m[a + i] &= ((const uint8_t*)b)[i];
    }
    pasar(1300);
    guardar();
    return 0;
  }
  int erase(uint32_t a, uint32_t n) {
    if (a % 1024 || n % 1024) puts("ERROR borrado a medias");
    memset(m + a, 0xFF, n);
    pasar(30000);
    guardar();
    return 0;
  }
  uint32_t size() { return sizeof m; }
};
