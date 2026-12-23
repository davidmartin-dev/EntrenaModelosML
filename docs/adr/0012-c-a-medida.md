# ADR 0012: generador de C++ «a medida» para las placas

- Estado: aceptada (decisión propia, 2.0 fase 3, 2026-12-23)

## Contexto

Hasta la 2.0 el sketch de las placas llevaba los modelos como tablas (`modelo.h`) que recorre un
código común (`emml_nucleo.h`): un árbol son cinco tablas (hijos, columna, umbral y las
probabilidades de **todos** los nodos) y una red, tablas de pesos más llamadas a `densa()`.
Es fácil de mantener, pero ocupa más flash de la necesaria y no se puede leer. Proyectos como
[emlearn](https://github.com/emlearn/emlearn) escriben cada modelo como código C.

## Decisión

- El exportador `arduino` tiene una opción «Cómo se escribe el modelo en C++» (proyectos de números
  y de sonido): **a medida** (por defecto) o **genérico**.
- A medida (`exportadores/integrados/arduino/a_medida.py`):
  - cada árbol es una función con sus preguntas como `if/else`; solo se guardan las hojas, y las
    iguales una sola vez. En los modelos de números cada pregunta lleva un comentario con la columna y
    el umbral en sus unidades, y cada hoja la clase que da (`// pico <= 14.386`, `// quieto (100%)`);
  - las redes de capas densas y las cabezas lineales son una función por capa con los tamaños fijos
    y los pesos en `const`;
  - hace las mismas cuentas en el mismo orden que el genérico, así que las pruebas de paridad
    (diferencia < 1e-5 con el servidor) valen para los dos.
- Se quedan con el genérico, aunque se elija «a medida»: convoluciones (TensorFlow Lite Micro en
  las ESP32 o tablas), SVM, k vecinos, texto con bolsa de palabras y árboles con más de 60 000
  preguntas.
- No se usa emlearn como dependencia: el formato portable ya tiene todo lo necesario y así el
  servidor no necesita compilar ni instalar nada más.

## Consecuencias

- Los bosques ocupan entre la mitad y un tercio y se calculan 2 o 3 veces más rápido (medidas en
  `docs/exportadores.md`). Las redes densas y el árbol solo cambian unos bytes.
- El alumnado puede abrir `modelo.h` y seguir las preguntas de su árbol.
- Para comprobar el genérico, basta con elegirlo en la descarga; las pruebas compilan los dos.
