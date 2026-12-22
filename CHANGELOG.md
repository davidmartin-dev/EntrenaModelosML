# Cambios

## 1.0.0rc1 — candidata para el piloto (22 de diciembre de 2026)

Primera versión completa, para probarla en el aula antes de publicar la 1.0.

**Alumnado y docentes**

- Proyectos de textos, imágenes y sonidos. El alumnado entra con el nombre y la contraseña del proyecto, y puede crearlo con el código del grupo.
- Editor de clases y ejemplos: archivos, cámara con ráfaga, micrófono (un ejemplo por segundo), frases, .zip, papelera, mover ejemplos, duplicados descartados y cuota por proyecto.
- Instrucciones del docente en Markdown para cada proyecto.
- Diez algoritmos integrados, con ayuda «¿Cómo aprende?» y «Saber más...».
- Cola de entrenamientos compartida: estimación de tiempo calibrada, pausa, reanudación, cancelación y recuperación tras un reinicio.
- Registro de modelos con ficha: aciertos con ejemplos reservados, aciertos por clase y matriz de confusión.
- Pruebas con archivos, cámara y micrófono en vivo, o texto mientras se escribe. Se pueden comparar dos modelos.
- Descargas para TurboWarp, App Inventor, ESP32-S3, ESP32-P4, Arduino UNO R4, Python 3 y una página HTML única. Funcionan sin conexión e incluyen instrucciones y un resumen técnico del modelo.
- Panel de seguimiento para docentes y administración.
- Listados con búsqueda y paginación; botones de icono con título emergente; avisos de éxito y de error en todas las operaciones.

**Administración**

- Cuentas de docentes y administradores.
- Algoritmos y exportadores instalables desde .zip, con prueba automática y dependencias de pip.
- Perfiles de recursos y estado del servidor.
- Caducidad de proyectos (RGPD), copias de seguridad diarias y migración de SQLite a MySQL/MariaDB.

**Instalación**

- Paquete clásico (`instalacion/instalar.sh`): Apache con HTTPS y systemd, más `actualizar.sh`, `copia.sh` y `desinstalar.sh`.
- Paquete Docker: imágenes CPU, GPU y básica; Caddy y MariaDB opcional.

**Documentación**

- Manuales de instalación, manual del docente, guía del alumnado y tres actividades de aula.
- Documentación técnica con guías para crear algoritmos y exportadores, y ejemplos instalables.

**Pendiente para la 1.0.0**

- Piloto en el aula de informática y corrección de lo que salga.
- Pruebas en un servidor con systemd real y en placas físicas por parte del centro.
