# ADR 0007: Las pruebas de modelos se hacen en el servidor, en un proceso aparte

- Estado: aceptada (fase 5)
- Fecha: 2026-12-21

## Contexto
La sección de Pruebas tiene que funcionar con los diez algoritmos y con los que instale el administrador, para texto, imagen y audio, con cámara y micrófono en vivo. Hasta la fase 6 no hay modelos en formatos que el navegador sepa ejecutar (la extensión de TurboWarp y los exportadores llegan entonces), y no todos los algoritmos tendrán exportación a JavaScript.

## Decisión
- Las pruebas se hacen en el servidor con el mismo código del módulo que entrenó el modelo (`predecir()`), así que lo que se ve en Pruebas es exactamente lo que aprendió el modelo, con el mismo preprocesado que los ejemplos.
- Se ejecutan en un proceso aparte (`entrenamodelosml/prediccion.py`) y no en la web: la web no carga TensorFlow (cientos de MB por proceso), un módulo que falle no la tumba y el código de los módulos instalados no corre dentro de la API.
- Ese proceso guarda en memoria los últimos modelos usados (método opcional `cargar()` de los módulos) para que la prueba en vivo responda en décimas de segundo, y se cierra solo tras unos minutos sin uso para liberar memoria.

## Consecuencias
- Cada prueba en vivo es una petición al servidor (una por cada 0,6 s como mucho por alumno). Con 30 alumnos probando a la vez, las peticiones se atienden de una en una; con los algoritmos actuales cada una tarda de 5 a 60 ms, así que la espera es pequeña.
- En la fase 6, la extensión de TurboWarp y la descarga para placas permiten además probar sin servidor. Las pruebas de paridad comprobarán que dan la misma clase que esta sección.
