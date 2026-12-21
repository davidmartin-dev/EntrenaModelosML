# ADR 0009: el servidor no compila los sketches de placas

- Estado: aceptada (decisión de David, 2026-12-22)

## Contexto

En la fase 6 la descarga para placas podía compilar el sketch con arduino-cli («Comprobar que
compila»). Se probó también un servicio de compilación aparte, con su cola. Pero que un sketch
compile y funcione depende de muchas cosas que la plataforma no conoce ni controla: la placa
concreta, su procesador, la PSRAM y la flash, las particiones, los sensores conectados y las
versiones del IDE, del paquete de placas y de las librerías. Un «compila» del servidor no garantiza
nada en el equipo del alumnado, y compilar pesa más que entrenar.

## Decisión

- La plataforma no compila. Se quitan la opción, la configuración `[exportar] arduino_cli` y el
  servicio de compilación.
- El `LEEME.md` de cada descarga para placas incluye «Compilar y cargar en tu ordenador», generado
  para la placa y las opciones elegidas: programas, paquete de placas con la versión probada,
  librerías que usa ese sketch, ajustes del menú *Herramientas*, comandos de arduino-cli y
  problemas habituales.
- La calidad de los sketches se asegura en desarrollo: las pruebas compilan con arduino-cli las
  combinaciones de placa, entrada y algoritmo, y comparan el motor de C++ con el servidor.
