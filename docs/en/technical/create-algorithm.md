# Guide: creating an algorithm

> English version of [crear-algoritmo.md](../../tecnica/crear-algoritmo.md). If the two differ, the Spanish version is the reference.

This guide builds, step by step, the example module `ejemplos/modulos/texto_centroide`, a simple text classifier, and installs it from the panel. The full format reference is in [../modules.md](../modules.md).

**What the algorithm does:** each class is summarised in its "average sentence", that is, how many times on average each word appears in its sentences. A new sentence goes to the class whose average sentence is most similar to it (cosine similarity).

## 1. The folder

```
texto_centroide/
├── manifest.toml
├── modulo.py
└── locales/
    ├── es.json
    └── en.json
```

The folder name is the module's `id`: lowercase letters, digits and `_`. That `id` can't be the same as a built-in module's.

## 2. The manifest

```toml
id = "texto_centroide"
api = 1                     # version of the module interface
version = "1.1.0"           # when it changes, the platform tests the module again
tipos = ["texto"]           # texto, imagen, audio (text, image, audio)
nivel = "principiante"      # which group of the list students see it in (beginner)
orden = 50
pausable = false            # training is instant: no pause needed
destinos = ["turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4", "python", "html"]
dependencias = ["numpy"]
licencia = "MIT"

[coste]                     # duration estimate, in seconds: 0.3 + 0.0003 per example
fijo = 0.3
por_ejemplo = 0.0003

[[parametros]]              # the website generates the form from this list
nombre = "validacion"
tipo = "opcion"
defecto = "20"
avanzado = true
opciones = [{ valor = "0" }, { valor = "20" }, { valor = "30" }]
```

- The `[coste]` formula only needs to be approximate: the platform corrects it by itself with each training's real duration ([queue.md](queue.md#estimate-and-calibration)).
- `destinos` says what the model can be downloaded to. For that you have to write `portable()` (step 4). If it is left empty, the model can only be used in *Tests*.

## 3. The texts

`locales/es.json` (required) and one for each additional language. They hold the name and description students see, the explanation of how it learns and the parameter labels:

```json
{
  "nombre": "Frase media (ejemplo instalable)",
  "descripcion": "Resume cada clase en su «frase media» y elige la que más se parece a la frase nueva.",
  "como_aprende": "Cuenta las palabras de las frases de cada clase y hace la media...",
  "saber_mas": "## Cómo aprende\n1. Separa cada frase en palabras.\n...",
  "parametro.validacion.etiqueta": "Ejemplos reservados para validar",
  "parametro.validacion.ayuda": "Se apartan para medir los aciertos con ejemplos que el modelo no ha visto.",
  "parametro.validacion.opcion.20": "20 %"
}
```

`saber_mas` is Markdown and appears in the "Learn more..." window. Write it for students: what the algorithm does, when it is a good choice and what each parameter changes. To translate it into the platform's other languages, see [../translating.md](../translating.md).

## 4. The code

`modulo.py` defines a `Modulo` class that inherits from `Algoritmo`:

```python
import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto

TEMPERATURA = 10.0


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        control.paso(0.1, "Leyendo frases")                       # progress from 0 to 1 and message
        frases = [leer_texto(r) for r, _ in datos.ejemplos]       # datos.ejemplos: (path, class)
        y = np.asarray(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)   # uses the "validacion" parameter
        ...                                                       # compute the average sentences
        entreno.guardar_json(salida, {"clases": datos.clases, "vocabulario": vocabulario,
                                      "centroides": centroides.round(5).tolist()})
        return entreno.resultado(reales, predichas, datos.clases, not len(valid_idx))

    def predecir(self, carpeta, entradas):
        m = entreno.leer_json(carpeta)
        return [probabilidades(m, texto.texto_de(e)) for e in entradas]   # one list per input

    def portable(self, carpeta):
        m = entreno.leer_json(carpeta)
        rasgos = {"tipo": "bolsa", "vocabulario": [...], "norma_l2": True, "idf": None}
        cabeza = portable.cabeza_lineal(centroides.T * TEMPERATURA, np.zeros(len(m["clases"])))
        return portable.modelo("texto", "centroide", m["clases"], rasgos, cabeza)
```

The complete file, with comments, is in `ejemplos/modulos/texto_centroide/modulo.py`. The important points:

- **`entrenar()`** receives the examples already normalised: UTF-8 texts, JPEGs of 512 px at most or 1 s WAVs at 16 kHz. It saves the model in the `salida` folder and returns the metrics. `entreno.resultado()` computes the accuracy, the hits per class and the confusion matrix.
- **`control.paso()`** should be called at least once per second. If the students cancel, it raises an exception by itself; pausable modules also save their state in `punto` when it returns `"pausar"`.
- **`predecir()`** returns, for each input, one probability per class.
- **`portable()`** translates the model into the common format used by the exporters ([../exporters.md](../exporters.md)). The average sentence is exactly a normalised "bag of words" followed by a linear layer, so it is described with pieces that already exist and works for every target. For Keras networks there is `portable.red_keras(red)`.
- `ErrorModulo("message")` shows the message to students as it is.

The pieces in `entrenamodelosml/modulos/comun/` save work: text tokenising, image and audio feature cache, base networks (MobileNet, YAMNet), Keras training with pause...

## 5. Testing it without installing it

Copy the folder into the data folder of a development installation and run the same test the panel does:

```bash
cp -r ejemplos/modulos/texto_centroide datos/modulos/
venv/bin/entrenamodelosml probar-modulo texto_centroide
# texto_centroide: prueba correcto. texto: exactitud 100%
```

The test does this:

1. Trains with a synthetic dataset of each type in `tipos`.
2. Checks that `predecir()` gives one probability per class.
3. If there are `destinos`, checks that the portable model recognises the same as the server.

For debugging, the quickest way is to start `entrenamodelosml servir` and train from the website: errors appear in the log (`datos/registros/entrenamodelosml.log`).

## 6. Packaging and installing it

```bash
python ejemplos/modulos/empaquetar.py texto_centroide     # creates ejemplos/modulos/texto_centroide.zip
```

In *Administration → Modules → Install*, upload the .zip:

1. The module stays disabled and its test is queued.
2. If it passes, it is enabled by itself and appears in "2. Build model" in text projects.
3. If it is missing Python packages (`dependencias`), the panel offers to install them with pip.

To publish a new version, upload the .zip with a higher `version` and tick *Replace if already installed*.

The automatic test `tests/test_administracion.py::test_ejemplos_instalables_de_la_guia` does this whole walkthrough: it installs, trains and downloads.
