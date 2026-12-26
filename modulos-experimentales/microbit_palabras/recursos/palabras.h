#pragma once
#include <stdint.h>
#define PAL_ANILLO 2048  // muestras de sonido guardadas (0,18 s); potencia de 2
namespace palabrasML {
void reiniciar();
void trama(const int16_t *anillo, unsigned desde);
bool lista();
void evaluar(float *salida);  // PAL_K probabilidades, de 0 a 1
void ceder();  // la llama «evaluar» cada poco, para que el resto del programa no espere
}
