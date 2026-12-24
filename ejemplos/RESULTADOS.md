# Exactitud de los algoritmos con los conjuntos de ejemplo

Generado con `ejemplos/evaluar.py` el 2026-12-21 en x86_64, 4 hilos, sin GPU.
Cada conjunto se importa en un proyecto y se entrena con los parámetros por defecto de cada algoritmo,
reservando el 30 % de los ejemplos de cada clase para validar (no se usan para aprender).
La exactitud es la proporción de esos ejemplos de validación que el modelo clasifica bien.
El tiempo incluye leer los ejemplos, calcular rasgos o embeddings, entrenar y convertir a 8 bits.


## Asistente de clase

Clases: dar_gracias (30), despedirse (30), pedir_ayuda (30), saludar (30).

| Algoritmo | Módulo | Exactitud | En 8 bits (placa) | Tamaño | Tiempo | Nota |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Cuenta de palabras (Naive Bayes) | `texto_naive_bayes` | 86% |  | 13 KB | 1 s |  |
| Palabras importantes (regresión logística) | `texto_regresion` | 86% |  | 16 KB | 0 s |  |
| Red neuronal de palabras | `texto_red` | 86% |  | 49 KB | 8 s |  |

## Flores

Clases: margarita (60), girasol (60), tulipan (60).

| Algoritmo | Módulo | Exactitud | En 8 bits (placa) | Tamaño | Tiempo | Nota |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Reconocedor de imágenes (MobileNet) | `imagen_mobilenet` | 83% |  | 16 KB | 14 s |  |
| Reconocedor de imágenes (MobileNet) | `imagen_mobilenet` | 83% |  | 16 KB | 6 s | con caché |
| Parecido a los ejemplos (k vecinos) | `imagen_knn` | 87% |  | 316 KB | 0 s |  |
| Reconocedor de imágenes para placas (MobileNet 96 px) | `imagen_mobilenet96` | 85% | 83% | 647 KB | 19 s |  |
| Red convolucional pequeña desde cero | `imagen_cnn` | 56% | 52% | 124 KB | 13 s |  |

## Órdenes de voz

Clases: yes (60), no (60), left (60), right (60).

| Algoritmo | Módulo | Exactitud | En 8 bits (placa) | Tamaño | Tiempo | Nota |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Reconocedor de sonidos (espectrograma) | `audio_cnn` | 75% | 75% | 121 KB | 13 s |  |
| Huella del sonido (MFCC + árboles) | `audio_mfcc` | 54% |  | 494 KB | 1 s |  |
| Reconocedor de sonidos con YAMNet | `audio_yamnet` | 51% |  | 17 KB | 74 s |  |
| Reconocedor de sonidos con YAMNet | `audio_yamnet` | 51% |  | 17 KB | 6 s | con caché |

## Movimiento (simulado)

Añadido el 2026-12-23 (versión 2.0, fase 1). Filas de acelerómetro **simuladas** con `ejemplos/numeros_movimiento/generar.py`, no medidas reales: sirven para probar la plataforma.

Clases: andando (40), corriendo (40), quieto (40), saltando (40).

| Algoritmo | Módulo | Exactitud | En 8 bits (placa) | Tamaño | Tiempo | Nota |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Árbol de decisión | `numeros_arbol` | 92% |  | 3 KB | 1 s |  |
| Vecinos más cercanos | `numeros_vecinos` | 88% |  | 4 KB | 0 s |  |
| Bosque aleatorio | `numeros_bosque` | 96% |  | 152 KB | 0 s |  |
| Red neuronal pequeña | `numeros_red` | 92% |  | 18 KB | 0 s |  |
