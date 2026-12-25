# Arquitectura

EntrenaModelosML es una aplicación web de un solo servidor: una API en Python (FastAPI) con una base de datos (SQLite o MySQL/MariaDB), una carpeta de datos y una interfaz en HTML, CSS y JavaScript sin frameworks.

```mermaid
flowchart LR
  subgraph Aula
    N[Navegador<br>web/ + locales/]
  end
  subgraph Servidor
    P[Apache o Caddy<br>HTTPS]
    W[Servidor web<br>entrenamodelosml servir]
    PR[Proceso predictor<br>prediccion.py]
    T[Trabajadores<br>entrenamodelosml trabajador]
    H[Hijo por trabajo<br>módulo de algoritmo]
    BD[(Base de datos<br>SQLite / MySQL)]
    D[/Carpeta de datos/]
  end
  N -- "HTTPS" --> P
  P -- "/api/ → 127.0.0.1:8000" --> W
  P -. "web/, locales/" .-> N
  W --> BD
  W --> D
  W -- "tubería" --> PR
  T -- "toma trabajos y da latidos" --> BD
  T --> H
  H --> D
  PR --> D
```

## Piezas

| Pieza | Código | Qué hace |
| --- | --- | --- |
| Interfaz | `web/` | Página única (`index.html`) con módulos ES en `web/js/`. Cada vista de `web/js/vistas/` pinta una pantalla y llama a la API con `web/js/api.js`. Los textos salen de `locales/<idioma>.json` (`web/js/i18n.js`) |
| API | `entrenamodelosml/principal.py`, `rutas/` | FastAPI. Un router por área: sesión, grupos y proyectos, alumnado, clases y ejemplos, entrenamiento, pruebas, descargas, panel y administración |
| Datos | `modelos.py`, `db.py`, `migraciones/` | SQLAlchemy 2 y Alembic. Ver [modelo-datos.md](modelo-datos.md) |
| Archivos | `almacen.py`, `medios.py`, `ejemplos.py` | Carpeta de cada proyecto, normalización de imágenes (Pillow) y sonidos (ffmpeg), cuotas |
| Cola | `cola.py` | Trabajos en la base de datos, trabajadores en procesos. Ver [cola.md](cola.md) |
| Algoritmos | `modulos/` | Cargador, interfaz (`api.py`), piezas comunes (`comun/`) y los integrados. Ver [../modulos.md](../modulos.md) |
| Pruebas | `prediccion.py`, `rutas/pruebas.py` | Proceso aparte que tiene en memoria los últimos modelos usados ([ADR 0007](../adr/0007-pruebas-en-el-servidor.md)) |
| Exportadores | `exportadores/` | Del formato portable de un modelo a cada destino. Ver [../exportadores.md](../exportadores.md) |
| Administración | `ajustes.py`, `sistema.py`, `paquetes.py`, `copias.py`, `caducidad.py`, `periodicas.py`, `auditoria.py` | Ver [../administracion.md](../administracion.md) |
| Línea de órdenes | `cli.py` | `servir`, `trabajador`, `bd-actualizar`, `crear-admin`, `copia`, `migrar-bd`, `descargar-pesos`, `probar-modulo`, `recursos`... |

## Procesos

- **Servidor web** (`entrenamodelosml servir`). Un proceso de uvicorn que atiende la API. Con `--sin-trabajadores` (así en las instalaciones) no entrena. Lleva un hilo con las tareas periódicas: caducidad cada hora y copia diaria.
- **Proceso predictor.** El servidor web lo arranca la primera vez que alguien usa *Pruebas* y le habla por una tubería. Tiene en memoria los 6 últimos modelos y se cierra tras 10 minutos sin uso. Las redes de TensorFlow no entran así en el proceso web.
- **Trabajadores** (`entrenamodelosml trabajador`). Un supervisor con N procesos que toman trabajos de la base de datos. Cada trabajo corre en un proceso hijo propio (`spawn`), para poder cancelarlo y que un fallo del módulo no tumbe al trabajador.
- **Apache o Caddy.** HTTPS delante de todo. En la instalación clásica, Apache sirve directamente `web/` y `locales/`; en Docker, Caddy lo pasa todo a la API, que también los sirve.

Los procesos solo se comunican por la base de datos y la carpeta de datos (salvo el predictor, que usa su tubería). Por eso los trabajadores pueden reiniciarse sin cortar la web, y al revés.

## Una petición

