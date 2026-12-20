// Ejemplo de sketch generado: escribe una frase en el monitor serie (115200
// baudios) y la placa responde con la clase reconocida y su confianza.
// Probado en compilación para Arduino UNO R4 (Cortex-M4) y ESP32-S3.
#include "clasificador_texto.h"

void setup() {
  Serial.begin(115200);
  while (!Serial) {}
  Serial.println("Escribe una frase:");
}

void loop() {
  if (!Serial.available()) return;
  String frase = Serial.readStringUntil('\n');
  float prob[TXT_CLASES];
  int clase = texto::clasificar(frase.c_str(), prob);
  Serial.print("Clase: ");
  Serial.print(TXT_NOMBRES[clase]);
  Serial.print("  confianza: ");
  Serial.print(prob[clase] * 100, 1);
  Serial.println(" %");
}
