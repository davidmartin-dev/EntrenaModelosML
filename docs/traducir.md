# Traducir la plataforma

Guía para los centros que quieran **revisar** una traducción o **añadir** un idioma nuevo.

La interfaz está en nueve idiomas: castellano, inglés, catalán, euskera, gallego, alemán, francés, italiano y portugués. El **castellano es el idioma de origen**: todo se escribe primero en castellano y los demás idiomas se traducen desde él. Salvo el castellano, todas las traducciones se han hecho con inteligencia artificial y están **pendientes de revisión**: mientras un idioma no esté revisado, la web avisa de ello en las páginas del pie y en el selector de idioma.

Los manuales (docente, alumnado, actividades, instalación, administración y documentación técnica) solo están en castellano y en inglés ([docs/en/](en/README.md)).

## Dónde están los textos

| Qué | Dónde |
| --- | --- |
| Interfaz web y errores de la API | `locales/<idioma>.json` |
| Páginas del pie (Acerca de, Términos y privacidad) | `locales/paginas/<página>.<idioma>.md` |
| Nombres, descripciones y «Saber más...» de cada algoritmo | `locales/<idioma>.json` dentro de cada módulo (`entrenamodelosml/modulos/integrados/*/`, `ejemplos/modulos/*/`, `modulos-experimentales/*/`) |
| Textos de las descargas (bloques de TurboWarp y App Inventor, comentarios de los sketches, LEEME) | `locales/<idioma>.json` dentro de cada exportador (`entrenamodelosml/exportadores/integrados/*/` y `exportadores/locales/`) |
| Qué está traducido, de qué versión del castellano y si está revisado | `locales/estado/traducciones.json` (lo escribe la herramienta; no se edita a mano) |

Cada `.json` es un diccionario clave → texto. Las claves no se traducen; solo los textos.

## La herramienta `herramientas/traducir.py`

Se ejecuta desde la carpeta del proyecto con el Python de la plataforma (`venv/bin/python herramientas/traducir.py ...`). No necesita el servidor en marcha.

| Orden | Qué hace |
| --- | --- |
| `estado [IDIOMA]` | Resumen por idioma: textos, los que faltan, los que han cambiado en castellano desde que se tradujeron, marcadores mal y si está revisado |
| `exportar IDIOMA -o pendientes.json` | Escribe solo los textos que faltan o cuyo castellano ha cambiado, en el formato `{"archivo": {"clave": "texto en castellano"}}` |
| `importar IDIOMA traducidos.json` | Mete las traducciones (mismo formato), comprueba los marcadores y marca el idioma como «pendiente de revisión». Rechaza las que tienen marcadores distintos y dice cuáles |
| `revisado IDIOMA` / `revisado IDIOMA --no` | Marca (o desmarca) el idioma como revisado por una persona. Con él marcado, la web deja de mostrar el aviso de traducción automática |
| `sellar IDIOMA` | Da por al día las traducciones que ya están en los `.json` (después de corregirlas a mano) |
| `comprobar` | Falla si a algún idioma le falta un texto o tiene marcadores distintos del castellano. Lo ejecuta `tests/test_traducciones.py` |
| `nuevo IDIOMA NOMBRE` | Crea un idioma nuevo vacío, por ejemplo `nuevo nl Nederlands` |

Así solo se traduce lo nuevo o lo cambiado: cuando alguien cambia un texto en castellano, ese texto vuelve a salir en `exportar` para todos los idiomas, y `estado` lo cuenta como «cambiados». La traducción anterior se sigue usando mientras tanto.

### Marcadores

Hay trozos que deben quedar **exactamente igual** en la traducción; si no, `importar` y `comprobar` los rechazan:

- `{nombre}`: datos que pone el programa (`«Faltan {n} ejemplos»`).
- `{{aix.Clase}}`: nombres de bloques dentro de las instrucciones.
- `[TEXTO]`, `[IMAGEN]`...: argumentos de los bloques de TurboWarp.

El código entre `comillas invertidas` también suele quedar igual; si cambia de cantidad, `estado` lo cuenta como aviso (a veces es correcto, como un nombre de archivo de ejemplo traducido).

### Textos con reglas especiales

- **Claves `aix.*`** (exportador de App Inventor): son nombres de bloques y de parámetros de Java. Deben ser identificadores válidos: sin espacios, tildes ni ñ (`EineSekundeZuhoeren`, `confianca`). Después de cambiarlas hay que recompilar las extensiones (ver más abajo).
- **Textos que la placa escribe por el puerto serie** (módulos experimentales `comun_idf`, claves como `programa.listo`): mejor sin tildes, porque algunos monitores serie no muestran bien UTF-8.
- **Nombre del idioma** (`idioma.nombre` en `locales/<idioma>.json`): en el propio idioma (`Deutsch`, `Français`).

