# Algorithm modules

> English version of [modulos.md](../modulos.md). If the two differ, the Spanish version is the reference.

A module is a folder with two files and its texts:

```
my_algorithm/
├── manifest.toml   # what data it is for, its parameters and how long it takes
├── modulo.py       # Modulo class that trains and predicts
└── locales/        # texts the user sees, one dictionary per language
    ├── es.json     # required
    └── en.json
```

- **Built-in** modules come with the platform in `entrenamodelosml/modulos/integrados/`. They enable themselves.
- **Installed** modules are uploaded as a .zip in *Administration → Modules* (see [administration.md](administration.md)): they are copied to `<data>/modulos/<id>/`, tested automatically and, if they pass the test, enabled. The folder can also be copied by hand: it appears disabled and untested, and you have to click *Test the module* (or `entrenamodelosml probar-modulo <id>`). The panel doesn't accept the `id` of a built-in module.
- `dependencias` are import names; if the name for pip is different, add `paquetes_pip = ["scikit-learn"]`. The panel can install them.
- A ready-to-install example: `ejemplos/modulos/texto_centroide` (`python ejemplos/modulos/empaquetar.py`).
- The **experimental** modules (2.0) are in `modulos-experimentales/` and don't come installed: "Understands sentences" (`texto_frases`), "Sound detector for boards" (`audio_sonidos`) and the ESP-NN (`espnn`) and ESP-DL (`espdl`) exporters. `python modulos-experimentales/empaquetar.py` creates their .zip files in `modulos-experimentales/dist/`. They have `experimental = true` in the manifest: the website marks them and puts them at the end of the list (see [ADR 0014](../adr/0014-modulos-experimentales.md) and [ADR 0016](../adr/0016-modelos-espressif.md)).
- pip options allowed in the manifest: `pip_indice` (only PyTorch's index without CUDA), `pip_ignorar_version_python = true` and `espacio_dependencias_mb` (a warning is shown before installing).
- When a module's `version` changes, it has to be tested again.
- `entrenamodelosml modulos` lists the modules and the result of their test.

The example module is `demo_lineal`: a logistic regression written with numpy, which can be paused. It serves as a template. The ten built-in algorithms (see [algorithms.md](algorithms.md)) use the pieces in `entrenamodelosml/modulos/comun/`, which installed modules can also use: feature cache, augmentation, base networks and Keras networks with pause.

## manifest.toml

The format is TOML (see [ADR 0006](../adr/0006-manifiesto-toml.md)). The manifest has no texts for the user: they go in `locales/` (see below).

```toml
id = "mi_algoritmo"            # same as the folder name: lowercase letters, digits and _
api = 1                        # version of the module interface (entrenamodelosml.modulos.api)
version = "1.0.0"              # when it changes, the module is tested again
tipos = ["imagen", "audio"]    # texto, imagen, audio
nivel = "principiante"         # principiante | avanzado (order in the students' list)
pausable = true                # true if entrenar() responds to the pause order
destinos = ["turbowarp", "esp32s3"]   # turbowarp, appinventor, esp32s3, esp32p4, unor4, python, html
dependencias = ["numpy"]       # Python packages (import name). If one is missing, the module stays disabled
orden = 1                      # position in the students' list within its level (100 by default)
habilitar_al_instalar = true   # only for built-in ones; false in the test module
autor = "Name"                 # optional
licencia = "MIT"               # optional

# Formula for the estimated duration, in seconds, before calibration:
#   fijo + por_ejemplo·n + (por_ejemplo_epoca·n + por_epoca + Σ factor·parameter)·epochs
# n is the number of examples and "epochs" the value of the parameter given in parametro_epocas.
[coste]
fijo = 2.0
por_ejemplo = 0.01
por_ejemplo_epoca = 0.0005
por_epoca = 0.0
parametro_epocas = "epocas"
por_epoca_segun = { espera_ms = 0.001 }

# Parameters: the website generates the form from this list.
[[parametros]]
nombre = "epocas"              # lowercase letters, digits and _
tipo = "entero"                # entero | real | opcion | booleano (integer | real | option | boolean)
defecto = 20
min = 1
max = 500
avanzado = false               # true: only shown with "Show advanced options"

[[parametros]]
nombre = "tamano"
tipo = "opcion"
defecto = "pequeno"
opciones = [
  { valor = "pequeno" },
  { valor = "grande" },
]
```

## locales/

One JSON file per language (`es.json`, `en.json`…), with keys and texts like the dictionaries in `/locales`. `es.json` is required; if a text is missing in another language, Spanish is used.

```json
{
  "nombre": "Short name",
  "descripcion": "What it is for, in one or two sentences.",
  "como_aprende": "Short explanation for students (\"How does it learn?\" drop-down).",
  "saber_mas": "Long explanation in Markdown (\"Learn more...\" window).\n\n## How it learns\n...",
  "parametro.epocas.etiqueta": "Epochs",
  "parametro.epocas.ayuda": "How many times it goes over all the examples.",
  "parametro.tamano.etiqueta": "Model size",
  "parametro.tamano.opcion.pequeno": "Small",
  "parametro.tamano.opcion.grande": "Large"
}
```

- Required in `es.json`: `nombre`, `descripcion` and the `etiqueta` of each parameter. If an option's label is missing, its value is shown.
- `saber_mas` is the extended help (without a title: the window already shows the name; sections use `##`): what the algorithm does, when it is a good choice and how to use each parameter, especially the advanced ones. It accepts the same Markdown as the project instructions (headings, lists, bold, tables…). The website requests it from `GET /api/modulos/{id}/saber-mas?idioma=es`.
- To add a language, just add its file, without touching the manifest. `herramientas/traducir.py` helps translate only what is new or has changed (see [translating.md](translating.md)).
- Compatibility: old manifests, with the texts in language tables (`nombre = { es = "…" }`), still work; `locales/` takes priority.

If the manifest has errors, the module appears as *Test failed* with the list of problems and can't be enabled.

## modulo.py

```python
from entrenamodelosml.modulos.api import Algoritmo, Datos, Control, leer_imagen, metricas


class Modulo(Algoritmo):
    def entrenar(self, datos: Datos, parametros: dict, control: Control, salida, punto):
        entreno, validacion = datos.dividir(0.2)        # indices stratified by class
        for epoca in range(parametros["epocas"]):
            ...                                         # learn
            orden = control.paso((epoca + 1) / parametros["epocas"], f"Epoch {epoca + 1}")
            if orden == "pausar":
                ...                                     # save the state in the `punto` folder
                return control.pausado()
        ...                                             # save the model in the `salida` folder
        return metricas(reales, predichas, datos.clases) # accuracy, per class and matrix

    def predecir(self, carpeta, entradas):
        return [[0.1, 0.9] for _ in entradas]           # probabilities per class

    def cargar(self, carpeta):                          # optional (Tests section)
        red = leer_red(carpeta)                         # the slow part, only once
        return lambda entradas: red.predict(entradas)

    def portable(self, carpeta):                        # required if the manifest has targets
        return portable.modelo("texto", "mi_algoritmo", clases, rasgos, cabeza, red=...)
```

- `datos.cache` is a project folder for saving features already computed (`comun.cache.rasgos` manages it).
- `datos.ejemplos` is a list of `(path, class index)`. Images are JPEGs of 512 px at most, sounds are 1 s mono 16 kHz WAVs, and texts are UTF-8 files with one sentence. `leer_texto`, `leer_imagen` and `leer_audio` open them.
- `control.paso(progress, message)` saves the progress (from 0 to 1) and the message students see. It returns `"seguir"` (continue) or `"pausar"` (pause) and raises `Cancelado` if a cancellation was requested, so the module doesn't have to deal with cancelling. It should be called at least once per second: if a module doesn't respond to the cancellation within `espera_cancelacion` seconds (5 by default), the process is killed.
- **Pause**: on resuming, `entrenar()` is called again with the same `punto` folder. If there is a checkpoint, the module continues from it. The list of examples is the same as at the first start, even if students added or deleted examples in the meantime.
- Whatever is in `salida` at the end is saved as the model in `proyectos/<id>/modelos/<model id>/` and counts towards the project's quota. The returned metrics are saved in the model sheet. If `"sin_validacion": True` is returned, the sheet warns that the accuracy was measured with the same examples as training.
- `ErrorModulo("message")` shows the message to the user as it is. Any other exception marks the job as failed with the exception's name.
- **Tests**: the Tests section uses the models in a separate process (`entrenamodelosml/prediccion.py`) that keeps them in memory (the last 6). For that it calls `cargar(carpeta)`, which returns a function `inputs -> probabilities`. By default `cargar` calls `predecir()` on each test; modules that read a network that is slow to open (Keras) replace it to read it only once. The inputs arrive normalised just like the examples (paths of temporary files or, for text, the sentences as `str`). If a module is updated, the process imports it again.
- **Downloads**: `portable(carpeta)` describes the model in the common format used by the exporters (`docs/exportadores.md`). `entrenamodelosml/modulos/comun/portable.py` helps: `rasgos_imagen`, `rasgos_log_mel`, `cabeza_lineal`, `cabeza_bosque`, `cabeza_svm`, `red_keras(modelo)` (translates a Keras network) and `tflite_info`. It runs in the predictor process and the result is saved in the model's folder.
- **Test on installation**: it trains with a small synthetic dataset of each type in `tipos` (`datos_de_prueba`) and checks that `entrenar()` returns metrics and that `predecir()` returns one probability per class.
