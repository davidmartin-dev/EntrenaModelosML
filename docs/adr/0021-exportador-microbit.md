# ADR 0021: exportador a MakeCode para micro:bit V2

- Estado: propuesta (2026-12-26), pendiente de que David la valide. David pidió un exportador experimental
  para la 2.1.0. El modo de hacerlo son decisiones propias.

## Un proyecto, no una extensión ni un .hex

- Se entrega un `.mkcd`: el servidor no compila (ADR 0009) y el alumnado ve y cambia el programa con bloques.
- Los bloques van dentro del proyecto (`bloques.ts`), con los nombres de las clases en un desplegable. No hace
  falta publicar una extensión en GitHub. A cambio, al volver a entrenar hay que copiar a mano el programa.

## La misma medida y las mismas cuentas

- `medida.ts` es el archivo del programa de registro, y `modelo.ts` suma los mismos votos enteros que el
  servidor. Por eso solo admite modelos con las columnas de una micro:bit, umbrales enteros y sin normalizar.

## Medidas de un segundo, seguidas

- Una ventana que avanzara cada cuarto de segundo respondería antes, pero necesita otro código de medida
  distinto del de registro. Se puede revisar si en las actividades la respuesta resulta lenta.
- La clase cambia con una sola medida, para no perder gestos cortos. Un bloque pide más medidas iguales.
- Lo que programa el alumnado se ejecuta aparte, para no parar la medida. «Al empezar» no se repite si sus
  bloques aún no han acabado.

## «No lo sé»

- Sale cuando la clase ganadora tiene menos del 60 % de los votos. Es un bloque visible en «al iniciar», para
  que se pueda cambiar y explicar. No detecta movimientos nunca vistos: para eso hace falta otra clase.
