# EntrenaModelosML

Plataforma web libre para que el alumnado enseñe a una máquina a reconocer **textos, imágenes, sonidos y números de sensores**, en un servidor del propio centro, y se lleve sus modelos a **TurboWarp, App Inventor, placas ESP32 y Arduino, Python o una página web**.

| | |
| --- | --- |
| ![Reunir ejemplos de cada clase](docs/img/guia/es/11-datos-imagen.webp) | ![Entrenar un modelo](docs/img/guia/es/33-opciones-avanzadas.webp) |
| ![Ver cómo decide el modelo](docs/img/guia/es/41-ficha-arbol.webp) | ![Comparar dos modelos](docs/img/guia/es/54-comparar-modelos.webp) |

Todas las pantallas, explicadas y ordenadas por quién las usa, están en la **[guía visual](docs/guia-visual.md)** ([PDF](docs/pdf/es/guia-visual.pdf)).

## Qué hace

- **Datos.** Clases y ejemplos desde archivos, cámara (con ráfaga), micrófono, texto o filas de números (CSV). Incluye papelera, importación y exportación en .zip, y cuotas por proyecto.
- **Entrenar.** Catorce algoritmos: Naive Bayes, regresión logística y red neuronal para texto; MobileNet, k vecinos, MobileNet 96 px y red convolucional para imagen; espectrograma, MFCC y YAMNet para audio; árbol de decisión, bosque aleatorio, vecinos más cercanos y red pequeña para números. Hay módulos experimentales opcionales (frases, ESP-NN, ESP-DL y los de las placas del aula). Una cola compartida da a cada entrenamiento su estimación de tiempo, y se puede pausar, reanudar y cancelar.
- **Medir y probar.** Cada modelo tiene una ficha con aciertos por clase y matriz de confusión, y dibujos de cómo decide: el árbol, la red neuronal, el mapa de zonas, las palabras que pesan o cómo está hecho por dentro. Se prueba con archivos, cámara o micrófono en vivo, o texto mientras se escribe, y se pueden comparar dos modelos.
- **Llevárselo.** Extensión de TurboWarp, extensión de App Inventor, proyecto de Arduino para ESP32-S3, ESP32-P4 y UNO R4 (con código C a medida), módulo de MicroPython para ESP32 y Raspberry Pi Pico, librería de Python o página HTML única. Todo funciona sin conexión.
- **Placas del aula (experimental).** Registrar datos y usar el modelo en [micro:bit V2](docs/microbit.md), [CyberPi](docs/cyberpi.md) y los kits escolares de [Arduino UNO R4 WiFi](docs/kit-arduino.md) y [micro:bit V2](docs/kit-microbit.md), con actividades de aula.
- **Para el centro.** Hay cuatro roles: administración, dirección, docentes y alumnado. Un servidor puede dar servicio a varios centros, cada uno con su dirección y sin verse entre sí. El alumnado entra con el nombre y la contraseña del proyecto, sin correo. El docente tiene un panel de seguimiento. La administración instala algoritmos y exportadores como módulos, ajusta los perfiles de recursos, hace copias de seguridad y configura la caducidad de los proyectos (RGPD).
- **Libre y local.** Licencia MIT. Los datos no salen del servidor. La interfaz está en castellano, catalán, euskera, gallego, inglés, alemán, francés, italiano y portugués (las traducciones están hechas con IA y pendientes de revisión). Para revisar un idioma o añadir otro, ver [docs/traducir.md](docs/traducir.md).

