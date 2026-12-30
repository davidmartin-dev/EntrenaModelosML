# Iconos de la aplicación

Los iconos de los pasos, los tipos de datos, los exportadores y los algoritmos están en `web/img/iconos/`, un SVG por icono. Los pequeños de los botones de acción son otros y van en `web/js/iconos.js`.

## Usarlos

Con `<use>`, el icono toma el color del texto que lo rodea, así que vale para los estilos claro, oscuro, monocromo y color:

```html
<svg viewBox="0 0 24 24" width="32" height="32" aria-hidden="true"><use href="img/iconos/pasos/datos.svg#icono"></use></svg>
```

Con `<img src="img/iconos/pasos/datos.svg" alt="">` también se ve, pero siempre en negro. Se leen bien desde 18 píxeles.

En el JavaScript, `dibujo()`, `dibujoAlgoritmo()` y `dibujoExportador()` de `web/js/iconos.js` escriben ese SVG. Las tablas de abajo están también en `ICONO_ALGORITMO` e `ICONO_EXPORTADOR`: al añadir un módulo, apúntalo en los dos sitios.

## Qué icono lleva cada cosa

| Carpeta | Iconos |
|---|---|
| `pasos/` | `datos`, `generar-modelo`, `pruebas`, `descargas` |
| `tipos/` | `textos`, `imagenes`, `sonidos`, `numeros` |

| Exportador (`exportadores/`) | Icono |
|---|---|
| `microbit_makecode`, `microbit_palabras`, `kit_microbit` | `microbit` |
| `cyberpi_mblock` | `cyberpi` |
| `arduino` con destino UNO R4, `kit_arduino` | `arduino` |
| `arduino` con destino ESP32, `espdl`, `espnn` | `esp32` |
| `html`, `appinventor`, `micropython`, `python`, `turbowarp` | el del mismo nombre |
| Cualquier otro | `generico` |

| Algoritmo (`algoritmos/`) | Icono |
|---|---|
| `audio_cnn` | `espectrograma` |
| `audio_mfcc` | `arboles-sonido` |
| `audio_yamnet` | `yamnet` |
| `audio_palabras` | `palabras-habladas` |
| `audio_sonidos` | `detector-sonidos` |
| `imagen_cnn` | `red-convolucional` |
| `imagen_knn` | `k-vecinos` |
| `imagen_mobilenet`, `imagen_mobilenet96` | `mobilenet` |
| `numeros_arbol`, `numeros_microbit`, `numeros_kit_arduino`, `numeros_kit_microbit` | `arbol-decision` |
| `numeros_bosque` | `bosque-aleatorio` |
| `numeros_red` | `red-neuronal` |
| `numeros_vecinos` | `vecinos-cercanos` |
| `texto_naive_bayes` | `naive-bayes` |
| `texto_red` | `red-palabras` |
| `texto_regresion` | `regresion-logistica` |
| `texto_frases` | `multilingue` |
| `demo_lineal` | `clasificador-lineal` |
| Cualquier otro | `generico` |

## Añadir uno

Al crear un algoritmo o un exportador, mira si alguno de estos lo describe. Si no, dibuja uno con el mismo estilo:

- `viewBox="0 0 24 24"`, solo trazo, sin rellenos, de 1,5 de grosor y con los extremos redondos.
- `stroke="currentColor"` e `id="icono"` en la etiqueta `<svg>`, y un `<title>` con el nombre.
- Dibujo propio: los logotipos oficiales de placas y programas son marcas registradas.
- Compruébalo a 18 píxeles, en claro y en oscuro, y añádelo a la tabla de esta página.
