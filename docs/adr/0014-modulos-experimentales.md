# ADR 0014: módulos experimentales que se instalan aparte («Entiende frases» y ESP-DL)

- Estado: aceptada (2.0 fase 5, 2026-12-23). Que sean módulos opcionales marcados como
  «experimental» y descargables del repositorio lo decidió David; el resto son decisiones propias.

## Contexto

Dos mejoras pedían dependencias o tamaños que no deben cargar todas las instalaciones:

- Entender frases (no solo palabras sueltas) necesita un modelo de frases de cientos de MB.
- ESP-DL (Espressif) aprovecha las instrucciones de IA del ESP32-S3 y el ESP32-P4, pero su
  cuantizador, esp-ppq, necesita PyTorch (1-4 GB) y ESP-DL 3 solo funciona con ESP-IDF 5.4 o
  posterior, no con Arduino.

## Decisión

### Módulos experimentales

- Viven en `modulos-experimentales/` con el mismo formato que cualquier módulo o exportador, pero no
  vienen con la plataforma: `python modulos-experimentales/empaquetar.py` crea los `.zip` (en `dist/`)
  que se adjuntan a las releases, y el administrador los sube en *Administración > Módulos*.
- Clave `experimental = true` en el manifiesto. La web los marca con la etiqueta «Experimental» en el
  panel de administración, al elegir algoritmo (y van al final de la lista) y en la tarjeta de
  descarga, con un aviso.
- Los exportadores también pueden declarar `dependencias` (módulos de Python). Si falta alguna, el
  exportador no atiende sus destinos y el panel ofrece «Instalar dependencias» como en los algoritmos.
  Los destinos de un algoritmo solo se muestran si algún exportador instalado los atiende.
- Opciones de pip solo de una lista cerrada: `pip_indice` (de momento solo
  `https://download.pytorch.org/whl/cpu`, PyTorch sin CUDA: ~200 MB en vez de 2-4 GB) y
  `pip_ignorar_version_python = true` (`--ignore-requires-python`). `espacio_dependencias_mb` se
  enseña en el diálogo de confirmación.

### «Entiende frases» (`texto_frases`)

- Modelo `sentence-transformers/static-similarity-mrl-multilingual-v1` (Apache 2.0): una tabla de
  vectores por subpalabra y la media de los de la frase, sin red neuronal. Frente a un transformer
  pequeño (MiniLM, 100-500 MB y cálculo pesado) se puede llevar **entero** a TurboWarp, App Inventor,
  Python y HTML con los motores propios (ADR 0008) y da exactamente los mismos números.
- Del vocabulario (105 879 subpalabras) se quedan las 57 426 de alfabeto latino; de cada vector, las
  primeras D dimensiones (el modelo es «Matryoshka»: 32, 64, 128 o 256) en `int8` con una escala
  por fila. Con 64 dimensiones las descargas pesan unos 5 MB.
- El tokenizador WordPiece (minúsculas, sin tildes, separar puntuación) se ha escrito en Python,
  JavaScript y Java y se ha comparado con el de Hugging Face (`tokenizers`) en miles de frases:
  ninguna diferencia.
- Encima, regresión logística (la de «Palabras importantes»). No va a placas.
- Limitación medida: con frases muy cortas en castellano el modelo separa peor que en inglés; con
  ejemplos variados funciona, y entiende frases en otros idiomas que no estaban en los ejemplos.

### ESP-DL (`espdl`)

> La versión 0.2.0 añade audio y ESP32-S31 y corrige un fallo que reiniciaba la placa: ver el
> [ADR 0016](0016-modelos-espressif.md).

- Exportador con destinos propios `esp32s3_espdl` y `esp32p4_espdl` (los de Arduino siguen igual)
  para los algoritmos «CNN de imagen» y «MobileNet 96». Descarga un **proyecto de ESP-IDF** (no un
  sketch), con la red en `.espdl`, un programa que lee imágenes por el puerto serie (protocolo `#IMG`
  del sketch de Arduino, con `enviar.py`) o de la cámara (XIAO ESP32S3 Sense, ESP32-S3-EYE), y el
  LEEME con los pasos en ESP-IDF y VS Code.
- La red portable se traduce a ONNX (comprobado con onnxruntime: diferencia < 1e-6 con el motor) y
  esp-ppq la cuantiza a 8 bits (con igualación de capas) o a 16 bits. Si con 8 bits la clase
  coincide con la plataforma en menos del 90 % de las imágenes de calibración, se repite dejando las
  convoluciones en profundidad a 16 bits (mezcla que ESP-DL admite). Medido con MobileNet 96 y fotos
  de flores: en ESP32-S3 pasa del 45 % al 97 % (548 KB); en ESP32-P4 ya daba el 97 % con 8 bits. Para calibrar, los dos algoritmos guardan ahora `calibracion.npz` (hasta 64 imágenes
  del entrenamiento) junto al modelo; los modelos antiguos hay que generarlos otra vez.
- La cuantización se hace en un proceso aparte (PyTorch no entra en el servidor) y se guarda en la
  carpeta del modelo: la segunda descarga es inmediata.
- esp-ppq 1.3 declara `Python < 3.13`, pero funciona en 3.13 y 3.14 (probado): por eso existe
  `pip_ignorar_version_python`.
- **Desde `espdl` 0.2.1, esp-ppq va dentro del módulo** (`paquetes/`, el `.whl` oficial 1.3.18 sin cambios,
  Apache 2.0) y no se pide a pip. Exige `onnx < 1.20`, sin paquete compilado para Python 3.14: pip
  intentaba compilarlo y la instalación fallaba en Ubuntu 26.04. Con onnx 1.24 funciona. `cuantizar.py`
  lo importa del `.whl`; sus dependencias están en `paquetes_pip`. Al cambiar de versión de esp-ppq hay
  que revisar esa lista.

## Consecuencias

- La plataforma sin los módulos se queda igual: los tests de los integrados no cambian.
- «Entiende frases» descarga 433 MB la primera vez (de Hugging Face) y guarda una tabla reducida.
- ESP-DL: el proyecto descargado se ha compilado con ESP-IDF 5.5 para ESP32-S3 (con cámara) y
  ESP32-P4, pero **no se ha probado en una placa**. El programa usa la API de ESP-DL 3.x
  (`dl::Model`, `TensorBase::assign`) y la primera compilación necesita el registro de componentes
  de Espressif.
- PyTorch en el servidor ocupa ~1,2 GB con la versión sin CUDA.
