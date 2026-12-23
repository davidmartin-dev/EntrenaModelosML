# Módulos experimentales

Módulos que **no vienen con la plataforma** porque necesitan mucho espacio o programas aparte. Se
instalan desde *Administración > Módulos* con su .zip y la web los marca como «Experimental»
(ver [ADR 0014](../docs/adr/0014-modulos-experimentales.md)).

| Carpeta | Qué es | Necesita |
|---|---|---|
| `texto_frases` | Algoritmo «Entiende frases» (texto): vectores de frases multilingües + regresión logística. Se descarga para TurboWarp, App Inventor, Python y HTML. | numpy y scikit-learn (ya instalados). Descarga 433 MB de Hugging Face la primera vez (`sentence-transformers/static-similarity-mrl-multilingual-v1`, Apache 2.0). |
| `espdl` | Exportador «ESP32-S3 / ESP32-P4 con ESP-DL» para la CNN de imagen y MobileNet 96: proyecto de ESP-IDF con la red cuantizada. | PyTorch (sin CUDA), esp-ppq, onnx y onnxruntime: ~1,2 GB. El panel los instala con el botón «Instalar dependencias». Para compilar el proyecto, ESP-IDF 5.4 o posterior en el ordenador del alumnado. |

## Crear los .zip

    python modulos-experimentales/empaquetar.py            # todos
    python modulos-experimentales/empaquetar.py espdl      # uno

Quedan en `modulos-experimentales/dist/<id>-<versión>.zip`, listos para adjuntarlos a una release.

## Estado

- «Entiende frases»: probado en el servidor y con los motores de Python, JavaScript y Java
  (mismos porcentajes). Con frases muy cortas en castellano separa peor que en inglés.
- ESP-DL: la cuantización coincide con la plataforma en las imágenes de prueba y el proyecto compila
  con ESP-IDF 5.5.2 para ESP32-S3 y ESP32-P4. **Sin probar en una placa real.**
