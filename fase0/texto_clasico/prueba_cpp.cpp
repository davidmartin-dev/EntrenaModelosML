// Lee frases (una por línea) y escribe las probabilidades de cada clase.
#include <cstdio>
#include <cstring>
#include "clasificador_texto.h"

int main() {
  char linea[512];
  float prob[TXT_CLASES];
  while (fgets(linea, sizeof(linea), stdin)) {
    linea[strcspn(linea, "\n")] = 0;
    texto::clasificar(linea, prob);
    for (int c = 0; c < TXT_CLASES; c++) printf(c ? " %.6f" : "%.6f", prob[c]);
    printf("\n");
  }
  return 0;
}
