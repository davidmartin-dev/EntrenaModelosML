#pragma once
#include <stdint.h>
#define PAL_ANILLO 2048  // muestras de sonido guardadas (0,18 s); potencia de 2
namespace palabraML {
void reiniciar();
void trama(const int16_t *anillo, unsigned desde);
bool lista();
float evaluar();
void ceder();  // la llama «evaluar» cada poco, para que el resto del programa no espere
}
