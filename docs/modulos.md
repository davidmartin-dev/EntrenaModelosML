# Módulos de algoritmos

Un módulo es una carpeta con dos archivos y sus textos:

```
mi_algoritmo/
├── manifest.toml   # para qué datos sirve, sus parámetros y cuánto tarda
├── modulo.py       # clase Modulo que entrena y predice
└── locales/        # textos que ve el usuario, un diccionario por idioma
    ├── es.json     # obligatorio
    └── en.json
```

- Los módulos **integrados** vienen con la plataforma en `entrenamodelosml/modulos/integrados/`. Se habilitan solos.
- Los módulos **instalados** se suben como .zip en *Administración → Módulos* (ver [administracion.md](administracion.md)): se copian en `<datos>/modulos/<id>/`, se prueban solos y, si pasan la prueba, se habilitan. También se puede copiar la carpeta a mano: aparece deshabilitada y sin probar, y hay que pulsar *Probar el módulo* (o `entrenamodelosml probar-modulo <id>`). El panel no admite un `id` de un módulo integrado.
- `dependencias` son nombres de importación; si el nombre para pip es otro, añade `paquetes_pip = ["scikit-learn"]`. El panel puede instalarlos.
- Un ejemplo listo para instalar: `ejemplos/modulos/texto_centroide` (`python ejemplos/modulos/empaquetar.py`).
- Los módulos **experimentales** (2.0) están en `modulos-experimentales/` y no vienen instalados: «Entiende frases» (`texto_frases`), «Detector de sonidos para placas» (`audio_sonidos`) y los exportadores ESP-NN (`espnn`), ESP-DL (`espdl`) y, desde la 2.1, micro:bit V2 (`microbit_makecode`), CyberPi (`cyberpi_mblock`) y los kits de Arduino (`kit_arduino`) y de micro:bit (`kit_microbit`). `python modulos-experimentales/empaquetar.py` crea sus .zip en `modulos-experimentales/dist/`. Llevan `experimental = true` en el manifiesto: la web los marca y los pone al final de la lista (ver [ADR 0014](adr/0014-modulos-experimentales.md) y [ADR 0016](adr/0016-modelos-espressif.md)).
- Opciones de pip permitidas en el manifiesto: `pip_indice` (solo el índice de PyTorch sin CUDA), `pip_ignorar_version_python = true` y `espacio_dependencias_mb` (se avisa antes de instalar).
- Al cambiar la `version` de un módulo hay que volver a probarlo.
- `entrenamodelosml modulos` lista los módulos y el resultado de su prueba.

El módulo de ejemplo es `demo_lineal`: una regresión logística escrita con numpy, que se puede pausar. Sirve de plantilla. Los diez algoritmos integrados (ver [algoritmos.md](algoritmos.md)) usan las piezas de `entrenamodelosml/modulos/comun/`, que también pueden usar los módulos instalados: caché de rasgos, aumentación, redes base y redes Keras con pausa.

## manifest.toml

El formato es TOML (ver [ADR 0006](adr/0006-manifiesto-toml.md)). El manifiesto no lleva textos para el usuario: van en `locales/` (ver más abajo).

```toml
id = "mi_algoritmo"            # igual que el nombre de la carpeta: minúsculas, cifras y _
api = 1                        # versión de la interfaz de módulos (entrenamodelosml.modulos.api)
version = "1.0.0"              # al cambiarla, el módulo se vuelve a probar
tipos = ["imagen", "audio"]    # texto, imagen, audio
nivel = "principiante"         # principiante | avanzado (orden en la lista del alumnado)
pausable = true                # true si entrenar() atiende la orden de pausa
destinos = ["turbowarp", "esp32s3"]   # turbowarp, appinventor, esp32s3, esp32p4, unor4, python, html
dependencias = ["numpy"]       # paquetes de Python (nombre de importación). Si falta alguno, el módulo queda deshabilitado
orden = 1                      # posición en la lista del alumnado dentro de su nivel (por defecto 100)
habilitar_al_instalar = true   # solo para integrados; false en el módulo de prueba
autor = "Nombre"               # opcional
licencia = "MIT"               # opcional

# Fórmula de la duración estimada, en segundos, antes de calibrar:
#   fijo + por_ejemplo·n + (por_ejemplo_epoca·n + por_epoca + Σ factor·parámetro)·épocas
# n es el número de ejemplos y «épocas» el valor del parámetro indicado en parametro_epocas.
[coste]
fijo = 2.0
por_ejemplo = 0.01
por_ejemplo_epoca = 0.0005
por_epoca = 0.0
parametro_epocas = "epocas"
por_epoca_segun = { espera_ms = 0.001 }

# Parámetros: la web genera el formulario a partir de esta lista.
[[parametros]]
nombre = "epocas"              # minúsculas, cifras y _
tipo = "entero"                # entero | real | opcion | booleano
defecto = 20
min = 1
max = 500
avanzado = false               # true: solo se ve con «Mostrar opciones avanzadas»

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

Un archivo JSON por idioma (`es.json`, `en.json`…), con claves y textos como los diccionarios de `/locales`. `es.json` es obligatorio; si falta un texto en otro idioma se usa el castellano.

```json
{
  "nombre": "Nombre corto",
  "descripcion": "Para qué sirve, en una o dos frases.",
  "como_aprende": "Explicación breve para el alumnado (desplegable «¿Cómo aprende?»).",
  "saber_mas": "Explicación larga en Markdown (ventana «Saber más...»).\n\n## Cómo aprende\n...",
  "parametro.epocas.etiqueta": "Épocas",
  "parametro.epocas.ayuda": "Cuántas veces repasa todos los ejemplos.",
  "parametro.tamano.etiqueta": "Tamaño del modelo",
  "parametro.tamano.opcion.pequeno": "Pequeño",
  "parametro.tamano.opcion.grande": "Grande"
}
```

- Obligatorios en `es.json`: `nombre`, `descripcion` y la `etiqueta` de cada parámetro. Si falta la etiqueta de una opción se muestra su valor.
- `saber_mas` es la ayuda ampliada (sin título: la ventana ya muestra el nombre; las secciones van con `##`): qué hace el algoritmo, cuándo conviene y cómo usar cada parámetro, sobre todo los avanzados. Admite el mismo Markdown que las instrucciones de los proyectos (títulos, listas, negrita, tablas…). La web la pide a `GET /api/modulos/{id}/saber-mas?idioma=es`.
- Para añadir un idioma basta con añadir su archivo, sin tocar el manifiesto.
- Compatibilidad: los manifiestos antiguos, con los textos en tablas de idiomas (`nombre = { es = "…" }`), siguen funcionando; `locales/` tiene prioridad.

