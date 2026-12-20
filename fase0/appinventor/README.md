# Extensión de App Inventor (prueba de concepto)

- `src/es/entrenamodelosml/ClasificadorLineal.java`: clasificador de texto en Java puro, misma especificación que las versiones C++ y JavaScript. `comparar.py` comprueba que coincide con sklearn (ver `RESULTADOS.txt`).
- `src/es/entrenamodelosml/EntrenaModelosML.java`: componente no visible con la propiedad `ArchivoModelo` (un .json subido a Medios), el método `ReconocerTexto` y los eventos `TextoReconocido` y `Error`.

## Compilar la .aix

Compilada el 2026-12-20 con appinventor-sources (commit 7109052), JDK 11 y ant 1.10: `es.entrenamodelosml.aix`, 13,9 KB. Falta probarla en el Companion.

```bash
git clone --depth 1 https://github.com/mit-cml/appinventor-sources
cp -r src/es appinventor-sources/appinventor/components/src/
cd appinventor-sources/appinventor/components
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 ant extensions
# resultado: appinventor-sources/appinventor/components/build/extensions/es.entrenamodelosml.aix
```

- Usar JDK 11 (o 17). Con JDK 21 también compila, pero las clases salen en formato Java 21 y el servidor de compilación de App Inventor podría rechazarlas. Si se cambia de JDK, borrar antes las carpetas `build` (`git clean -xfd`), porque ant reutiliza clases ya compiladas.
- Toda propiedad `@SimpleProperty` necesita `category = PropertyCategory...` (paquete `annotations`); sin ella el procesador de anotaciones da el error "Property ... has no category".

Para imágenes y sonidos, la fase 6 añadirá un `WebViewer` oculto que ejecuta TensorFlow.js con el mismo código que la extensión de TurboWarp.
