# Guía: crear un exportador

Un exportador convierte un modelo entrenado en una descarga para un destino: TurboWarp, App Inventor, una placa, Python o una página HTML. Esta guía construye el exportador de ejemplo `ejemplos/exportadores/python_ligero`. Su descarga es mínima: el modelo, el motor de numpy y un programa de una línea. La referencia del formato está en [../exportadores.md](../exportadores.md).

## Cómo encaja

- Cada **destino** (`turbowarp`, `appinventor`, `esp32s3`, `esp32p4`, `unor4`, `python`, `html`) lo atiende un solo exportador: el de menor `orden` entre los habilitados.
- Un exportador instalado con un `orden` menor que el integrado **sustituye** la descarga de ese destino mientras esté habilitado. Si el administrador lo deshabilita en el panel, vuelve el integrado.
- Un destino nuevo (por ejemplo, MicroPython) exige cambiar la plataforma: hay que añadirlo a `DESTINOS` en `entrenamodelosml/modulos/__init__.py` y a sus textos en `locales/`.
- El exportador no sabe nada del algoritmo. Recibe el modelo en el **formato portable** (rasgos, red y cabeza) y usa los motores de `entrenamodelosml/exportadores/motor/` (Python, JavaScript, Java y C++), que ya saben ejecutarlo.

## 1. La carpeta

```
python_ligero/
├── manifest.toml
├── exportador.py
└── locales/
    ├── es.json
    └── en.json
```

## 2. El manifiesto

```toml
id = "python_ligero"
api = 1
version = "1.0.0"
destinos = ["python"]
tipos = ["texto", "imagen", "audio"]
extension = "zip"
orden = 5                  # el integrado «python» tiene 60: este manda mientras esté habilitado
licencia = "MIT"

[[opciones]]               # casillas y listas que el alumnado ve antes de descargar
nombre = "ejemplo"
tipo = "booleano"          # opcion, booleano o texto
defecto = true
```

`formatos` (opcional) limita los modelos que admite, por ejemplo `["cabeza:lineal", "red"]`. Si no se pone, admite cualquiera.

## 3. Los textos

`locales/es.json` lleva el nombre y la descripción que ven en *Descargas*, las instrucciones (`saber_mas`, en Markdown), las etiquetas de las opciones y los textos que van **dentro** de la descarga. La descarga sale en el idioma de quien descarga.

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

## 4. El código

```python
import json
import zipfile

from entrenamodelosml.exportadores.api import Base, ErrorExportacion, motor


class Exportador(Base):
    def exportar(self, e):
        archivos = {
            "modelo.json": json.dumps({k: v for k, v in e.modelo.items() if k != "tflite"}),
            "motor.py": motor("motor.py"),                     # el motor de Python de la plataforma
            "LEEME.md": e.t("leeme", proyecto=e.nombre) + "\n\n" + e.resumen(),
        }
        if e.opciones.get("ejemplo", True):
            archivos["usar.py"] = ...                          # programa de ejemplo
        ruta = e.salida / f"{e.nombre_archivo}_python.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for i, (nombre, contenido) in enumerate(archivos.items(), 1):
                z.writestr(f"{e.nombre_archivo}/{nombre}", contenido)
                e.avance(i, len(archivos), "empaquetando")    # barra de progreso de la descarga
        return ruta
```

Lo que trae `e` (`Exportacion`):

| Campo | Qué es |
| --- | --- |
| `e.modelo` | El modelo en el formato portable, sin el .tflite |
| `e.carpeta_modelo` | La carpeta del modelo, por ejemplo para leer `modelo_int8.tflite` |
| `e.destino`, `e.opciones`, `e.idioma` | Lo que se ha pedido |
| `e.nombre`, `e.nombre_archivo` | El nombre del proyecto, tal cual y apto para archivos («Mis Frutas» → `mis_frutas`) |
| `e.t("clave", var=valor)` | Los textos de `locales/` en el idioma de la descarga |
| `e.resumen()`, `e.resumen_html()` | El resumen técnico del modelo (algoritmo, clases y ejemplos) para el LEEME |
| `e.avance(hechos, total, fase)` | Mueve la barra de progreso |
| `e.salida` | Carpeta vacía donde dejar el archivo |

`ErrorExportacion("mensaje")` se muestra tal cual, por ejemplo «el modelo no cabe en la placa». `self.recurso("archivo")` da la ruta de un archivo de la carpeta `recursos/` del exportador, para usar plantillas.

## 5. Probarlo, empaquetarlo e instalarlo

```bash
python ejemplos/exportadores/empaquetar.py python_ligero    # crea ejemplos/exportadores/python_ligero.zip
```

1. En *Administración → Módulos → Instalar*, sube el .zip. El panel ve `exportador.py` y lo instala como exportador.
2. Desde ese momento, *Descargas → Librería Python 3* de cualquier modelo usa este exportador.
3. Descarga, descomprime y prueba: `python3 usar.py "hasta luego"` debe dar la misma clase que *Pruebas*.
4. Para volver al exportador integrado, deshabilita `python_ligero` en la lista de exportadores del panel.

La prueba `tests/test_administracion.py::test_ejemplos_instalables_de_la_guia` hace este recorrido y compara el resultado del programa descargado con el del servidor.

**Paridad:** si escribes un motor nuevo, en otro lenguaje o para otra placa, añade su caso a `tests/test_exportadores.py`. Esas pruebas comprueban que cada motor da las mismas probabilidades que el servidor con los mismos ejemplos.

**Icono:** mira en [iconos.md](iconos.md) si alguno describe tu exportador o hay que dibujar uno nuevo.