Si el manifiesto tiene errores, el módulo aparece como *Prueba fallida* con la lista de problemas y no se puede habilitar.

## modulo.py

```python
from entrenamodelosml.modulos.api import Algoritmo, Datos, Control, leer_imagen, metricas


class Modulo(Algoritmo):
    def entrenar(self, datos: Datos, parametros: dict, control: Control, salida, punto):
        entreno, validacion = datos.dividir(0.2)        # índices estratificados por clase
        for epoca in range(parametros["epocas"]):
            ...                                         # aprender
            orden = control.paso((epoca + 1) / parametros["epocas"], f"Época {epoca + 1}")
            if orden == "pausar":
                ...                                     # guardar el estado en la carpeta `punto`
                return control.pausado()
        ...                                             # guardar el modelo en la carpeta `salida`
        return metricas(reales, predichas, datos.clases) # exactitud, por_clase y matriz

    def predecir(self, carpeta, entradas):
        return [[0.1, 0.9] for _ in entradas]           # probabilidades por clase

    def cargar(self, carpeta):                          # opcional (sección de Pruebas)
        red = leer_red(carpeta)                         # lo lento, una sola vez
        return lambda entradas: red.predict(entradas)

    def portable(self, carpeta):                        # obligatorio si el manifiesto tiene destinos
        return portable.modelo("texto", "mi_algoritmo", clases, rasgos, cabeza, red=...)
```

- `datos.cache` es una carpeta del proyecto para guardar rasgos ya calculados (`comun.cache.rasgos` la gestiona).
- `datos.ejemplos` es una lista de `(ruta, índice de clase)`. Las imágenes son JPEG de 512 px como máximo, los sonidos WAV mono de 16 kHz y 1 s, y los textos archivos UTF-8 con una frase. `leer_texto`, `leer_imagen` y `leer_audio` los abren.
- `control.paso(progreso, mensaje)` guarda el progreso (de 0 a 1) y el mensaje que ve el alumnado. Devuelve `"seguir"` o `"pausar"` y lanza `Cancelado` si se ha pedido cancelar, así que el módulo no tiene que ocuparse de la cancelación. Conviene llamarlo al menos una vez por segundo: si un módulo no atiende la cancelación en `espera_cancelacion` segundos (5 por defecto), el proceso se mata.
- **Pausa**: al reanudar se llama otra vez a `entrenar()` con la misma carpeta `punto`. Si hay un punto de control, el módulo sigue desde él. La lista de ejemplos es la misma que en el primer arranque, aunque el alumnado haya añadido o borrado ejemplos mientras tanto.
- Lo que haya en `salida` al terminar se guarda como modelo en `proyectos/<id>/modelos/<id modelo>/` y cuenta en la cuota del proyecto. Las métricas devueltas se guardan en la ficha del modelo. Si se devuelve `"sin_validacion": True`, la ficha avisa de que la exactitud se midió con los mismos ejemplos del entrenamiento.
- `ErrorModulo("mensaje")` muestra el mensaje al usuario tal cual. Cualquier otra excepción marca el trabajo como fallido con el nombre de la excepción.
- **Pruebas**: la sección de Pruebas usa los modelos en un proceso aparte (`entrenamodelosml/prediccion.py`) que los guarda en memoria (los 6 últimos). Para eso llama a `cargar(carpeta)`, que devuelve una función `entradas -> probabilidades`. Por defecto `cargar` llama a `predecir()` en cada prueba; los módulos que leen una red lenta de abrir (Keras) la sustituyen para leerla una sola vez. Las entradas llegan normalizadas igual que los ejemplos (rutas de archivos temporales o, en texto, las frases como `str`). Si un módulo se actualiza, el proceso lo vuelve a importar.
- **Descargas**: `portable(carpeta)` describe el modelo en el formato común que usan los exportadores (`docs/exportadores.md`). `entrenamodelosml/modulos/comun/portable.py` ayuda: `rasgos_imagen`, `rasgos_log_mel`, `cabeza_lineal`, `cabeza_bosque`, `cabeza_svm`, `red_keras(modelo)` (traduce una red de Keras) y `tflite_info`. Se ejecuta en el proceso predictor y el resultado se guarda en la carpeta del modelo.
- **Avisos en la ficha** (2.1): las métricas pueden llevar `avisos_modulo`, una lista de `{"clave", "tipo", "datos"}` con `tipo` `info` o `aviso`. El texto es `aviso.<clave>` de los `locales/` del módulo, en el idioma de quien mira, con los `{datos}` sustituidos.
- **Prueba al instalar**: entrena con un conjunto sintético pequeño de cada tipo de `tipos` (`datos_de_prueba`, que el módulo puede sustituir desde la 2.1 con un método del mismo nombre) y comprueba que `entrenar()` devuelve métricas y que `predecir()` devuelve una probabilidad por clase.
