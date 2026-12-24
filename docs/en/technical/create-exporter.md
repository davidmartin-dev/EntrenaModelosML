# Guide: creating an exporter

> English version of [crear-exportador.md](../../tecnica/crear-exportador.md). If the two differ, the Spanish version is the reference.

An exporter turns a trained model into a download for a target: TurboWarp, App Inventor, a board, Python or an HTML page. This guide builds the example exporter `ejemplos/exportadores/python_ligero`. Its download is minimal: the model, the numpy engine and a one-line program. The format reference is in [../exporters.md](../exporters.md).

## How it fits

- Each **target** (`turbowarp`, `appinventor`, `esp32s3`, `esp32p4`, `unor4`, `python`, `html`) is served by a single exporter: the one with the lowest `orden` among the enabled ones.
- An installed exporter with a lower `orden` than the built-in one **replaces** that target's download while it is enabled. If the administrator disables it in the panel, the built-in one comes back.
- A new target (for example, MicroPython) requires changing the platform: it has to be added to `DESTINOS` in `entrenamodelosml/modulos/__init__.py` and to its texts in `locales/`.
- The exporter knows nothing about the algorithm. It receives the model in the **portable format** (features, network and head) and uses the engines in `entrenamodelosml/exportadores/motor/` (Python, JavaScript, Java and C++), which already know how to run it.

## 1. The folder

```
python_ligero/
├── manifest.toml
├── exportador.py
└── locales/
    ├── es.json
    └── en.json
```

## 2. The manifest

```toml
id = "python_ligero"
api = 1
version = "1.0.0"
destinos = ["python"]
tipos = ["texto", "imagen", "audio"]
extension = "zip"
orden = 5                  # the built-in "python" has 60: this one wins while it is enabled
licencia = "MIT"

[[opciones]]               # checkboxes and lists students see before downloading
nombre = "ejemplo"
tipo = "booleano"          # opcion, booleano or texto (option, boolean or text)
defecto = true
```

`formatos` (optional) limits the models it accepts, for example `["cabeza:lineal", "red"]`. If it is not given, it accepts any.

## 3. The texts

`locales/es.json` has the name and description shown in *Downloads*, the instructions (`saber_mas`, in Markdown), the option labels and the texts that go **inside** the download. The download comes out in the language of whoever downloads it. To translate them, see [../translating.md](../translating.md).

```json
{
  "nombre": "Python mínimo (ejemplo instalable)",
  "descripcion": "Solo el modelo y el motor de numpy...",
  "saber_mas": "## Cómo probarlo\n...",
  "opcion.ejemplo.etiqueta": "Incluir el programa de ejemplo",
  "usar.resultado": "Clase",
  "leeme": "# {proyecto}\n\nModelo exportado con..."
}
```

## 4. The code

```python
import json
import zipfile

from entrenamodelosml.exportadores.api import Base, ErrorExportacion, motor


class Exportador(Base):
    def exportar(self, e):
        archivos = {
            "modelo.json": json.dumps({k: v for k, v in e.modelo.items() if k != "tflite"}),
            "motor.py": motor("motor.py"),                     # the platform's Python engine
            "LEEME.md": e.t("leeme", proyecto=e.nombre) + "\n\n" + e.resumen(),
        }
        if e.opciones.get("ejemplo", True):
            archivos["usar.py"] = ...                          # example program
        ruta = e.salida / f"{e.nombre_archivo}_python.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for i, (nombre, contenido) in enumerate(archivos.items(), 1):
                z.writestr(f"{e.nombre_archivo}/{nombre}", contenido)
                e.avance(i, len(archivos), "empaquetando")    # download progress bar
        return ruta
```

What `e` (`Exportacion`) brings:

| Field | What it is |
| --- | --- |
| `e.modelo` | The model in the portable format, without the .tflite |
| `e.carpeta_modelo` | The model's folder, for example to read `modelo_int8.tflite` |
| `e.destino`, `e.opciones`, `e.idioma` | What was requested (target, options, language) |
| `e.nombre`, `e.nombre_archivo` | The project name, as it is and safe for files ("Mis Frutas" → `mis_frutas`) |
| `e.t("key", var=value)` | The texts from `locales/` in the download's language |
| `e.resumen()`, `e.resumen_html()` | The model's technical summary (algorithm, classes and examples) for the LEEME |
| `e.avance(done, total, phase)` | Moves the progress bar |
| `e.salida` | Empty folder in which to leave the file |

`ErrorExportacion("message")` is shown as it is, for example "the model doesn't fit on the board". `self.recurso("file")` gives the path of a file in the exporter's `recursos/` folder, for using templates.

## 5. Testing, packaging and installing it

```bash
python ejemplos/exportadores/empaquetar.py python_ligero    # creates ejemplos/exportadores/python_ligero.zip
```

1. In *Administration → Modules → Install*, upload the .zip. The panel sees `exportador.py` and installs it as an exporter.
2. From then on, *Downloads → Python 3 library* for any model uses this exporter.
3. Download, unzip and test: `python3 usar.py "hasta luego"` must give the same class as *Tests*.
4. To go back to the built-in exporter, disable `python_ligero` in the panel's list of exporters.

The test `tests/test_administracion.py::test_ejemplos_instalables_de_la_guia` does this walkthrough and compares the result of the downloaded program with the server's.

**Parity:** if you write a new engine, in another language or for another board, add its case to `tests/test_exportadores.py`. Those tests check that each engine gives the same probabilities as the server with the same examples.
