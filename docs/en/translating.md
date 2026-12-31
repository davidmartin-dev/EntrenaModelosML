# Translating the platform

> English version of [traducir.md](../traducir.md). If the two differ, the Spanish version is the reference.

A guide for schools that want to **review** a translation or **add** a new language.

The interface is available in nine languages: Spanish, English, Catalan, Basque, Galician, German, French, Italian and Portuguese. **Spanish is the source language**: everything is written in Spanish first and the other languages are translated from it. Apart from Spanish, every translation was made with artificial intelligence and is **pending review**: until a language is reviewed, the website says so on the footer pages and in the language selector.

The manuals (teacher, students, activities, installation, administration and technical documentation) are only available in Spanish and English ([docs/en/](README.md)).

## Where the texts are

| What | Where |
| --- | --- |
| Web interface and API errors | `locales/<language>.json` |
| Footer pages (About, Terms and privacy) | `locales/paginas/<page>.<language>.md` |
| Names, descriptions and "Learn more..." of each algorithm | `locales/<language>.json` inside each module (`entrenamodelosml/modulos/integrados/*/`, `ejemplos/modulos/*/`, `modulos-experimentales/*/`) |
| Download texts (TurboWarp and App Inventor blocks, sketch comments, LEEME) | `locales/<language>.json` inside each exporter (`entrenamodelosml/exportadores/integrados/*/` and `exportadores/locales/`) |
| What is translated, from which version of the Spanish and whether it is reviewed | `locales/estado/traducciones.json` (written by the tool; don't edit it by hand) |

Each `.json` is a key → text dictionary. Keys are not translated; only the texts.

## The `herramientas/traducir.py` tool

Run it from the project folder with the platform's Python (`venv/bin/python herramientas/traducir.py ...`). The server doesn't need to be running.

| Command | What it does |
| --- | --- |
| `estado [LANGUAGE]` | Summary per language: texts, missing ones, those whose Spanish changed since they were translated, wrong placeholders and whether it is reviewed |
| `exportar LANGUAGE -o pending.json` | Writes only the texts that are missing or whose Spanish changed, as `{"file": {"key": "Spanish text"}}` |
| `importar LANGUAGE translated.json` | Imports the translations (same format), checks the placeholders and marks the language as "pending review". It rejects those with different placeholders and says which |
| `revisado LANGUAGE` / `revisado LANGUAGE --no` | Marks (or unmarks) the language as reviewed by a person. Once marked, the website stops showing the machine-translation notice |
| `sellar LANGUAGE` | Treats the translations already in the `.json` files as up to date (after correcting them by hand) |
| `comprobar` | Fails if any language is missing a text or has placeholders that differ from the Spanish. `tests/test_traducciones.py` runs it |
| `nuevo LANGUAGE NAME` | Creates an empty new language, for example `nuevo nl Nederlands` |

That way only new or changed texts are translated: when someone changes a Spanish text, it comes out again in `exportar` for every language, and `estado` counts it as "changed". The previous translation keeps being used in the meantime.

### Placeholders

Some pieces must stay **exactly the same** in the translation; otherwise `importar` and `comprobar` reject them:

- `{name}`: values the program fills in (`"{n} examples missing"`).
- `{{aix.Class}}`: block names inside instructions.
- `[TEXTO]`, `[IMAGEN]`...: TurboWarp block arguments.

Code between `backticks` usually stays the same too; if the number of pieces changes, `estado` counts it as a warning (sometimes that is right, like a translated example file name).

### Texts with special rules

- **`aix.*` keys** (App Inventor exporter): they are Java block and parameter names. They must be valid identifiers: no spaces, accents or special letters (`EineSekundeZuhoeren`, `confianca`). After changing them, rebuild the extensions (see below).
- **Texts the board writes on the serial port** (experimental `comun_idf` modules, keys like `programa.listo`): better without accents, because some serial monitors don't show UTF-8 well.
- **Language name** (`idioma.nombre` in `locales/<language>.json`): in the language itself (`Deutsch`, `Français`).

## Reviewing a language

1. Look at the status: `venv/bin/python herramientas/traducir.py estado fr`.
2. Review the texts on the website itself: choose the language in the footer and go through the platform (home page, projects, class editor, training, tests, downloads and panel). That way each text is seen in its place.
3. Correct the language's `.json` and `.md` files directly (for example `locales/fr.json`). Keep the placeholders.
4. When you finish: `sellar fr` (marks your corrections as up to date), `comprobar` (no errors) and `revisado fr`.
5. If you changed `aix.*` keys, rebuild the App Inventor extensions.
6. Send the changes to the repository (branch and pull request), including `locales/estado/traducciones.json`. Say in the description which parts you reviewed.

Review the downloads too: download a test model for TurboWarp, App Inventor, a board and HTML, and read the texts and the `LEEME.md` in the chosen language (downloads come out in the website's language).

## Adding a language

1. Create the language: `venv/bin/python herramientas/traducir.py nuevo nl Nederlands`.
2. Extract what needs translating: `exportar nl -o pending-nl.json`. That is about 1,700 texts (the interface, the modules, the exporters and the two footer pages, which go whole under the `*` key).
3. Translate the file keeping the keys and placeholders (by hand, with a translation tool or with AI). It can be done in parts: `importar` accepts files with only some of the texts.
4. Import it: `importar nl translated-nl.json`. Fix what it rejects and import again.
5. `comprobar` must finish without errors. While texts are missing, `comprobar` (and so the tests) fails on purpose; the website, however, can already use the language, and missing texts appear in Spanish.
6. Add the code to the list in `tests/test_traducciones.py`.
7. Rebuild the App Inventor extensions so that there is a `.aix` for the language (without it, the download uses the Spanish one).
8. Restart the server: the language appears by itself in the footer selector and in the teacher profile (the list comes from `locales/*.json`). No code needs changing.
9. If the translation was made with AI, leave it "pending review" until a person reviews it.

Use two-letter language codes (`nl`, `pl`, `sv`).

## Rebuilding the App Inventor extensions

Only needed if the `aix.*` keys change or a language is added. It needs JDK 11 and a copy of [appinventor-sources](https://github.com/mit-cml/appinventor-sources):

```bash
cd entrenamodelosml/exportadores/integrados/appinventor/java
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 python3 construir_aix.py /path/to/appinventor-sources
```

It leaves one `recursos/aix/entrenamodelosml-<language>.aix` for each `locales/<language>.json` of the exporter. They are kept in the repository.

## Manuals

The **user documentation** (visual guide, teacher manual, student guide, activities, board guides, installation, administration, several schools, upgrading and the Windows trial) is available in the nine languages, with its screenshots and PDF files. The **development** documentation is in Spanish and English, and the generated references (`tecnica/api.md`, `tecnica/modelo-datos.md`) and the ADRs are in Spanish only. If two versions differ, the Spanish one is the reference.

The originals are in `docs/`; the translations are in `docs/<language>/`, with English file names (`manual-docente.md` is `fr/teacher-manual.md`). The full list is `DOCUMENTOS`, in `herramientas/documentos/traducciones.py`.

- **English** (`docs/en/`) is written by hand: whoever changes a Spanish document changes the English one too in the same pull request, or says in it that it is still pending.
- **The other seven** are assembled from a translation memory, `herramientas/documentos/memoria/<language>.json`, which keeps every paragraph, cell and caption. **Do not edit the `.md` files in those folders:** they are written again each time they are assembled.

### Translating what has changed

```bash
cd herramientas/documentos
python3 traducciones.py pendientes fr -o pendientes.txt   # one segment per line: number|Spanish text
cp pendientes.txt fr.txt                                  # in fr.txt, translate what follows each number
python3 traducciones.py importar fr fr.txt pendientes.txt
python3 traducciones.py montar fr                         # writes docs/fr/
python3 traducciones.py comprobar                         # fails if anything is missing in any language
```

In the segments, the target of each link is a number, `[text](1)`, and must be kept. Text between backticks is not translated either.

### Correcting a translation

These translations were made with artificial intelligence too. To correct a sentence, find it in `memoria/<language>.json`, change the text on the right and assemble that language again. You can also open a GitHub issue with the sentence and the correction.

### Screenshots and PDF files

```bash
npm install                                               # the first time, in herramientas/documentos
node capturas.mjs http://127.0.0.1:8070 conjuntos paquetes trabajo todos   # docs/img/guia/<language>/
node pdf.mjs todos                                        # docs/pdf/<language>/
node pdf.mjs fr guia-visual,manual-docente                # only some of them
```

`capturas.mjs` needs a server with an empty database; its header explains how to prepare it. `pdf.mjs` ends with a warning if a link or an image does not exist. The documentation of previous versions is archived with `historico.sh` (see the [archive](../historico/README.md)).
