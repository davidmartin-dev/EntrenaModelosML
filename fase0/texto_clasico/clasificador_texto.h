// Clasificador de texto lineal para Arduino UNO R4, ESP32 y similares.
// Sin memoria dinámica: la RAM usada es un vector de TXT_VOCAB floats como
// máximo si se usa TF-IDF, y TXT_CLASES floats para las puntuaciones.
#pragma once
#include <math.h>
#include <string.h>
#include "modelo_texto.h"

namespace texto {

// Convierte un carácter UTF-8 de 2 bytes (á, é, ñ...) en su letra base.
static char base_utf8(unsigned char a, unsigned char b) {
  if (a == 0xC3) {
    static const char tabla[64] = {
      'a','a','a', 0 ,'a', 0 , 0 ,'c','e','e','e','e','i','i','i','i',
       0 ,'n','o','o','o', 0 ,'o', 0 , 0 ,'u','u','u','u', 0 , 0 , 0 ,
      'a','a','a', 0 ,'a', 0 , 0 ,'c','e','e','e','e','i','i','i','i',
       0 ,'n','o','o','o', 0 ,'o', 0 , 0 ,'u','u','u','u', 0 , 0 , 0 };
    if (b >= 0x80 && b < 0xC0) return tabla[b - 0x80];
  }
  return 0;
}

static int buscar(const char* palabra) {
  int lo = 0, hi = TXT_VOCAB - 1;
  while (lo <= hi) {
    int mid = (lo + hi) / 2;
    int c = strcmp(palabra, TXT_PALABRAS + TXT_DESPLAZ[mid]);
    if (c == 0) return mid;
    if (c < 0) hi = mid - 1; else lo = mid + 1;
  }
  return -1;
}

// Rellena prob[TXT_CLASES] y devuelve el índice de la clase más probable.
static int clasificar(const char* frase, float* prob) {
  static float valor[TXT_VOCAB];
  memset(valor, 0, sizeof(valor));
  char palabra[32];
  int n = 0;
  for (const unsigned char* p = (const unsigned char*)frase;; p++) {
    char c = 0;
    if (*p >= 'A' && *p <= 'Z') c = *p - 'A' + 'a';
    else if ((*p >= 'a' && *p <= 'z') || (*p >= '0' && *p <= '9')) c = *p;
    else if (*p >= 0xC0 && p[1]) { c = base_utf8(p[0], p[1]); p++; }
    if (c && n < 31) { palabra[n++] = c; continue; }
    if (n) { palabra[n] = 0; int i = buscar(palabra); if (i >= 0) valor[i] += 1; n = 0; }
    if (!*p) break;
  }
#if TXT_USA_IDF
  for (int i = 0; i < TXT_VOCAB; i++) valor[i] *= TXT_IDF[i];
#endif
#if TXT_NORMA_L2
  float s = 0; for (int i = 0; i < TXT_VOCAB; i++) s += valor[i] * valor[i];
  if (s > 0) { s = sqrtf(s); for (int i = 0; i < TXT_VOCAB; i++) valor[i] /= s; }
#endif
  float maximo = -1e30f; int mejor = 0;
  for (int c = 0; c < TXT_CLASES; c++) {
    float acc = TXT_SESGOS[c];
    for (int i = 0; i < TXT_VOCAB; i++) if (valor[i] != 0) acc += valor[i] * TXT_PESOS[c][i];
    prob[c] = acc;
    if (acc > maximo) { maximo = acc; mejor = c; }
  }
  float suma = 0;
  for (int c = 0; c < TXT_CLASES; c++) { prob[c] = expf(prob[c] - maximo); suma += prob[c]; }
  for (int c = 0; c < TXT_CLASES; c++) prob[c] /= suma;
  return mejor;
}

}  // namespace texto
