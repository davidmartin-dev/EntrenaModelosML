# Guía: crear un algoritmo

En esta guía se construye paso a paso el módulo de ejemplo `ejemplos/modulos/texto_centroide`, un clasificador de textos sencillo, y se instala desde el panel. La referencia completa del formato está en [../modulos.md](../modulos.md).

**Qué hace el algoritmo:** cada clase se resume en su «frase media», que es cuántas veces sale de media cada palabra en sus frases. Una frase nueva va a la clase cuya frase media se le parece más (similitud del coseno).

## 1. La carpeta

```
texto_centroide/
├── manifest.toml
├── modulo.py
└── locales/
    ├── es.json
    └── en.json
```

El nombre de la carpeta es el `id` del módulo: minúsculas, cifras y `_`. Ese `id` no puede coincidir con el de un módulo integrado.

## 2. El manifiesto

```toml
id = "texto_centroide"
api = 1                     # versión de la interfaz de módulos
version = "1.1.0"           # al cambiarla, la plataforma vuelve a probar el módulo
tipos = ["texto"]           # texto, imagen, audio
nivel = "principiante"      # en qué grupo de la lista lo ve el alumnado
orden = 50
pausable = false            # entrenar es instantáneo: no hace falta pausa
destinos = ["turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4", "python", "html"]
dependencias = ["numpy"]
licencia = "MIT"

[coste]                     # estimación de la duración, en segundos: 0,3 + 0,0003 por ejemplo
fijo = 0.3
por_ejemplo = 0.0003

[[parametros]]              # la web genera el formulario con esta lista
nombre = "validacion"
tipo = "opcion"
defecto = "20"
avanzado = true
opciones = [{ valor = "0" }, { valor = "20" }, { valor = "30" }]
```

- La fórmula de `[coste]` solo hace falta aproximarla: la plataforma la corrige sola con la duración real de cada entrenamiento ([cola.md](cola.md#estimación-y-calibración)).
- `destinos` dice a qué se puede descargar el modelo. Para eso hay que escribir `portable()` (paso 4). Si se deja vacío, el modelo solo se puede usar en *Pruebas*.

## 3. Los textos

`locales/es.json` (obligatorio) y uno por cada idioma más. Llevan el nombre y la descripción que ve el alumnado, la explicación de cómo aprende y las etiquetas de los parámetros:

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

`saber_mas` es Markdown y sale en la ventana «Saber más...». Escríbelo para el alumnado: qué hace el algoritmo, cuándo conviene y qué cambia cada parámetro.

## 4. El código

`modulo.py` define una clase `Modulo` que hereda de `Algoritmo`:

```python
import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto

TEMPERATURA = 10.0


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        control.paso(0.1, "Leyendo frases")                       # progreso de 0 a 1 y mensaje
        frases = [leer_texto(r) for r, _ in datos.ejemplos]       # datos.ejemplos: (ruta, clase)
        y = np.asarray(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)   # usa el parámetro «validacion»
        ...                                                       # calcular las frases medias
        entreno.guardar_json(salida, {"clases": datos.clases, "vocabulario": vocabulario,
                                      "centroides": centroides.round(5).tolist()})
        return entreno.resultado(reales, predichas, datos.clases, not len(valid_idx))

    def predecir(self, carpeta, entradas):
        m = entreno.leer_json(carpeta)
        return [probabilidades(m, texto.texto_de(e)) for e in entradas]   # una lista por entrada

    def portable(self, carpeta):
        m = entreno.leer_json(carpeta)
        rasgos = {"tipo": "bolsa", "vocabulario": [...], "norma_l2": True, "idf": None}
        cabeza = portable.cabeza_lineal(centroides.T * TEMPERATURA, np.zeros(len(m["clases"])))
        return portable.modelo("texto", "centroide", m["clases"], rasgos, cabeza)
```

El archivo completo, comentado, está en `ejemplos/modulos/texto_centroide/modulo.py`. Lo importante:

- **`entrenar()`** recibe los ejemplos ya normalizados: textos UTF-8, JPEG de 512 px como máximo o WAV de 1 s a 16 kHz. Guarda el modelo en la carpeta `salida` y devuelve las métricas. `entreno.resultado()` calcula la exactitud, los aciertos por clase y la matriz de confusión.
- **`control.paso()`** conviene llamarlo al menos una vez por segundo. Si el alumnado cancela, lanza una excepción por su cuenta; los módulos pausables, además, guardan su estado en `punto` cuando devuelve `"pausar"`.
- **`predecir()`** devuelve, por cada entrada, una probabilidad por clase.
- **`portable()`** traduce el modelo al formato común que usan los exportadores ([../exportadores.md](../exportadores.md)). La frase media es justo una «bolsa de palabras» normalizada seguida de una capa lineal, así que se describe con las piezas que ya existen y vale para todos los destinos. Para redes de Keras está `portable.red_keras(red)`.
- `ErrorModulo("mensaje")` muestra el mensaje al alumnado tal cual.

Las piezas de `entrenamodelosml/modulos/comun/` ahorran trabajo: tokenizar texto, caché de rasgos de imagen y audio, redes base (MobileNet, YAMNet), entrenamiento de Keras con pausa...

## 5. Probarlo sin instalarlo

Copia la carpeta en la carpeta de datos de una instalación de desarrollo y ejecuta la misma prueba que hace el panel:

```bash
cp -r ejemplos/modulos/texto_centroide datos/modulos/
venv/bin/entrenamodelosml probar-modulo texto_centroide
# texto_centroide: prueba correcto. texto: exactitud 100%
```

La prueba hace esto:

1. Entrena con un conjunto sintético de cada tipo de `tipos`.
2. Comprueba que `predecir()` da una probabilidad por clase.
3. Si hay `destinos`, comprueba que el modelo portable reconoce igual que el servidor.

Para depurar, lo más rápido es arrancar `entrenamodelosml servir` y entrenar desde la web: los errores salen en el registro (`datos/registros/entrenamodelosml.log`).

## 6. Empaquetarlo e instalarlo

```bash
python ejemplos/modulos/empaquetar.py texto_centroide     # crea ejemplos/modulos/texto_centroide.zip
```

En *Administración → Módulos → Instalar*, sube el .zip:

1. El módulo queda deshabilitado y se encola su prueba.
2. Si la pasa, se habilita solo y aparece en «2. Generar modelo» de los proyectos de texto.
3. Si le faltan paquetes de Python (`dependencias`), el panel ofrece instalarlos con pip.

Para publicar una versión nueva, sube el .zip con una `version` mayor y marca *Sustituir si ya está instalado*.

La prueba automática `tests/test_administracion.py::test_ejemplos_instalables_de_la_guia` hace este recorrido completo: instala, entrena y descarga.

**Icono:** mira en [iconos.md](iconos.md) si alguno describe tu algoritmo o hay que dibujar uno nuevo.
