// Filas guardadas en los 8 KB de la placa que se conservan sin corriente.
// Al principio, quién las escribió: marca, huella del programa (sensores y clases) e identificador.
// Después, una fila tras otra: clase, dos bytes por medida y una suma de comprobación. Lo borrado vale 0xFF.
#pragma once
#include <DataFlashBlockDevice.h>
#include "sensores.h"

const uint32_t MARCA = 0x314D4D45, INICIO = 16;
const uint32_t LARGO = 2 + 2 * N_COLUMNAS;

struct Portada { uint32_t marca, huella, id, suma; };

bool memoriaLista = false;      // la portada es de este programa
bool memoriaAjena = false;      // hay filas de un programa con otros sensores u otras clases
uint32_t idDatos = 0, filas = 0;

DataFlashBlockDevice& flash() { return DataFlashBlockDevice::getInstance(); }
uint32_t caben() { return (flash().size() - INICIO) / LARGO; }

uint8_t comprobacion(const uint8_t* b) {
  uint8_t s = 0x5A;
  for (uint32_t i = 0; i < LARGO - 1; i++) s = (uint8_t)(s * 31 + b[i]);
  return s;
}

void abrirMemoria() {
  flash().init();
  Portada p;
  flash().read(&p, 0, sizeof p);
  bool valida = p.marca == MARCA && p.suma == (p.marca ^ p.huella ^ p.id);
  memoriaLista = valida && p.huella == HUELLA;
  memoriaAjena = valida && !memoriaLista;
  idDatos = memoriaLista ? p.id : 0;
  filas = 0;
  uint8_t clase = 0;
  while (memoriaLista && filas < caben()) {
    flash().read(&clase, INICIO + filas * LARGO, 1);
    if (clase == 0xFF) break;
    filas++;
  }
}

// Borra todo y pone una portada nueva. Da false si la memoria no queda limpia.
bool empezarMemoria() {
  memoriaLista = memoriaAjena = false;
  filas = 0;
  flash().erase(0, flash().size());
  uint8_t b[64];
  for (uint32_t p = 0; p < flash().size(); p += sizeof b) {
    flash().read(b, p, sizeof b);
    for (uint8_t x : b) if (x != 0xFF) return false;
  }
  uint32_t id = (uint32_t)(micros() * 2654435761UL) ^ ((uint32_t)analogRead(A3) << 20);
  Portada p = {MARCA, HUELLA, id, 0};
  p.suma = p.marca ^ p.huella ^ p.id;
  flash().program(&p, 0, sizeof p);
  abrirMemoria();
  return memoriaLista;
}

bool leerFila(uint32_t n, uint8_t& clase, int16_t* fila) {
  uint8_t b[LARGO];
  flash().read(b, INICIO + n * LARGO, LARGO);
  clase = b[0];
  memcpy(fila, b + 1, 2 * N_COLUMNAS);
  return clase < N_CLASES && b[LARGO - 1] == comprobacion(b);
}

bool guardarFila(uint8_t clase, const int16_t* fila) {
  uint8_t b[LARGO];
  b[0] = clase;
  memcpy(b + 1, fila, 2 * N_COLUMNAS);
  b[LARGO - 1] = comprobacion(b);
  flash().program(b, INICIO + filas * LARGO, LARGO);
  filas++;
  int16_t leida[N_COLUMNAS];
  uint8_t c;
  return leerFila(filas - 1, c, leida) && c == clase && !memcmp(leida, fila, sizeof leida);
}