## Instalación

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git && cd EntrenaModelosML
sudo ./instalacion/instalar.sh                                   # Debian/Ubuntu con Apache y systemd
# o con Docker:
cd docker && cp .env.ejemplo .env && docker compose up -d --build
```

Requisitos: Ubuntu 24.04 o más nuevo, o Debian 12 o más nuevo, con 8 GB de RAM recomendados. Ver los manuales de [instalación](docs/instalacion.md): [clásica](docs/instalacion-clasica.md) y [Docker](docs/instalacion-docker.md).

**¿Solo quieres echarle un vistazo en un PC con Windows?** Hay una [prueba rápida en Windows](docs/prueba-windows.md) ([en otros idiomas](#en-otros-idiomas-y-en-pdf)). Es un mecanismo de prueba para una sola persona en su propio equipo, no una instalación para el aula.

## Documentación

| Para | Documento |
| --- | --- |
| Todos | [Guía visual](docs/guia-visual.md) ([PDF](docs/pdf/es/guia-visual.pdf)): capturas de todas las pantallas |
| Docentes | [Manual del docente](docs/manual-docente.md) ([PDF](docs/pdf/es/manual-docente.pdf)) · [Actividades de aula](docs/actividades/README.md) ([PDF](docs/pdf/es/actividades.pdf)) |
| Alumnado | [Guía rápida](docs/guia-alumnado.md) ([PDF](docs/pdf/es/guia-alumnado.pdf)) |
| Placas del aula | [micro:bit V2](docs/microbit.md) ([PDF](docs/pdf/es/microbit.pdf)) · [CyberPi](docs/cyberpi.md) ([PDF](docs/pdf/es/cyberpi.pdf)) · [Kit de Arduino](docs/kit-arduino.md) ([PDF](docs/pdf/es/kit-arduino.pdf)) · [Kit de micro:bit](docs/kit-microbit.md) ([PDF](docs/pdf/es/kit-microbit.pdf)) |
| Administración | [Instalación](docs/instalacion.md) ([PDF](docs/pdf/es/instalacion.pdf)) · [Servidor ya en uso](docs/instalacion-servidor-existente.md) · [Actualizar a la 2.0 y la 2.1](docs/actualizar-2.0.md) ([PDF](docs/pdf/es/actualizar.pdf)) · [Varios centros](docs/multicentro.md) ([PDF](docs/pdf/es/multicentro.pdf)) · [Panel de administración](docs/administracion.md) ([PDF](docs/pdf/es/administracion.pdf)) · [Prueba rápida en Windows](docs/prueba-windows.md) ([PDF](docs/pdf/es/prueba-windows.pdf)) |
| Desarrollo | [Documentación técnica](docs/tecnica/) ([PDF](docs/pdf/es/documentacion-tecnica.pdf)) · [Guía de desarrollo](docs/desarrollo.md) ([PDF](docs/pdf/es/desarrollo.pdf)) · [Decisiones (ADR)](docs/adr/) ([PDF](docs/pdf/es/decisiones-adr.pdf)) |

### En otros idiomas y en PDF

La documentación de uso (guía visual, manuales, actividades, instalación y administración) está en los nueve idiomas de la plataforma, cada uno con sus capturas y sus PDF. La de desarrollo está en castellano y en inglés.

| Idioma | Documentación | Para descargar |
| --- | --- | --- |
| Castellano | [docs/README.md](docs/README.md) | [PDF](docs/pdf/es/) |
| Català | [docs/ca/README.md](docs/ca/README.md) | [PDF](docs/pdf/ca/) |
| Euskara | [docs/eu/README.md](docs/eu/README.md) | [PDF](docs/pdf/eu/) |
| Galego | [docs/gl/README.md](docs/gl/README.md) | [PDF](docs/pdf/gl/) |
| English | [docs/en/README.md](docs/en/README.md) | [PDF](docs/pdf/en/) |
| Deutsch | [docs/de/README.md](docs/de/README.md) | [PDF](docs/pdf/de/) |
| Français | [docs/fr/README.md](docs/fr/README.md) | [PDF](docs/pdf/fr/) |
| Italiano | [docs/it/README.md](docs/it/README.md) | [PDF](docs/pdf/it/) |
| Português | [docs/pt/README.md](docs/pt/README.md) | [PDF](docs/pdf/pt/) |

Los documentos de las versiones principales anteriores (1.0 y 2.0) se conservan en el [histórico](docs/historico/README.md).

## Estado

Versión **2.1.2**. Ver [CHANGELOG.md](CHANGELOG.md).

## Licencia

[MIT](LICENSE). Los conjuntos de ejemplo de imágenes y sonidos tienen sus propias licencias (CC BY): ver `ejemplos/`.
