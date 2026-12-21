# ADR 0009: servicio de compilación aparte

- Estado: aceptada (petición de David, 2026-12-22)
- Contexto: la fase 6 compilaba con arduino-cli dentro de la petición de descarga, si había
  arduino-cli en el PATH. Una compilación de ESP32 con TensorFlow Lite tarda minutos y usa varios
  núcleos; con 30 alumnos descargando a la vez saturaría el servidor web y competiría con los
  trabajadores que entrenan. Además, tener arduino-cli no basta: hacen falta el núcleo de la placa
  y las librerías que usa cada sketch.

## Decisión

- Un servicio propio, `entrenamodelosml compilador`, con su cola (tabla `compilaciones`), aparte
  del servidor web y de la cola de entrenamiento. Se instala como su propio servicio de systemd o
  en su propio contenedor, y se puede llevar a otra máquina que comparta la base de datos y la
  carpeta de datos.
- Prioridad baja (`nice` 10), una compilación a la vez y como mucho 3 pendientes por proyecto
  (configurable en `[compilacion]`).
- La descarga nunca espera: se descarga el sketch al momento y la comprobación se ve después en la
  página de Descargas.
- El servicio publica en la tabla `servicios` su señal de vida y su inventario (versión de
  arduino-cli, núcleos con sus placas y cabeceras de librerías). El servidor web solo ofrece la
  opción si el servicio vive y la placa tiene su núcleo; las librerías concretas (Chirale,
  ESP_I2S) se comprueban con los `#include` del sketch al descargarlo.

## Consecuencias

- Hay que arrancar un servicio más para tener la comprobación; sin él, todo lo demás funciona y la
  casilla aparece desactivada con el motivo.
- Se usa la base de datos como cola, igual que la de entrenamiento (ADR 0001): sin Redis ni
  RabbitMQ.
