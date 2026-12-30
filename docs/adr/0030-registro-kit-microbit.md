# ADR 0030: registro de datos con el kit de micro:bit V2

- Estado: aceptada (2026-12-30), validada por David en su placa. Sigue el plan de los kits aprobado por David y las medidas de la fase 1 en su placa.

## Los pines salen de los sensores elegidos

- El kit trae más módulos que pines hay. Los analógicos se reparten P0, P1 y P2 y los digitales P16, P15, P14, P13 y P8, siempre en el orden de `SENSORES`.
- Así la receta se sigue deduciendo de los nombres de las columnas, y el programa que reconozca usará los mismos pines sin guardar nada más. **Cambiar ese orden estropea los modelos ya entrenados.**
- El reparto está también en `web/js/kits.js`, solo para enseñarlo antes de descargar. El que vale es el del servidor.

## Las cuentas

- Los sensores de la placa se miden con el `medida.ts` de siempre (ADR 0019), en el mismo bucle de 50 lecturas. Tres líneas marcadas `//#kit` llaman a `kit.ts`. Sin el kit no se incluyen, y el programa ya validado no cambia.
- De los módulos de sí o no se guarda el tiempo con señal y las veces que cambia, no «activado»: algunos dan la señal al revés.
- Se leen sin la resistencia interna (`PullNone`). Es la explicación probable de que el Reed diera siempre 0 en la fase 1; David no ha dicho si ahora va.
- Fuera: LM35 y MQ-2 (necesitan más de 3,3 V), llama (seguridad), micrófono del kit (el de la placa es mejor) y el color con led RGB y LDR, que no distinguió nada en la fase 1.

## La placa habla con el lector de los kits

- Mismo protocolo que la Arduino (ADR 0028), sin cambiar el lector. Las filas viven en el registro de datos de MakeCode.
- Se usa `flashlog` y no los bloques de `datalogger`, porque `endRow` dice si la fila ha cabido.
- El registro no tiene sitio para un identificador: se calcula de la primera fila. Si tras borrar la primera fila sale igual que la de antes, se salta.
- `getRows` busca desde el principio cada vez y deja el texto en la pila. Se piden unos 240 caracteres por llamada.
- El simulador de MakeCode no devuelve lo guardado (`getRows` está vacío). `tests/placa_microbit/placa.mjs` lo imita con un reloj ficticio.
