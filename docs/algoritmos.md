# Algoritmos integrados (fase 4)

Catorce módulos en `entrenamodelosml/modulos/integrados/` (diez de la 1.0 y cuatro de números de la 2.0), más el módulo de prueba `demo_lineal`, que no se habilita al instalar. Todos aceptan un parámetro «Ejemplos reservados para validar» (0, 20 o 30 %; por defecto 20 %) y devuelven exactitud, aciertos por clase y matriz de confusión. Los parámetros marcados como avanzados solo se ven con «Mostrar opciones avanzadas».

| Tipo | Módulo | Nombre en la web | Nivel | Pausa | Destinos (fase 6) | Necesita |
| --- | --- | --- | --- | --- | --- | --- |
| Texto | `texto_naive_bayes` | Cuenta de palabras (Naive Bayes) | principiante | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython | scikit-learn |
| Texto | `texto_regresion` | Palabras importantes (regresión logística) | principiante | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython | scikit-learn |
| Texto | `texto_red` | Red neuronal de palabras | avanzado | sí | TurboWarp, App Inventor, ESP32-S3/P4 | TensorFlow |
| Imagen | `imagen_mobilenet` | Reconocedor de imágenes (MobileNet) | principiante | sí | TurboWarp, App Inventor | TensorFlow |
| Imagen | `imagen_knn` | Parecido a los ejemplos (k vecinos) | principiante | no | TurboWarp | TensorFlow |
| Imagen | `imagen_mobilenet96` | Reconocedor de imágenes para placas (MobileNet 96 px) | avanzado | sí | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Imagen | `imagen_cnn` | Red convolucional pequeña desde cero | avanzado | sí | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Audio | `audio_cnn` | Reconocedor de sonidos (espectrograma) | principiante | sí | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Audio | `audio_mfcc` | Huella del sonido (MFCC + árboles) | principiante | no | ESP32-S3/P4, TurboWarp, App Inventor | scikit-learn |
| Audio | `audio_yamnet` | Reconocedor de sonidos con YAMNet | avanzado | sí | TurboWarp | TensorFlow, tf-keras |
| Números | `numeros_arbol` | Árbol de decisión (se dibuja en la ficha) | principiante | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |
| Números | `numeros_vecinos` | Vecinos más cercanos (euclídea) | principiante | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | — |
| Números | `numeros_bosque` | Bosque aleatorio | avanzado | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |
| Números | `numeros_red` | Red neuronal pequeña (MLP, sin TensorFlow) | avanzado | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |

## Instalación

- `pip install entrenamodelosml` instala los módulos de scikit-learn. Para las redes neuronales hace falta el extra: `pip install "entrenamodelosml[redes]"` (TensorFlow para CPU, tf-keras y ai-edge-litert, unos 600 MB).
- Si falta un paquete, el módulo aparece en *Administración* deshabilitado y con el paquete que falta. Al instalarlo y reiniciar, vuelve a estar disponible.
- `entrenamodelosml descargar-pesos` descarga las redes preentrenadas a `<datos>/pesos/` y comprueba su huella SHA-256: MobileNetV2 0,35 de 224 y de 96 px (2 MB cada una) y YAMNet (15 MB), todas con licencia Apache 2.0. Si el servidor no tiene Internet, se pueden copiar a mano. Si faltan, se descargan la primera vez que se necesitan.

## Piezas comunes (`entrenamodelosml/modulos/comun/`)