1. El navegador pide `POST /api/proyectos/7/clases` con la cookie de sesión y la cabecera `X-EntrenaModelosML: 1`.
2. El middleware rechaza con 403 cualquier petición que cambie algo sin esa cabecera (protección CSRF junto con `SameSite=Lax`).
3. La dependencia de sesión (`dependencias.py`) busca la huella del token en `sesiones`, y `permisos.py` comprueba que esa sesión puede ver el proyecto: alumnado del proyecto, docente del grupo, dirección del centro o administrador. Lo de otro centro responde 404 (ADR 0015).
4. La ruta hace su trabajo y responde en JSON. Los errores son `{"detail": {"error": "error.clave", ...}}`, y la web los traduce con `locales/`.
5. La web enseña siempre un aviso de éxito o de error.

## Seguridad

- Contraseñas con Argon2 (`seguridad.py`). Las sesiones están en la base de datos: solo se guarda la huella SHA-256 del token. La cookie es `HttpOnly`, `SameSite=Lax` y `Secure` con HTTPS.
- Límite de intentos fallidos por nombre (5 en 10 minutos) y por IP (50, porque un aula sale por una sola IP). Detrás de Apache o Caddy, la IP se toma de `X-Forwarded-For`, solo si llega desde un proxy de confianza (`ENTRENAMODELOSML_PROXIES`, por defecto `127.0.0.1`).
- Archivos subidos: se normalizan siempre (JPEG sin metadatos, WAV de 16 kHz y texto UTF-8). Los .zip se revisan: nada fuera de su carpeta, límite de archivos y de tamaño descomprimido.
- Los módulos y exportadores instalados son **código Python que se ejecuta en el servidor**: solo los instala el administrador, y deben venir de una fuente de confianza.
- Los datos del alumnado (fotos y voces) no salen del servidor. Las caducidades del panel ayudan a cumplir el RGPD.

## Archivos

Todo lo que no está en la base de datos vive en la carpeta de datos (`datos` en `config.toml`; `/var/lib/entrenamodelosml` en la instalación clásica y `/datos` en Docker):

| Ruta | Contenido |
| --- | --- |
| `proyectos/<id>/` | Un proyecto: `datos/<clase>/<ejemplo>`, `papelera/`, `miniaturas/`, `modelos/<id>/` (modelo, formato portable y descargas), `cache/` (rasgos ya calculados) e `instrucciones.md` |
| `trabajos/<id>/` | Lo que usa un entrenamiento mientras dura: lista de ejemplos, punto de control para la pausa y salida |
| `modulos/<id>/`, `exportadores/<id>/` | Módulos y exportadores instalados desde el panel |
| `pesos/` | Redes preentrenadas (MobileNetV2, YAMNet) |
| `copias/` | Copias de seguridad (.zip) |
| `registros/` | `entrenamodelosml.log` (rota a los 5 MB) y `auditoria-AAAA-MM.log` (actividad de los usuarios, ADR 0018) |
| `tmp/` | Entradas de las pruebas y progreso de importar o exportar; se borra solo |
| `entrenamodelosml.sqlite` | La base de datos, si es SQLite |

## Configuración

Hay tres fuentes. Cada una manda sobre la anterior:

1. `config.toml` (ver `config.ejemplo.toml`, comentado). Ruta en `ENTRENAMODELOSML_CONFIG`.
2. Variables de entorno, pensadas para Docker: `ENTRENAMODELOSML_BD_URL`, `_DATOS`, `_COOKIE_SEGURA`, `_TRABAJADORES` y `_PROXIES`.
3. Los ajustes del panel de administración, en la tabla `ajustes`: perfil de recursos, cuotas, caducidad y copias ([ADR 0010](../adr/0010-ajustes-en-bd-y-copias-logicas.md)).

## Interfaz

- Sin frameworks ni compilación: el navegador carga `web/js/app.js` como módulo ES y este importa el resto.
- `app.js` tiene un enrutador por fragmento (`#/proyecto/modelo`, `#/admin`...) que elige la vista según la sesión.
- Piezas reutilizables: `ui.js` (avisos, ventanas), `iconos.js` (botones de icono con título emergente), `listado.js` (búsqueda y paginación), `progreso.js` (barras de subida y bajada), `captura.js` y `sonido.js` (cámara y micrófono), `markdown.js` (instrucciones, con todo el HTML escapado).
- Todo texto visible usa una clave de `locales/`. La prueba `tests/test_locales.py` comprueba que no falta ninguna, y `tests/test_traducciones.py` que las traducciones están completas y conservan los marcadores. Los idiomas salen de los archivos de `locales/` y la web los pide al servidor. Los módulos y exportadores tienen sus propios `locales/`; si les falta un texto, usan el español. Para revisar un idioma o añadir otro, ver [../traducir.md](../traducir.md).
