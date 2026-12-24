# Built-in algorithms

> English version of [algoritmos.md](../algoritmos.md). If the two differ, the Spanish version is the reference.

Fourteen modules in `entrenamodelosml/modulos/integrados/` (ten from 1.0 and four for numbers from 2.0), plus the test module `demo_lineal`, which is not enabled on installation. They all accept a parameter "Examples kept aside for validation" (0, 20 or 30 %; 20 % by default) and return accuracy, hits per class and confusion matrix. Parameters marked as advanced are only shown with "Show advanced options".

| Type | Module | Name on the website | Level | Pause | Targets | Needs |
| --- | --- | --- | --- | --- | --- | --- |
| Text | `texto_naive_bayes` | Word counts (Naive Bayes) | beginner | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython | scikit-learn |
| Text | `texto_regresion` | Important words (logistic regression) | beginner | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython | scikit-learn |
| Text | `texto_red` | Word neural network | advanced | yes | TurboWarp, App Inventor, ESP32-S3/P4 | TensorFlow |
| Image | `imagen_mobilenet` | Image recogniser (MobileNet) | beginner | yes | TurboWarp, App Inventor | TensorFlow |
| Image | `imagen_knn` | Closest examples (k nearest neighbours) | beginner | no | TurboWarp | TensorFlow |
| Image | `imagen_mobilenet96` | Image recogniser for boards (MobileNet 96 px) | advanced | yes | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Image | `imagen_cnn` | Small convolutional network from scratch | advanced | yes | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Audio | `audio_cnn` | Sound recogniser (spectrogram) | beginner | yes | ESP32-S3/P4, TurboWarp, App Inventor | TensorFlow, ai-edge-litert |
| Audio | `audio_mfcc` | Sound fingerprint (MFCC + trees) | beginner | no | ESP32-S3/P4, TurboWarp, App Inventor | scikit-learn |
| Audio | `audio_yamnet` | Sound recogniser with YAMNet | advanced | yes | TurboWarp | TensorFlow, tf-keras |
| Numbers | `numeros_arbol` | Decision tree (drawn on the model sheet) | beginner | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |
| Numbers | `numeros_vecinos` | Nearest neighbours (Euclidean) | beginner | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | — |
| Numbers | `numeros_bosque` | Random forest | advanced | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |
| Numbers | `numeros_red` | Small neural network (MLP, without TensorFlow) | advanced | no | TurboWarp, App Inventor, ESP32-S3/P4, UNO R4, MicroPython, Python, HTML | scikit-learn |

## Installation

- `pip install entrenamodelosml` installs the scikit-learn modules. Neural networks need the extra: `pip install "entrenamodelosml[redes]"` (TensorFlow for CPU, tf-keras and ai-edge-litert, about 600 MB).
- If a package is missing, the module appears disabled in *Administration*, with the missing package. Once it is installed and the service restarted, it is available again.
- `entrenamodelosml descargar-pesos` downloads the pretrained networks to `<data>/pesos/` and checks their SHA-256 hash: MobileNetV2 0.35 at 224 and 96 px (2 MB each) and YAMNet (15 MB), all under the Apache 2.0 licence. If the server has no Internet, they can be copied by hand. If they are missing, they are downloaded the first time they are needed.

## Shared pieces (`entrenamodelosml/modulos/comun/`)

| File | What it does |
| --- | --- |
| `texto.py` | Tokeniser from the specification (ADR 0003) and the common linear form of Naive Bayes and logistic regression: vocabulary, weights per class, biases and, for TF-IDF, idf and L2 norm. The server's prediction uses that form, the same one that is exported |
| `audio.py` | 49 × 40 log-mel (the phase 0 specification, vectorised), MFCC (13-coefficient DCT; 78 summary values: mean and deviation over the whole second and mean over 4 segments) and augmentation (shift of up to 0.1 s, volume and noise) |
| `imagen.py` | Loading at a fixed size and augmentation (flip, ±15° rotation, zoom and brightness) |
| `cache.py` | Feature cache per example in `proyectos/<id>/cache/<feature>/`. The key is the example's id and its file date; augmented variants are deterministic. Training deletes the features of examples no longer used |
| `bases.py` | Base networks: MobileNetV2 0.35 (224 px, the one Teachable Machine uses; and 96 px) and YAMNet |
| `transferencia.py` | Cached embeddings + final dense layer |
| `entreno.py` | Split into training and validation, metrics, Keras networks with pause (they save the network and the epoch in the checkpoint) and conversion to TFLite int8 |
| `yamnet/` | Copy of the YAMNet code from tensorflow/models (Apache 2.0) |
| `numeros.py` | Base for the number algorithms: reads the rows, normalises each column (mean and deviation, saved with the model), trains the classifier, measures and exports. Also the tree drawing, the importance of each column, the Euclidean k nearest neighbours (computed by hand, the same as in the engines) and the conversion of a scikit-learn MLP into a portable network |

- **Cache**: the first time, the embeddings are computed (about 10 ms per image). After that, retraining with other parameters only trains the final layer. `imagen_knn` uses the same embeddings as `imagen_mobilenet`.
- **Augmentation**: for images and audio, "2 variants per example" triples the training examples. The variants are never used for validation.
- **Quantisation**: the board modules convert the model to TFLite int8 at the end and measure its accuracy with the validation examples ("Hits on the board (8 bits)" on the model sheet).
- **Threads**: each job uses `cores / workers` threads (variable `EMML_HILOS`), so several trainings at once don't get in each other's way.
- **Saved model**: each module saves a `modelo.json` (algorithm, classes and what the export needs) and its weights in the model folder: `cabeza.npz`, `red.keras`, `modelo_int8.tflite`, `vecinos.npz` or `clasificador.pkl`.

## Accuracy with the example datasets

`ejemplos/preparar.py` generates three .zip files ready to import and `ejemplos/evaluar.py` trains them with every algorithm. Full results in [ejemplos/RESULTADOS.md](../../ejemplos/RESULTADOS.md). Validation: 30 % of each class.

| Dataset | Examples | Best algorithm | Accuracy |
| --- | --- | --- | --- |
| Class assistant (Spanish text, written for the project) | 4 classes × 30 sentences | The three text ones | 86 % |
| Flowers (flower_photos, CC BY 2.0) | 3 classes × 60 photos | k neighbours / MobileNet 96 / MobileNet | 87 % / 85 % (83 % at 8 bits) / 83 % |
| Voice commands (Speech Commands, CC BY 4.0) | 4 classes × 60 recordings of 1 s | Spectrogram + CNN | 75 % (also at 8 bits) |

Conclusions:

- With few examples, it is best to start from a pretrained network: MobileNet for images; for audio, the CNN on the spectrogram.
- The image CNN from scratch only reaches 56 %, as in phase 0: it stays as an advanced option for experimenting.
- YAMNet is designed for environmental sounds (bells, animals, instruments), not for words: with the voice commands it stays at 51 %.
- Quantising to 8 bits costs at most 4 points of accuracy.
