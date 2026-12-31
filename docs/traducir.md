# Traducir la plataforma

Guía para los centros que quieran **revisar** una traducción o **añadir** un idioma nuevo.

La interfaz está en nueve idiomas: castellano, inglés, catalán, euskera, gallego, alemán, francés, italiano y portugués. El **castellano es el idioma de origen**: todo se escribe primero en castellano y los demás idiomas se traducen desde él. Salvo el castellano, todas las traducciones se han hecho con inteligencia artificial y están **pendientes de revisión**: mientras un idioma no esté revisado, la web avisa de ello en las páginas del pie y en el selector de idioma.

La documentación de uso también está en los nueve idiomas; se traduce de otra manera, que se explica en [Manuales](#manuales).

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

La **documentación de uso** (guía visual, manual del docente, guía del alumnado, actividades, guías de las placas, instalación, administración, varios centros, actualización y prueba en Windows) está en los nueve idiomas, con sus capturas y sus PDF. La de **desarrollo** está en castellano y en inglés, y las referencias generadas (`tecnica/api.md`, `tecnica/modelo-datos.md`) y los ADR, solo en castellano. Si dos versiones difieren, manda el castellano.

Los originales están en `docs/`; las traducciones, en `docs/<idioma>/`, con los nombres de archivo en inglés (`manual-docente.md` es `fr/teacher-manual.md`). La lista completa está en `DOCUMENTOS`, en `herramientas/documentos/traducciones.py`.

- **El inglés** (`docs/en/`) se escribe a mano: quien cambie un documento en castellano cambia también el inglés en el mismo *pull request*, o indica en él que queda pendiente.
- **Los otros siete** se montan con una memoria de traducción, `herramientas/documentos/memoria/<idioma>.json`, que guarda cada párrafo, celda o pie de foto. **No edites los `.md` de esas carpetas:** se vuelven a escribir al montarlos.

### Traducir lo que ha cambiado

```bash
cd herramientas/documentos
python3 traducciones.py pendientes fr -o pendientes.txt   # un fragmento por línea: número|texto en castellano
cp pendientes.txt fr.txt                                  # traduce en fr.txt lo que va detrás de cada número
python3 traducciones.py importar fr fr.txt pendientes.txt
python3 traducciones.py montar fr                         # escribe docs/fr/
python3 traducciones.py comprobar                         # falla si falta algo en algún idioma
```

En los fragmentos, el destino de cada enlace es un número, `[texto](1)`, y se conserva. Lo que va entre comillas inversas tampoco se traduce.

### Corregir una traducción

Estas traducciones también se han hecho con inteligencia artificial. Para corregir una frase, búscala en `memoria/<idioma>.json`, cambia el texto de la derecha y vuelve a montar ese idioma. También puedes abrir una incidencia en GitHub con la frase y la corrección.

### Capturas y PDF

```bash
npm install                                               # la primera vez, en herramientas/documentos
node capturas.mjs http://127.0.0.1:8070 conjuntos paquetes trabajo todos   # docs/img/guia/<idioma>/
node pdf.mjs todos                                        # docs/pdf/<idioma>/
node pdf.mjs fr guia-visual,manual-docente                # solo algunos
```

`capturas.mjs` necesita un servidor con la base de datos vacía; su cabecera explica cómo prepararlo. `pdf.mjs` termina con un aviso si encuentra un enlace o una imagen que no existe. La documentación de las versiones anteriores se guarda con `historico.sh` (ver el [histórico](historico/README.md#guardar-una-versión-más)).
