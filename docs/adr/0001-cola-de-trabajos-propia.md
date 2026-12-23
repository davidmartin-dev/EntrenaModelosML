# ADR 0001: Cola de trabajos propia sobre la base de datos

- Estado: aceptada (propuesta en la fase 0, implementada en la fase 3)
- Fecha: 2026-12-20

## Contexto
Los entrenamientos no pueden ejecutarse dentro de una petición HTTP. Hay que estimar inicio y duración, cancelar siempre, pausar cuando sea posible y repartir el servidor entre hasta 30 proyectos. El instalador debe ser sencillo, sin Redis.

## Decisión
Tabla `trabajos` en la base de datos de la aplicación (SQLite o MySQL) y procesos trabajadores que ejecutan cada entrenamiento en un proceso hijo. El módulo informa del progreso tras cada época y recibe la orden pendiente (seguir, pausar, cancelar). Si no obedece una cancelación en 2 s, el supervisor mata el proceso hijo. La estimación usa la fórmula de coste del módulo corregida con la duración real de trabajos anteriores (media móvil).

## Consecuencias
- Sin servicios extra que instalar. Funciona igual en SQLite y MySQL.
- La pausa solo existe en algoritmos por épocas (redes neuronales).
- Prototipo: `fase0/cola` (rama `fase0-pruebas-concepto`). Resultado: 30 proyectos, error de estimación de inicio de 0,13 s sobre 22 s de cola; pausa, reanudación y cancelación forzada correctas.

## Implementación (fase 3)
- `entrenamodelosml/cola.py`. Tablas `trabajos`, `calibraciones`, `modulos` y `modelos` (migración 0004).
- Un proyecto tiene como mucho un trabajo activo, así que el reparto justo entre proyectos sale solo. Un trabajador reclama un trabajo con un `UPDATE … WHERE estado = 'en_cola'`; si otro se le adelanta, el `UPDATE` no cambia ninguna fila.
- Espera de cancelación configurable (`[cola] espera_cancelacion`, 5 s por defecto en lugar de 2 s, para dar tiempo a guardar en discos lentos).
- Un trabajo en marcha sin latido durante 90 s vuelve a la cola y, si tenía punto de control, sigue desde él. Al parar el servicio, el trabajo en marcha también vuelve a la cola.
- Solo calibran los trabajos que no se pausaron (media móvil con α = 0,3).