## Revisar un idioma

1. Mira el estado: `venv/bin/python herramientas/traducir.py estado fr`.
2. Revisa los textos en la propia web: elige el idioma en el pie y recorre la plataforma (portada, proyectos, editor de clases, entrenamiento, pruebas, descargas y panel). Así se ve cada texto en su sitio.
3. Corrige directamente en los `.json` y `.md` del idioma (por ejemplo `locales/fr.json`). Mantén los marcadores.
4. Cuando acabes: `sellar fr` (deja las correcciones al día), `comprobar` (sin errores) y `revisado fr`.
5. Si cambiaste claves `aix.*`, recompila las extensiones de App Inventor.
6. Envía los cambios al repositorio (rama y *pull request*), con `locales/estado/traducciones.json` incluido. Indica en la descripción qué partes has revisado.

Revisar también las descargas: descarga un modelo de prueba para TurboWarp, App Inventor, una placa y HTML, y lee los textos y el `LEEME.md` en el idioma elegido (las descargas salen en el idioma de la web).

## Añadir un idioma

1. Crea el idioma: `venv/bin/python herramientas/traducir.py nuevo nl Nederlands`.
2. Saca lo que hay que traducir: `exportar nl -o pendientes-nl.json`. Son unos 1700 textos (la interfaz, los módulos, los exportadores y las dos páginas del pie, que van enteras bajo la clave `*`).
3. Traduce el archivo conservando las claves y los marcadores (a mano, con una herramienta de traducción o con IA). Se puede hacer por partes: `importar` admite archivos con solo algunos textos.
4. Mételo: `importar nl traducidos-nl.json`. Corrige lo que rechace y vuelve a importar.
5. `comprobar` debe terminar sin errores. Mientras falten textos, `comprobar` (y por tanto las pruebas) falla a propósito; la web, en cambio, ya puede usar el idioma, y los textos que faltan salen en castellano.
6. Añade el código a la lista de `tests/test_traducciones.py`.
7. Recompila las extensiones de App Inventor para que haya una `.aix` del idioma (sin ella, la descarga usa la del castellano).
8. Reinicia el servidor: el idioma aparece solo en el selector del pie y en el perfil del docente (la lista sale de `locales/*.json`). No hay que tocar el código.
9. Si la traducción está hecha con IA, déjalo «pendiente de revisión» hasta que una persona la revise.

Usa códigos de idioma de dos letras (`nl`, `pl`, `sv`).

## Recompilar las extensiones de App Inventor

Solo hace falta si cambian las claves `aix.*` o se añade un idioma. Necesita JDK 11 y una copia de [appinventor-sources](https://github.com/mit-cml/appinventor-sources):

```bash
cd entrenamodelosml/exportadores/integrados/appinventor/java
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 python3 construir_aix.py /ruta/a/appinventor-sources
```

Deja una `recursos/aix/entrenamodelosml-<idioma>.aix` por cada `locales/<idioma>.json` del exportador. Se guardan en el repositorio.

## Manuales

Los manuales solo se mantienen en castellano y en inglés. La versión inglesa está en `docs/en/`, con nombres de archivo en inglés; cada archivo enlaza su original y, si difieren, manda el castellano:

| Castellano | Inglés |
| --- | --- |
| `manual-docente.md` | `en/teacher-manual.md` |
| `guia-alumnado.md` | `en/student-guide.md` |
| `actividades/` | `en/activities/` |
| `instalacion.md`, `instalacion-clasica.md`, `instalacion-docker.md` | `en/installation.md`, `en/installation-classic.md`, `en/installation-docker.md` |
| `administracion.md` | `en/administration.md` |
| `modulos.md`, `algoritmos.md`, `exportadores.md`, `desarrollo.md` | `en/modules.md`, `en/algorithms.md`, `en/exporters.md`, `en/development.md` |
| `tecnica/arquitectura.md`, `cola.md`, `crear-algoritmo.md`, `crear-exportador.md` | `en/technical/architecture.md`, `queue.md`, `create-algorithm.md`, `create-exporter.md` |
| `multicentro.md`, `actualizar-2.0.md` | `en/multi-school.md`, `en/upgrading-2.0.md` |
| `traducir.md` | `en/translating.md` |

Las referencias generadas (`tecnica/api.md`, `tecnica/modelo-datos.md`) y los ADR quedan solo en castellano. Las capturas de pantalla son las del castellano (`docs/img/manual/`).

Quien cambie un manual en castellano debe cambiar también la versión inglesa en el mismo *pull request*, o indicar en él que queda pendiente.
