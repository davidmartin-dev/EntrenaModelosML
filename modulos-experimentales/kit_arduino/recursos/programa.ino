// {{titulo}}
// EntrenaModelosML - Arduino UNO R4 WiFi (experimental)
//
{{conexiones}}
//
{{bibliotecas}}

#include "reconocer.h"

// ===== {{t.tu_parte}} =====

enum { NO_LO_SE = -1, {{enum}} };

// {{t.ayuda_seguridad}}
const int SEGURIDAD = {{seguridad}};

// {{t.ayuda_empezar}}
// led(true), led(false), pitar(2)
void alEmpezar(int clase) {
  switch (clase) {
{{casos}}
    case NO_LO_SE:
      led(false);
      break;
  }
}

// {{t.ayuda_medida}}
// valorDe("{{columna}}")
void enCadaMedida(int clase, int seguridad) {
}

// ===== {{t.no_cambiar}} =====

void setup() {
  prepararPlaca();
}

void loop() {
  bool medido = reconocer(SEGURIDAD);
  if (haCambiado) alEmpezar(clase);
  if (medido) enCadaMedida(clase, seguridad);
}
