// Lee un WAV de 16 kHz mono int16 (cabecera estándar de 44 bytes) y escribe
// la matriz log-mel en texto, para compararla con la referencia en Python.
#include <cstdio>
#include <vector>
#include "log_mel.h"

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "uso: %s entrada.wav salida.txt\n", argv[0]); return 1; }
  FILE* f = fopen(argv[1], "rb");
  if (!f) return 1;
  fseek(f, 44, SEEK_SET);
  std::vector<int16_t> audio(MEL_FS, 0);
  size_t leidas = fread(audio.data(), sizeof(int16_t), MEL_FS, f);
  fclose(f);
  (void)leidas;
  static float salida[MEL_TRAMAS * MEL_BANDAS];
  logmel::calcular(audio.data(), salida);
  FILE* o = fopen(argv[2], "w");
  for (int t = 0; t < MEL_TRAMAS; t++) {
    for (int b = 0; b < MEL_BANDAS; b++) fprintf(o, b ? " %.7g" : "%.7g", salida[t * MEL_BANDAS + b]);
    fprintf(o, "\n");
  }
  fclose(o);
  return 0;
}
