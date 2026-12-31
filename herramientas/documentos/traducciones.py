"""Traducciones de la documentación de uso (docs/<idioma>/) a partir del castellano.

Los documentos traducidos no se escriben a mano: se montan con la memoria de cada idioma,
herramientas/documentos/memoria/<idioma>.json, que guarda la traducción de cada fragmento (un párrafo, un punto de una
lista, una celda, un pie de foto). Al cambiar un documento en castellano solo quedan pendientes los fragmentos cambiados.

    python traducciones.py pendientes fr [-o archivo] [documentos]   fragmentos sin traducir, uno por línea: número|texto
    python traducciones.py importar fr archivo [original]            guarda las traducciones (mismo formato y números)
    python traducciones.py montar fr|todos                           escribe docs/<idioma>/
    python traducciones.py comprobar                                 falla si algo falta o los documentos no están montados

En los fragmentos, el destino de los enlaces es un número, [texto](1), y se conserva. El inglés no se monta con esto:
docs/en/ se mantiene a mano.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path, PurePosixPath
import posixpath

RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
MEMORIA = Path(__file__).resolve().parent / "memoria"
IDIOMAS = ["ca", "eu", "gl", "de", "fr", "it", "pt"]
BARRA = {"es": "Castellano", "ca": "Català", "eu": "Euskara", "gl": "Galego", "en": "English", "de": "Deutsch",
         "fr": "Français", "it": "Italiano", "pt": "Português"}
# Documento en castellano → nombre en los demás idiomas (los de docs/en).
DOCUMENTOS = {
    "README": "README", "guia-visual": "visual-guide", "manual-docente": "teacher-manual", "guia-alumnado": "student-guide",
    "actividades/README": "activities/README", "actividades/01-asistente-texto": "activities/01-text-assistant",
    "actividades/02-reciclaje-imagenes": "activities/02-recycling-images", "actividades/03-ordenes-voz": "activities/03-voice-commands",
    "actividades/04-movimientos-sensores": "activities/04-movement-sensors",
    "microbit": "microbit", "cyberpi": "cyberpi", "kit-arduino": "arduino-kit", "kit-microbit": "microbit-kit",
    "instalacion": "installation", "instalacion-clasica": "installation-classic", "instalacion-docker": "installation-docker",
    "instalacion-servidor-existente": "installation-existing-server", "administracion": "administration",
    "multicentro": "multi-school", "actualizar-2.0": "upgrading-2.0", "prueba-windows": "windows-trial",
}
for _c in ("microbit", "cyberpi", "kit-arduino", "kit-microbit"):
    _es, _en = (sorted(x.stem for x in (DOCS / b / _c).glob("*.md")) for b in ("actividades", "en/activities"))
    DOCUMENTOS.update({f"actividades/{_c}/{a}": f"activities/{_c}/{b}" for a, b in zip(_es, _en, strict=True)})
# Los de desarrollo, que solo están en castellano y en inglés.
SOLO_EN = {"desarrollo": "development", "traducir": "translating", "algoritmos": "algorithms", "modulos": "modules",
           "exportadores": "exporters", "tecnica": "technical"}
PDF_USO = {"guia-visual", "manual-docente", "guia-alumnado", "actividades", "actividades-microbit", "actividades-cyberpi",
           "actividades-kit-arduino", "actividades-kit-microbit", "microbit", "cyberpi", "kit-arduino", "kit-microbit",
           "instalacion", "administracion", "multicentro", "actualizar", "prueba-windows"}
LEE_CASTELLANO = {"ca", "eu", "gl"}         # los demás, a la documentación técnica en inglés
AVISO = {
    "ca": "Traducció feta amb IA. Si no coincideix amb l'[original en castellà]({}), val l'original.",
    "eu": "AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin]({}) bat ez badator, jatorrizkoa da baliozkoa.",
    "gl": "Tradución feita con IA. Se non coincide co [orixinal en castelán]({}), vale o orixinal.",
    "de": "Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original]({}).",
    "fr": "Traduction faite avec une IA. En cas de différence, l'[original en espagnol]({}) fait foi.",
    "it": "Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo]({}).",
    "pt": "Tradução feita com IA. Se houver diferenças, vale o [original em castelhano]({}).",
}
PREFIJO = re.compile(r"^(\s*(?:>\s*)?(?:(?:[-*]|\d+\.)\s+)?(?:#{1,6}\s+)?)(.*)$")
ENLACE = re.compile(r"\]\(([^)\s]+)\)")
LETRAS = re.compile(r"[^\W\d_]{2,}")
COMENTARIO = re.compile(r"^(.*?(?:^|\s)(?://|#(?!!))\s?)(\S.*)$")


def traducible(texto: str) -> bool:
    limpio = re.sub(r"`[^`]*`", "", texto)
    return bool(LETRAS.search(re.sub(r"\]\([^)]*\)", "]", limpio)))


def trozos(linea: str, codigo: str | None):
    """[(texto, se_traduce)] de una línea: marcas de Markdown, celdas y pies de foto aparte."""
    if codigo is not None and codigo != "markdown":
        if codigo == "text":
            m = PREFIJO.match(linea)
            return [(m[1], False), (m[2], traducible(m[2]))]
        m = COMENTARIO.match(linea)
        return [(m[1], "codigo"), (m[2], True)] if m and traducible(m[2]) else [(linea, "codigo")]
    m = re.match(r"^(\s*!\[)([^\]]*)(\]\([^)]+\)\s*)$", linea)
    if m:
        return [(m[1], False), (m[2], True), (m[3], False)]
    if linea.lstrip().startswith("|"):
        salida = []
        for i, celda in enumerate(re.split(r"(?<!\\)\|", linea)):
            if i:
                salida.append(("|", False))
            t = celda.strip()
            if not traducible(t):
                salida.append((celda, False))
            else:
                a = celda.index(t)
                salida += [(celda[:a], False), (t, True), (celda[a + len(t):], False)]
        return salida
    m = PREFIJO.match(linea)
    return [(m[1], False), (m[2], traducible(m[2]))]


def abreviar(texto: str) -> tuple[str, list[str]]:
    """Cambia los destinos de los enlaces por números."""
    destinos: list[str] = []

    def cambio(m):
        destinos.append(m[1])
        return f"]({len(destinos)})"
    return ENLACE.sub(cambio, texto), destinos


def lineas(doc: str):
    """(línea, lenguaje del bloque de código o None, es_valla)."""
    codigo = None
    for linea in (DOCS / f"{doc}.md").read_text(encoding="utf-8").split("\n"):
        if linea.lstrip().startswith("```"):
            yield linea, codigo, True
            codigo = (linea.strip()[3:].split() or ["codigo"])[0] if codigo is None else None
        else:
            yield linea, codigo, False


def es_barra(linea: str) -> bool:
    return linea.startswith("**Castellano** ·")


def fragmentos(docs) -> list[str]:
    vistos: dict[str, None] = {}
    for doc in docs:
        for linea, codigo, valla in lineas(doc):
            if valla or es_barra(linea):
                continue
            for texto, si in trozos(linea, codigo):
                if si is True:
                    vistos.setdefault(abreviar(texto)[0])
    return list(vistos)


def cargar(idioma: str) -> dict:
    f = MEMORIA / f"{idioma}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"codigo": {}, "textos": {}}


def guardar(idioma: str, memoria: dict) -> None:
    MEMORIA.mkdir(exist_ok=True)
    orden = {t: i for i, t in enumerate(fragmentos(DOCUMENTOS))}
    memoria["textos"] = dict(sorted(((k, v) for k, v in memoria["textos"].items() if k in orden), key=lambda x: orden[x[0]]))
    (MEMORIA / f"{idioma}.json").write_text(json.dumps(memoria, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ancla(titulo: str) -> str:
    t = re.sub(r"\]\([^)]*\)", "]", titulo)
    t = re.sub(r"[`*\[\]]", "", t).strip().lower()
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")


def titulos(texto: str) -> list[str]:
    salida, cod, usados = [], False, {}
    for linea in texto.split("\n"):
        if linea.lstrip().startswith("```"):
            cod = not cod
        m = None if cod else re.match(r"^#{1,6}\s+(.*)$", linea)
        if m:
            a = ancla(m[1])
            n = usados.get(a, 0)
            usados[a] = n + 1
            salida.append(f"{a}-{n}" if n else a)
    return salida


def destino(enlace: str, doc: str, idioma: str, anclas: dict) -> str:
    """El enlace del documento en castellano, visto desde su traducción."""
    if re.match(r"^(https?:|mailto:)", enlace):
        return enlace
    ruta, _, trozo = enlace.partition("#")
    desde = PurePosixPath(idioma, DOCUMENTOS[doc]).parent
    real = posixpath.normpath(posixpath.join(posixpath.dirname(doc), ruta)) if ruta else f"{doc}.md"
    es = real.removesuffix(".md")
    if es in DOCUMENTOS and (real.endswith(".md") or not ruta):
        if trozo:
            orden = titulos((DOCS / f"{es}.md").read_text(encoding="utf-8"))
            if trozo not in orden:
                raise SystemExit(f"{doc}: no existe el apartado #{trozo} en {es}.md")
            trozo = anclas[es][orden.index(trozo)]
        nuevo = f"{idioma}/{DOCUMENTOS[es]}.md" if ruta else ""
    elif es in SOLO_EN and idioma not in LEE_CASTELLANO:
        nuevo = f"en/{SOLO_EN[es]}" + (".md" if real.endswith(".md") else "/")
    elif m := re.match(r"^pdf/es/(.+)\.pdf$", real):
        otro = idioma if m[1] in PDF_USO else "es" if idioma in LEE_CASTELLANO or m[1] == "decisiones-adr" else "en"
        nuevo = f"pdf/{otro}/{m[1]}.pdf"
    else:
        nuevo = re.sub(r"^img/guia/es/", f"img/guia/{idioma}/", real) + ("/" if ruta.endswith("/") else "")
    if nuevo:
        nuevo = posixpath.relpath(nuevo, desde) + ("/" if nuevo.endswith("/") else "")
    return nuevo + (f"#{trozo}" if trozo else "")


def _ascii(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()


def _pascal(t: str) -> str:
    return "".join(p[0].upper() + p[1:] for p in re.findall(r"[A-Za-z0-9]+", _ascii(t)))


def codigo_traducido(linea: str, mapa: dict[str, str]) -> str:
    """Nombres de clases y de variables dentro de los programas de las actividades."""
    for es, otro in sorted(mapa.items(), key=lambda x: -len(x[0])):
        linea = re.sub(rf"ClaseML\.{_pascal(es)}\b", f"ClaseML.\0{_pascal(otro)}", linea)
        linea = re.sub(rf"\bCLASE_{re.sub('[^A-Z0-9]+', '_', _ascii(es).upper())}\b",
                       "CLASE_\0" + re.sub("[^A-Z0-9]+", "_", _ascii(otro).upper()), linea)
        linea = linea.replace(f'"{es}"', f'"\0{_ascii(otro)}"')
        if es.islower() and es.isidentifier():
            linea = re.sub(rf"(?<![.\w\0]){es}(?![\w(]*\()", f"\0{_ascii(otro)}", linea)
    return linea.replace("\0", "")


def montar(idioma: str) -> tuple[dict[str, str], list[str]]:
    """{archivo: texto} de un idioma y los fragmentos que faltan."""
    memoria = cargar(idioma)
    faltan: list[str] = []

    def pasada(anclas):
        salida = {}
        for doc, nombre in DOCUMENTOS.items():
            hecho, primero = [], True
            for linea, codigo, valla in lineas(doc):
                if es_barra(linea):
                    actual = PurePosixPath(idioma, nombre)
                    hecho.append(" · ".join(
                        f"**{n}**" if i == idioma else
                        f"[{n}]({posixpath.relpath(f'{doc}.md' if i == 'es' else f'{i}/{nombre}.md', actual.parent)})" for i, n in BARRA.items()))
                    continue
                if valla:
                    hecho.append(linea)
                    continue
                nueva = ""
                for texto, si in trozos(linea, codigo):
                    if si == "codigo":
                        nueva += codigo_traducido(texto, memoria["codigo"])
                        continue
                    corto, destinos = abreviar(texto)
                    if si:
                        if corto not in memoria["textos"]:
                            faltan.append(corto)
                        corto = memoria["textos"].get(corto, corto)
                    if codigo is None:
                        corto = re.sub(r"\]\((\d+)\)", lambda m: f"]({destino(destinos[int(m[1]) - 1], doc, idioma, anclas)})", corto)
                    nueva += corto
                hecho.append(nueva)
                if primero and linea.startswith("# "):
                    primero = False
                    original = posixpath.relpath(f"{doc}.md", PurePosixPath(idioma, nombre).parent)
                    hecho += ["", "> " + AVISO[idioma].format(original)]
            salida[doc] = "\n".join(hecho)
        return salida

    class Vacio(dict):
        def __missing__(self, _):
            return Vacio()
    primera = pasada(Vacio())
    faltan.clear()
    return {f"{idioma}/{DOCUMENTOS[d]}.md": t for d, t in pasada({d: titulos(t) for d, t in primera.items()}).items()}, list(dict.fromkeys(faltan))


def etiquetas(idioma: str) -> dict[str, set[str]]:
    """Textos cortos de la interfaz y de los módulos: {castellano: {traducciones}}."""
    salida: dict[str, set[str]] = {}
    for es in RAIZ.glob("**/locales/es.json"):
        if "node_modules" in es.parts or not (otro := es.with_name(f"{idioma}.json")).exists():
            continue
        a, b = (json.loads(x.read_text(encoding="utf-8")) for x in (es, otro))
        for k, v in a.items():
            if isinstance(v, str) and len(v) < 70 and isinstance(b.get(k), str):
                salida.setdefault(v.rstrip(".:"), set()).add(b[k].rstrip(".:"))
    return salida


def negritas(texto: str) -> list[str]:
    return [a or b for a, b in re.findall(r"\*\*([^*]+)\*\*|(?<!\*)\*([^*]+)\*(?!\*)", texto)]


def importar(idioma: str, archivo: Path, original: Path) -> int:
    memoria, nombres, fallos = cargar(idioma), etiquetas(idioma), 0
    def leer(f):
        return dict(l.split("|", 1) for l in f.read_text(encoding="utf-8").split("\n") if re.match(r"^\d+\|", l))
    origen, nuevo = leer(original), leer(archivo)
    for n, texto in nuevo.items():
        es = origen.get(n)
        if es is None:
            print(f"✗ {n}: no está en el original"); fallos += 1
            continue
        for nombre, patron in (("enlaces", r"\]\(\d+\)"), ("código", r"`[^`]+`")):
            a, b = (sorted(re.findall(patron, x)) for x in (es, texto))
            if len(a) != len(b) or (nombre == "enlaces" and a != b):
                print(f"✗ {n}: no coinciden los {nombre}\n   {es}\n   {texto}"); fallos += 1
        a, b = negritas(es), negritas(texto)
        if len(a) != len(b):
            print(f"· {n}: {len(a)} marcas de negrita o cursiva en castellano y {len(b)} en la traducción")
        else:                                       # los nombres de botones y apartados, como en la interfaz
            for x, y in zip(a, b):
                bien = nombres.get(x.rstrip(".:"))
                if bien and y not in a and x[:1].isupper() and y[:1].isupper() and x != "Entrenar" and y.rstrip(".:").strip("«»“”„\"") not in bien and len(bien) == 1 and x != y:
                    z = next(iter(bien)) + re.search(r"[\s.:]*$", y)[0]
                    print(f"→ {n}: «{x}»: «{y}» pasa a «{z}»")
                    texto = texto.replace(f"*{y}*", f"*{z}*", 1)
        memoria["textos"][es] = texto
    guardar(idioma, memoria)
    print(f"{len(nuevo)} fragmentos guardados, {len([x for x in origen if x not in nuevo])} sin traducir, {fallos} fallos")
    return bool(fallos)


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="orden", required=True)
    p = s.add_parser("pendientes"); p.add_argument("idioma"); p.add_argument("documentos", nargs="*"); p.add_argument("-o", type=Path)
    p = s.add_parser("importar"); p.add_argument("idioma"); p.add_argument("archivo", type=Path); p.add_argument("original", type=Path)
    p = s.add_parser("montar"); p.add_argument("idioma")
    s.add_parser("comprobar")
    x = a.parse_args()
    if x.orden == "pendientes":
        hechos = cargar(x.idioma)["textos"]
        texto = "\n".join(f"{i}|{t}" for i, t in enumerate((t for t in fragmentos(x.documentos or DOCUMENTOS) if t not in hechos), 1))
        x.o.write_text(texto + "\n", encoding="utf-8") if x.o else print(texto)
        return 0
    if x.orden == "importar":
        return importar(x.idioma, x.archivo, x.original)
    mal = 0
    for idioma in IDIOMAS if x.orden == "comprobar" or x.idioma == "todos" else [x.idioma]:
        archivos, faltan = montar(idioma)
        if faltan:
            print(f"{idioma}: faltan {len(faltan)} fragmentos"); mal = 1
        if x.orden == "montar":
            for ruta, texto in archivos.items():
                (DOCS / ruta).parent.mkdir(parents=True, exist_ok=True)
                (DOCS / ruta).write_text(texto, encoding="utf-8")
        else:
            distintos = [r for r, t in archivos.items() if not (DOCS / r).exists() or (DOCS / r).read_text(encoding="utf-8") != t]
            if distintos:
                print(f"{idioma}: hay que montar {', '.join(distintos)}"); mal = 1
    return mal


if __name__ == "__main__":
    sys.exit(main())
