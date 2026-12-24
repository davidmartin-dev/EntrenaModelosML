# ADR 0017: convivir con lo que ya hay en el servidor

- Estado: propuesta (2026-12-24), pendiente de que David la valide. David encontró en sus pruebas un
  Apache con HTTPS, un MySQL en marcha e Icecast en el puerto 8000, y pidió una guía para esos casos y
  un prefijo para las tablas. El modo de hacerlo son decisiones propias.

## Prefijo de las tablas

- `prefijo` en `[base_datos]` (o `ENTRENAMODELOSML_BD_PREFIJO`). `Config.url_bd` lo añade a la URL
  como `?prefijo=`, y `db.crear_motor` lo separa. Así cada conexión lleva el suyo y se puede migrar
  entre bases de datos con prefijos distintos.
- Los modelos conservan sus nombres. Son de tipo `NombreTabla`, y el preparador de identificadores
  del motor les pone el prefijo al escribir el SQL. Sustituir texto en el SQL no servía: hay columnas
  que se llaman como una tabla (`calibracion.muestras`, `modelos.clases`).
- Las migraciones usan `t("tabla")` y `**MYSQL` (`migraciones/nombres.py`). También llevan prefijo la
  tabla `alembic_version` y las claves ajenas con nombre, que en MySQL son únicas en toda la base.
- Las tablas nuevas se crean en utf8mb4 e InnoDB aunque la base de datos tenga otro valor por defecto.
- Las copias guardan los nombres sin prefijo y se pueden restaurar con otro.
- Si hay tablas ajenas con los mismos nombres, la plataforma se detiene antes de cambiar nada.

## Instalador

- Nunca desactiva un sitio de Apache que no sea la página de bienvenida sin modificar. Recarga en vez
  de reiniciar y, si Apache no acepta la configuración, la retira.
- Si el nombre ya lo usa otro sitio, propone otro puerto (8443). Una subcarpeta (`/ml/`) exigiría
  cambiar las rutas de la web y de la API; se descarta por ahora.
- El puerto interno es 8000 o el siguiente libre.
- Con `--mysql-existente` no usa root. `desinstalar.sh --purgar` borra las tablas de la plataforma, y
  la base de datos solo si la creó el instalador y ha quedado vacía. Antes borraba la base entera.
