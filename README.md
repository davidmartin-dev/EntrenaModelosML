# EntrenaModelosML

Plataforma web libre para que el alumnado enseñe a una máquina a reconocer **textos, imágenes y sonidos**, en un servidor del propio centro, y se lleve sus modelos a **TurboWarp, App Inventor, placas ESP32 y Arduino, Python o una página web**.

![Generar un modelo](docs/img/manual/13-generar-modelo.png)

## Qué hace

- **Datos.** Clases y ejemplos desde archivos, cámara (con ráfaga), micrófono o texto. Incluye papelera, importación y exportación en .zip, y cuotas por proyecto.
- **Entrenar.** Diez algoritmos: Naive Bayes, regresión logística y red neuronal para texto; MobileNet, k vecinos, MobileNet 96 px y red convolucional para imagen; espectrograma, MFCC y YAMNet para audio. Una cola compartida da a cada entrenamiento su estimación de tiempo, y se puede pausar, reanudar y cancelar.
- **Medir y probar.** Cada modelo tiene una ficha con aciertos por clase y matriz de confusión. Se prueba con archivos, cámara o micrófono en vivo, o texto mientras se escribe, y se pueden comparar dos modelos.
- **Llevárselo.** Extensión de TurboWarp, extensión de App Inventor, proyecto de Arduino para ESP32-S3, ESP32-P4 y UNO R4, módulo de MicroPython para ESP32 y Raspberry Pi Pico, librería de Python o página HTML única. Todo funciona sin conexión.
- **Para el centro.** Hay tres roles: administración, docentes y alumnado. El alumnado entra con el nombre y la contraseña del proyecto, sin correo. El docente tiene un panel de seguimiento. La administración instala algoritmos y exportadores como módulos, ajusta los perfiles de recursos, hace copias de seguridad y configura la caducidad de los proyectos (RGPD).
- **Libre y local.** Licencia MIT. Los datos no salen del servidor. La interfaz está en castellano, catalán, euskera, gallego, inglés, alemán, francés, italiano y portugués (las traducciones están hechas con IA y pendientes de revisión). Para revisar un idioma o añadir otro, ver [docs/traducir.md](docs/traducir.md).

## Instalación

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git && cd EntrenaModelosML
sudo ./instalacion/instalar.sh                                   # Debian/Ubuntu con Apache y systemd
# o con Docker:
cd docker && cp .env.ejemplo .env && docker compose up -d --build
```

Requisitos: Ubuntu 24.04 o más nuevo, o Debian 12 o más nuevo, con 8 GB de RAM recomendados. Ver los manuales de [instalación](docs/instalacion.md): [clásica](docs/instalacion-clasica.md) y [Docker](docs/instalacion-docker.md).

**¿Solo quieres echarle un vistazo en un PC con Windows?** Hay una [prueba rápida en Windows](docs/prueba-windows.md) ([English](docs/prueba-windows.en.md) · [Galego](docs/prueba-windows.gl.md) · [Euskara](docs/prueba-windows.eu.md) · [Català](docs/prueba-windows.ca.md)). Es un mecanismo de prueba para una sola persona en su propio equipo, no una instalación para el aula.

## Documentación

| Para | Documento |
| --- | --- |
| Docentes | [Manual del docente](docs/manual-docente.md) · [Actividades de aula](docs/actividades/) |
| Alumnado | [Guía rápida](docs/guia-alumnado.md) |
| Administración | [Instalación](docs/instalacion.md) · [Prueba rápida en Windows](docs/prueba-windows.md) · [Panel de administración](docs/administracion.md) |
| Desarrollo | [Documentación técnica](docs/tecnica/) · [Guía de desarrollo](docs/desarrollo.md) · [Decisiones (ADR)](docs/adr/) |

Todo el índice está en [docs/](docs/README.md). Los manuales están en castellano y en inglés: *English documentation in [docs/en/](docs/en/README.md).*

## Estado

Versión **1.0.0**. Ver [CHANGELOG.md](CHANGELOG.md).

## Licencia

[MIT](LICENSE). Los conjuntos de ejemplo de imágenes y sonidos tienen sus propias licencias (CC BY): ver `ejemplos/`.