| Archivo | Qué hace |
| --- | --- |
| `texto.py` | Tokenizador de la especificación (ADR 0003) y forma lineal común de Naive Bayes y regresión logística: vocabulario, pesos por clase, sesgos y, en TF-IDF, idf y norma L2. La predicción del servidor usa esa forma, la misma que se exportará |
| `audio.py` | log-mel de 49 × 40 (la especificación de la fase 0, vectorizada), MFCC (DCT de 13 coeficientes; 78 valores de resumen: media y desviación en todo el segundo y media en 4 tramos) y aumentación (desplazamiento de hasta 0,1 s, volumen y ruido) |
| `imagen.py` | Carga a tamaño fijo y aumentación (volteo, giro de ±15°, zoom y brillo) |
| `cache.py` | Caché de rasgos por ejemplo en `proyectos/<id>/cache/<rasgo>/`. La clave es el id del ejemplo y la fecha de su archivo; las variantes aumentadas son deterministas. Al entrenar se borran los rasgos de ejemplos que ya no se usan |
| `bases.py` | Redes base: MobileNetV2 0,35 (224 px, la de Teachable Machine; y 96 px) y YAMNet |
| `transferencia.py` | Embeddings en caché + capa final densa |
| `entreno.py` | División en entrenamiento y validación, métricas, redes Keras con pausa (guardan la red y la época en el punto de control) y conversión a TFLite int8 |
| `yamnet/` | Copia del código de YAMNet de tensorflow/models (Apache 2.0) |
| `numeros.py` | Base de los algoritmos de números: lee las filas, normaliza cada columna (media y desviación, guardadas con el modelo), entrena el clasificador, mide y exporta. También el dibujo del árbol, la importancia de cada columna, los k vecinos euclídeos (calculados a mano, igual que en los motores) y el paso de un MLP de scikit-learn a red portable |

- **Caché**: la primera vez se calculan los embeddings (unos 10 ms por imagen). Después, reentrenar con otros parámetros solo entrena la capa final. `imagen_knn` usa los mismos embeddings que `imagen_mobilenet`.
- **Aumentación**: en imagen y audio, «2 variantes por ejemplo» triplica los ejemplos de entrenamiento. Las variantes nunca se usan para validar.
- **Cuantización**: los módulos para placa convierten el modelo a TFLite int8 al terminar y miden su exactitud con los ejemplos de validación («Aciertos en la placa (8 bits)» en la ficha).
- **Hilos**: cada trabajo usa `núcleos / trabajadores` hilos (variable `EMML_HILOS`), para que varios entrenamientos a la vez no se estorben.
- **Modelo guardado**: cada módulo guarda en la carpeta del modelo un `modelo.json` (algoritmo, clases y lo que necesita la exportación) y sus pesos: `cabeza.npz`, `red.keras`, `modelo_int8.tflite`, `vecinos.npz` o `clasificador.pkl`.

## Exactitud con los conjuntos de ejemplo

`ejemplos/preparar.py` genera tres .zip listos para importar y `ejemplos/evaluar.py` los entrena con todos los algoritmos. Resultados completos en [ejemplos/RESULTADOS.md](../ejemplos/RESULTADOS.md). Validación: 30 % de cada clase.

| Conjunto | Ejemplos | Mejor algoritmo | Exactitud |
| --- | --- | --- | --- |
| Asistente de clase (texto, escrito para el proyecto) | 4 clases × 30 frases | Los tres de texto | 86 % |
| Flores (flower_photos, CC BY 2.0) | 3 clases × 60 fotos | k vecinos / MobileNet 96 / MobileNet | 87 % / 85 % (83 % en 8 bits) / 83 % |
| Órdenes de voz (Speech Commands, CC BY 4.0) | 4 clases × 60 grabaciones de 1 s | Espectrograma + CNN | 75 % (también en 8 bits) |

Conclusiones:

- Con pocos ejemplos, lo mejor es partir de una red preentrenada: MobileNet en imagen; en audio, la CNN sobre el espectrograma.
- La CNN de imagen desde cero solo llega al 56 %, como en la fase 0: queda como opción avanzada para experimentar.
- YAMNet está pensada para sonidos del entorno (timbres, animales, instrumentos), no para palabras: con las órdenes de voz se queda en el 51 %.
- Cuantizar a 8 bits cuesta como mucho 4 puntos de exactitud.
