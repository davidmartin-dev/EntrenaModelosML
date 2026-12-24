"""Traducciones de EntrenaModelosML: qué falta, qué ha cambiado y comprobación de marcadores.

El castellano (es) es el idioma de origen. Los textos están en:

- `locales/<idioma>.json` (interfaz) y `locales/paginas/<página>.<idioma>.md` (páginas del pie);
- `locales/<idioma>.json` dentro de cada módulo y exportador (integrados, ejemplos y experimentales).

Para saber qué ha cambiado, `locales/estado/traducciones.json` guarda, por idioma y por texto, la huella del
castellano del que se tradujo. Si el castellano cambia, el texto vuelve a estar pendiente.

Órdenes (python herramientas/traducir.py ...):

  estado [IDIOMA]                 resumen por idioma: pendientes, desactualizados, marcadores mal
  exportar IDIOMA [-o ARCHIVO]    escribe en JSON los textos pendientes ({"archivo": {"clave": "texto es"}})
  importar IDIOMA ARCHIVO         mete las traducciones de ARCHIVO (mismo formato), comprueba los
                                  marcadores y marca el idioma como «pendiente de revisión»
  revisado IDIOMA [--no]          marca (o desmarca) el idioma como revisado por una persona
  sellar IDIOMA                   da por al día las traducciones que ya hay (tras corregirlas a mano)
  comprobar                       falla si a algún idioma le falta un texto o tiene marcadores
                                  distintos del castellano (para la integración continua)
  nuevo IDIOMA NOMBRE             crea un idioma nuevo (p. ej. «nuevo nl Nederlands») con todo pendiente

Marcadores que deben quedar igual: {nombre}, [TEXTO] (argumentos de bloques de Scratch), {{x}} y el
código entre `comillas invertidas`. Ver docs/traducir.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "es"
ESTADO = RAIZ / "locales" / "estado" / "traducciones.json"
PAGINAS = RAIZ / "locales" / "paginas"
RE_IDIOMA = re.compile(r"^[a-z]{2}(-[A-Z]{2})?$")
RE_MARCADORES = re.compile(r"\{\{[^{}]*\}\}|\{[a-z_0-9]+\}|\[[A-Z_0-9]+\]")
RE_CODIGO = re.compile(r"`[^`\n]+`")
CARPETAS_EXCLUIDAS = {"node_modules", ".git", "__pycache__", "dist"}


# --- Unidades de traducción ---------------------------------------------------------------------

def carpetas_locales() -> list[Path]:
    """Carpetas `locales/` con un es.json: la de la interfaz y las de módulos y exportadores."""
    salida = []
    for es in sorted(RAIZ.rglob(f"locales/{BASE}.json")):
        if CARPETAS_EXCLUIDAS & set(es.relative_to(RAIZ).parts):
            continue
        salida.append(es.parent)
    return salida


def idiomas() -> list[str]:
    return sorted(f.stem for f in (RAIZ / "locales").glob("*.json")
                  if RE_IDIOMA.match(f.stem) and f.stem != BASE)


def _rel(p: Path) -> str:
    return p.relative_to(RAIZ).as_posix()


def huella(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:10]


def leer_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def escribir_json(p: Path, datos: dict, sangria: int | None = None) -> None:
    if sangria is None:
        sangria = 2
        if p.exists():
            lineas = p.read_text(encoding="utf-8").split("\n")
            if len(lineas) > 1:
                sangria = len(lineas[1]) - len(lineas[1].lstrip(" ")) or 2
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=sangria) + "\n", encoding="utf-8")


def unidades() -> dict[str, dict[str, str]]:
    """{archivo de origen relativo: {clave: texto en castellano}}. Las páginas tienen la clave «*»."""
    salida = {}
    for carpeta in carpetas_locales():
        salida[_rel(carpeta / f"{BASE}.json")] = leer_json(carpeta / f"{BASE}.json")
    for md in sorted(PAGINAS.glob(f"*.{BASE}.md")):
        salida[_rel(md)] = {"*": md.read_text(encoding="utf-8")}
    return salida


def destino(origen: str, idioma: str) -> Path:
    if origen.endswith(".md"):
        return RAIZ / origen.replace(f".{BASE}.md", f".{idioma}.md")
    return (RAIZ / origen).parent / f"{idioma}.json"


def traducciones(origen: str, idioma: str) -> dict[str, str]:
    p = destino(origen, idioma)
    if origen.endswith(".md"):
        return {"*": p.read_text(encoding="utf-8")} if p.exists() else {}
    return leer_json(p)


# --- Comprobaciones -----------------------------------------------------------------------------

def marcadores(texto: str) -> list[str]:
    return sorted(RE_MARCADORES.findall(texto))


def codigo(texto: str) -> list[str]:
    return sorted(RE_CODIGO.findall(texto))


def problemas(original: str, traducido: str) -> list[str]:
    """Errores que impiden usar la traducción: marcadores distintos o texto vacío."""
    salida = []
    if marcadores(original) != marcadores(traducido):
        salida.append(f"marcadores {marcadores(original)} ≠ {marcadores(traducido)}")
    if not traducido.strip() and original.strip():
        salida.append("vacío")
    return salida


def avisos(original: str, traducido: str) -> list[str]:
    """Cosas que conviene mirar: el código entre comillas invertidas cambia (a veces es correcto,
    p. ej. «foto.jpg» → «photo.jpg» en un ejemplo)."""
    if len(codigo(original)) != len(codigo(traducido)):
        return [f"{len(codigo(original))} trozos de código en castellano y {len(codigo(traducido))} traducidos"]
    return []


# --- Estado -------------------------------------------------------------------------------------

def leer_estado() -> dict:
    datos = leer_json(ESTADO)
    datos.setdefault("idiomas", {})
    datos.setdefault("huellas", {})
    return datos


def guardar_estado(datos: dict) -> None:
    datos["idiomas"] = dict(sorted(datos["idiomas"].items()))
    datos["huellas"] = {i: {o: dict(sorted(c.items())) for o, c in sorted(v.items())}
                        for i, v in sorted(datos["huellas"].items())}
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    escribir_json(ESTADO, datos, 1)


def _huella_guardada(estado: dict, idioma: str, origen: str, clave: str) -> str | None:
    return estado["huellas"].get(idioma, {}).get(origen, {}).get(clave)


def _guardar_huella(estado: dict, idioma: str, origen: str, clave: str, texto_es: str) -> None:
    estado["huellas"].setdefault(idioma, {}).setdefault(origen, {})[clave] = huella(texto_es)


def pendientes(idioma: str, estado: dict | None = None) -> dict[str, dict[str, str]]:
    """Textos que faltan o cuyo castellano ha cambiado desde que se tradujeron."""
    estado = estado or leer_estado()
    salida = {}
    for origen, textos in unidades().items():
        hechos = traducciones(origen, idioma)
        for clave, texto in textos.items():
            h = _huella_guardada(estado, idioma, origen, clave)
            if clave not in hechos or (h is not None and h != huella(texto)):
                salida.setdefault(origen, {})[clave] = texto
    return salida


def resumen(idioma: str) -> dict:
    estado = leer_estado()
    pend = pendientes(idioma, estado)
    faltan = cambiados = 0
    for origen, claves in pend.items():
        for clave in claves:
            if _huella_guardada(estado, idioma, origen, clave):
                cambiados += 1
            else:
                faltan += 1
    malos, mirar = [], []
    total = 0
    for origen, textos in unidades().items():
        hechos = traducciones(origen, idioma)
        for clave, texto in textos.items():
            total += 1
            if clave in hechos:
                for p in problemas(texto, hechos[clave]):
                    malos.append(f"{origen} {clave}: {p}")
                for p in avisos(texto, hechos[clave]):
                    mirar.append(f"{origen} {clave}: {p}")
    info = estado["idiomas"].get(idioma, {})
    return {"idioma": idioma, "total": total, "faltan": faltan, "cambiados": cambiados, "marcadores": malos,
            "avisos": mirar,
            "revisado": bool(info.get("revisado"))}


# --- Órdenes ------------------------------------------------------------------------------------

def orden_estado(args) -> int:
    for i in [args.idioma] if args.idioma else idiomas():
        r = resumen(i)
        revision = "revisado" if r["revisado"] else "pendiente de revisión"
        print(f"{i}: {r['total']} textos, faltan {r['faltan']}, cambiados {r['cambiados']}, "
              f"marcadores mal {len(r['marcadores'])}, avisos {len(r['avisos'])} ({revision})")
        for m in r["marcadores"][:20]:
            print("   ", m)
        if args.idioma:
            for m in r["avisos"]:
                print("    aviso:", m)
            for origen, claves in pendientes(args.idioma).items():
                for clave in claves:
                    print("    pendiente:", origen, clave)
    return 0


def orden_exportar(args) -> int:
    datos = pendientes(args.idioma)
    texto = json.dumps(datos, ensure_ascii=False, indent=1) + "\n"
    if args.o:
        Path(args.o).write_text(texto, encoding="utf-8")
        print(f"{sum(len(v) for v in datos.values())} textos pendientes en {args.o}", file=sys.stderr)
    else:
        sys.stdout.write(texto)
    return 0


def _ordenar_como(origen: dict, traducido: dict) -> dict:
    """Mismo orden de claves que el castellano; las claves que ya no existen se quitan."""
    return {k: traducido[k] for k in origen if k in traducido}


def orden_importar(args) -> int:
    nuevas = json.loads(Path(args.archivo).read_text(encoding="utf-8"))
    estado = leer_estado()
    todas = unidades()
    errores, hechos = [], 0
    for origen, claves in nuevas.items():
        if origen not in todas:
            errores.append(f"{origen}: no es un archivo de origen")
            continue
        actuales = traducciones(origen, args.idioma)
        for clave, texto in claves.items():
            if clave not in todas[origen]:
                errores.append(f"{origen} {clave}: no existe en castellano")
                continue
            mal = problemas(todas[origen][clave], texto)
            if mal:
                errores.append(f"{origen} {clave}: {'; '.join(mal)}")
                continue
            actuales[clave] = texto
            _guardar_huella(estado, args.idioma, origen, clave, todas[origen][clave])
            hechos += 1
        p = destino(origen, args.idioma)
        if origen.endswith(".md"):
            if "*" in actuales:
                p.write_text(actuales["*"], encoding="utf-8")
        else:
            escribir_json(p, _ordenar_como(todas[origen], actuales), leer_sangria(RAIZ / origen))
    estado["idiomas"].setdefault(args.idioma, {})["revisado"] = False
    guardar_estado(estado)
    print(f"{hechos} textos importados en {args.idioma} (pendiente de revisión)")
    for e in errores:
        print("  NO:", e)
    return 1 if errores else 0


def leer_sangria(p: Path) -> int:
    lineas = p.read_text(encoding="utf-8").split("\n")
    return (len(lineas[1]) - len(lineas[1].lstrip(" "))) if len(lineas) > 1 else 2


def orden_revisado(args) -> int:
    estado = leer_estado()
    estado["idiomas"].setdefault(args.idioma, {})["revisado"] = not args.no
    guardar_estado(estado)
    print(f"{args.idioma}: {'revisado' if not args.no else 'pendiente de revisión'}")
    return 0


def orden_sellar(args) -> int:
    """Da por buenas las traducciones que ya hay (p. ej. tras corregirlas a mano en los .json)."""
    estado = leer_estado()
    n = 0
    for origen, textos in unidades().items():
        hechos = traducciones(origen, args.idioma)
        for clave, texto in textos.items():
            if clave in hechos and not problemas(texto, hechos[clave]):
                _guardar_huella(estado, args.idioma, origen, clave, texto)
                n += 1
    estado["idiomas"].setdefault(args.idioma, {"revisado": False})
    guardar_estado(estado)
    print(f"{args.idioma}: {n} textos al día")
    return 0


def orden_comprobar(args) -> int:
    fallos = 0
    for i in idiomas():
        r = resumen(i)
        if r["faltan"] or r["marcadores"]:
            fallos += 1
            print(f"{i}: faltan {r['faltan']} textos; marcadores mal: {len(r['marcadores'])}")
            for m in r["marcadores"][:20]:
                print("   ", m)
        if r["cambiados"]:
            print(f"{i}: aviso, {r['cambiados']} textos con el castellano cambiado (siguen valiendo)")
    return 1 if fallos else 0


def orden_nuevo(args) -> int:
    if not RE_IDIOMA.match(args.idioma) or args.idioma == BASE:
        print("Código de idioma no válido (dos letras, p. ej. «nl»).", file=sys.stderr)
        return 1
    p = RAIZ / "locales" / f"{args.idioma}.json"
    if p.exists():
        print(f"{p} ya existe.", file=sys.stderr)
        return 1
    escribir_json(p, {"idioma.nombre": args.nombre}, leer_sangria(RAIZ / "locales" / f"{BASE}.json"))
    estado = leer_estado()
    estado["idiomas"][args.idioma] = {"revisado": False}
    guardar_estado(estado)
    print(f"Creado {p.relative_to(RAIZ)}. Ahora: exportar {args.idioma}, traducir e importar.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("estado")
    e.add_argument("idioma", nargs="?")
    x = sub.add_parser("exportar")
    x.add_argument("idioma")
    x.add_argument("-o")
    m = sub.add_parser("importar")
    m.add_argument("idioma")
    m.add_argument("archivo")
    r = sub.add_parser("revisado")
    r.add_argument("idioma")
    r.add_argument("--no", action="store_true")
    sub.add_parser("comprobar")
    se = sub.add_parser("sellar")
    se.add_argument("idioma")
    n = sub.add_parser("nuevo")
    n.add_argument("idioma")
    n.add_argument("nombre")
    args = ap.parse_args(argv)
    return {"estado": orden_estado, "exportar": orden_exportar, "importar": orden_importar,
            "revisado": orden_revisado, "comprobar": orden_comprobar, "sellar": orden_sellar, "nuevo": orden_nuevo}[args.orden](args)


if __name__ == "__main__":
    sys.exit(main())
