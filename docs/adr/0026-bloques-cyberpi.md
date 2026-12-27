# ADR 0026: bloques para usar el modelo en la CyberPi

- Estado: propuesta (2026-12-27), pendiente de que David la valide en mBlock y en su placa. David pidió poder cargarlo como extensión en ide.mblock.cc. El diseño es decisión propia.

## Una extensión para todos los modelos

- En las pruebas de David, una extensión sin publicar funciona en la web solo con la cuenta que la importó y hay que cargarla en cada proyecto. Una extensión por modelo obligaría a repetirlo cada vez que se entrena.
- `emml_modelo` no lleva ningún modelo ni depende de él. El modelo es un texto que se pega en el bloque «usar el modelo». Si algún día se publica, bastará con una vez.
- A cambio, las clases y las columnas se escriben a mano en los bloques, sin lista para elegir. Valen con tildes o sin ellas.

## El texto del modelo

- `EMML1` y, en base64, una línea de JSON y las tablas en binario. No lleva comillas ni barras que mBlock tenga que cambiar.
- mBlock enseña el texto entero en el bloque: cuanto más corto, mejor. Las tablas usan el tipo más pequeño que les sirve y los hijos de cada pregunta se guardan como distancia. En las pruebas, un árbol son unos 340 caracteres y un bosque de 50 árboles, 2.500. El tope es de 24 KB.
- Los sensores van como receta (`distancia:2,luz`). El catálogo está en la extensión: un sensor nuevo pide una versión nueva.

## El código

- `recursos/motor_bloques.py` lleva las cuentas y `cyberpi.codigo_medida`, la medida. Los nombres globales llevan el prefijo `emml_`, para no chocar con las variables del alumnado.
- mBlock trata las llaves del código como plantillas: no puede llevar ninguna. Lo comprueba una prueba.
- El código va solo en «usar el modelo», como en la extensión de la fase 1, que funcionó.

## La descarga

- Una opción del exportador `cyberpi_mblock`, «Python» o «Bloques». El .zip lleva la extensión, el texto, un ejemplo ya montado y un LEEME.
- No está comprobado que mBlock abra el ejemplo si la extensión no está publicada. Por eso el LEEME explica cómo montarlo.
