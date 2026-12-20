# Extensión de App Inventor (prueba de concepto)

- `src/es/entrenamodelosml/ClasificadorLineal.java`: clasificador de texto en Java puro, misma especificación que las versiones C++ y JavaScript. `comparar.py` comprueba que coincide con sklearn (ver `RESULTADOS.txt`).
- `src/es/entrenamodelosml/EntrenaModelosML.java`: componente no visible con la propiedad `ArchivoModelo` (un .json subido a Medios), el método `ReconocerTexto` y los eventos `TextoReconocido` y `Error`.

## Compilar la .aix (pendiente)

La compilación no se ha ejecutado todavía en la fase 0. Pasos previstos, con JDK 11 y ant:

```bash
git clone --depth 1 https://github.com/mit-cml/appinventor-sources
cp -r src/es appinventor-sources/appinventor/components/src/
cd appinventor-sources/appinventor/components
ant extensions
# resultado: appinventor-sources/appinventor/components/build/extensions/es.entrenamodelosml.aix
```

Para imágenes y sonidos, la fase 6 añadirá un `WebViewer` oculto que ejecuta TensorFlow.js con el mismo código que la extensión de TurboWarp.
