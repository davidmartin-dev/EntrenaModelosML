"""Exportadores: llevan un modelo entrenado a TurboWarp, App Inventor, las placas, Python...

Cada exportador es una carpeta con ``manifest.toml`` (destinos, tipos de proyecto y
opciones), ``exportador.py`` y ``locales/<idioma>.json`` (ver api.py y docs/exportadores.md).
Los integrados están en ``integrados/``; el administrador puede añadir otros (o sustituir
uno integrado con el mismo id) en ``<datos>/exportadores/``.
"""

from __future__ import annotations

import importlib.util
import re
import sys
import tomllib
from pathlib import Path

from ..modulos import DESTINOS, TIPOS, ErrorManifiesto
from ..textos import IDIOMA_BASE, buscar, leer_textos
from .api import VERSION_API, Base

CARPETA_INTEGRADOS = Path(__file__).parent / "integrados"
RE_ID = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
RE_EXTENSION = re.compile(r"^[a-z0-9]{1,8}$")
TIPOS_OPCION = {"opcion", "booleano", "texto"}


def carpeta_instalados(datos: Path) -> Path:
    return Path(datos) / "exportadores"


def texto(m: dict, clave: str, idioma: str = IDIOMA_BASE, defecto: str = "") -> str:
    return buscar(m.get("textos", {}), clave, idioma) or defecto


def traductor(m: dict, idioma: str):
    """Función t(clave, **valores) con los textos del exportador en un idioma."""
    def t(clave: str, **valores) -> str:
        s = texto(m, clave, idioma, clave)
        for k, v in valores.items():
            s = s.replace("{" + k + "}", str(v))
        return s
    return t


def _validar_opcion(o, i: int, m: dict, problemas: list[str]) -> None:
    donde = f"opciones[{i}]"
    if not isinstance(o, dict) or not isinstance(o.get("nombre"), str) or not RE_ID.match(o["nombre"]):
        problemas.append(f"{donde}.nombre no es válido")
        return
    if o.get("tipo") not in TIPOS_OPCION:
        problemas.append(f"{donde}.tipo debe ser uno de {sorted(TIPOS_OPCION)}")
        return
    if o["tipo"] == "opcion":
        valores = [v.get("valor") for v in o.get("opciones", []) if isinstance(v, dict)]
        if not valores or o.get("defecto") not in valores:
            problemas.append(f"{donde}: hace falta una lista de opciones que incluya el valor por defecto")
    if o["tipo"] == "booleano" and not isinstance(o.get("defecto"), bool):
        problemas.append(f"{donde}.defecto debe ser true o false")
    if o["tipo"] == "texto" and not isinstance(o.get("defecto", ""), str):
        problemas.append(f"{donde}.defecto debe ser un texto")
    for x in [o] + [v for v in o.get("opciones", []) if isinstance(v, dict)]:
        for d in x.get("destinos", []):
            if d not in m.get("destinos", []):
                problemas.append(f"{donde}.destinos: {d} no es un destino del exportador")
        for t in x.get("tipos", []):
            if t not in m.get("tipos", []):
                problemas.append(f"{donde}.tipos: {t} no es un tipo del exportador")
    if not texto(m, f"opcion.{o['nombre']}.etiqueta"):
        problemas.append(f"falta el texto «opcion.{o['nombre']}.etiqueta» (en locales/es.json)")


def leer_manifiesto(carpeta: Path) -> dict:
    """Lee y valida manifest.toml de un exportador. Lanza ErrorManifiesto con los problemas."""
    ruta = Path(carpeta) / "manifest.toml"
    try:
        m = tomllib.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorManifiesto(["falta manifest.toml"]) from None
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise ErrorManifiesto([f"manifest.toml no se puede leer: {e}"]) from None
    problemas: list[str] = []
    if not isinstance(m.get("id"), str) or not RE_ID.match(m["id"]):
        problemas.append("«id» debe tener solo minúsculas, cifras y _ (2 a 64 caracteres)")
    elif m["id"] != Path(carpeta).name:
        problemas.append("«id» debe coincidir con el nombre de la carpeta")
    if m.get("api") != VERSION_API:
        problemas.append(f"«api» debe ser {VERSION_API}")
    if not isinstance(m.get("version"), str) or not m["version"]:
        problemas.append("falta «version»")
    destinos = m.get("destinos")
    if not isinstance(destinos, list) or not destinos or not set(destinos) <= DESTINOS:
        problemas.append(f"«destinos» debe ser una lista con valores de {sorted(DESTINOS)}")
        m["destinos"] = []
    tipos = m.get("tipos")
    if not isinstance(tipos, list) or not tipos or not set(tipos) <= TIPOS:
        problemas.append(f"«tipos» debe ser una lista con valores de {sorted(TIPOS)}")
    if not isinstance(m.get("extension"), str) or not RE_EXTENSION.match(m["extension"]):
        problemas.append("«extension» debe ser la extensión del archivo que se descarga (zip, js, html...)")
    if not isinstance(m.get("experimental", False), bool):
        problemas.append("«experimental» debe ser true o false")
    for clave in ("dependencias", "paquetes_pip"):
        if not isinstance(m.get(clave, []), list):
            problemas.append(f"«{clave}» debe ser una lista")
    m.setdefault("dependencias", [])
    if "pip_ignorar_version_python" in m and not isinstance(m["pip_ignorar_version_python"], bool):
        problemas.append("«pip_ignorar_version_python» debe ser true o false")
    espacio = m.get("espacio_dependencias_mb")
    if espacio is not None and (not isinstance(espacio, int) or isinstance(espacio, bool) or espacio <= 0):
        problemas.append("«espacio_dependencias_mb» debe ser un número entero de megas")
    m["textos"] = leer_textos(carpeta, problemas)
    for d in m["destinos"]:
        if not texto(m, f"destino.{d}.nombre") and not texto(m, "nombre"):
            problemas.append(f"falta el texto «destino.{d}.nombre» o «nombre» (en locales/es.json)")
    opciones = m.get("opciones", [])
    if not isinstance(opciones, list):
        problemas.append("«opciones» debe ser una lista")
        opciones = []
    for i, o in enumerate(opciones):
        _validar_opcion(o, i, m, problemas)
    if not (Path(carpeta) / "exportador.py").is_file():
        problemas.append("falta exportador.py")
    if problemas:
        raise ErrorManifiesto(problemas)
    m.setdefault("opciones", [])
    m.setdefault("orden", 100)
    m.setdefault("formatos", [])   # tipos de rasgos/cabezas que admite (vacío: todos)
    return m


def carpetas(datos: Path) -> dict[str, Path]:
    """{id: carpeta}. Uno instalado con el mismo id que uno integrado lo sustituye."""
    encontrados: dict[str, Path] = {}
    for base in (CARPETA_INTEGRADOS, carpeta_instalados(datos)):
        if base.is_dir():
            for c in sorted(base.iterdir()):
                if c.is_dir() and (c / "manifest.toml").exists():
                    encontrados[c.name] = c
    return encontrados


def disponibles(datos: Path) -> list[tuple[dict, Path]]:
    """Exportadores con manifiesto válido, por orden. Los que tienen errores se omiten."""
    salida = []
    for carpeta in carpetas(datos).values():
        try:
            salida.append((leer_manifiesto(carpeta), carpeta))
        except ErrorManifiesto:
            continue
    return sorted(salida, key=lambda x: (x[0]["orden"], x[0]["id"]))


def por_destino(datos: Path, deshabilitados=(), tipo: str | None = None) -> dict[str, tuple[dict, Path]]:
    """{destino: (manifiesto, carpeta)}: el primer exportador (por orden) de cada destino, sin contar los que el
    administrador ha deshabilitado. Con `tipo`, solo los que admiten ese tipo de proyecto: dos exportadores pueden
    atender el mismo destino con tipos distintos (micro:bit, con números y con sonidos)."""
    salida: dict[str, tuple[dict, Path]] = {}
    from ..modulos import dependencias_que_faltan

    for m, c in disponibles(datos):
        if tipo is not None and tipo not in m["tipos"]:
            continue
        if m["id"] in deshabilitados or dependencias_que_faltan(m):
            continue    # deshabilitado, o le faltan paquetes de Python (se instalan desde el panel)
        for d in m["destinos"]:
            salida.setdefault(d, (m, c))
    return salida


def _vale(x: dict, destino: str, tipo: str | None) -> bool:
    """¿Se aplica una opción (o un valor de una opción) a este destino y tipo de proyecto?"""
    return (not x.get("destinos") or destino in x["destinos"]) and \
        (tipo is None or not x.get("tipos") or tipo in x["tipos"])


def textos_de(m: dict, destino: str, idioma: str = IDIOMA_BASE, tipo: str | None = None) -> dict:
    """Nombre, descripción y opciones (de ese destino y tipo de proyecto) con sus textos en un idioma."""
    def opcion(o: dict) -> dict:
        base = f"opcion.{o['nombre']}"
        return {"nombre": o["nombre"], "tipo": o["tipo"], "defecto": o.get("defecto", ""),
                "etiqueta": texto(m, f"{base}.etiqueta", idioma, o["nombre"]),
                "ayuda": texto(m, f"{base}.ayuda", idioma),
                "herramienta": o.get("herramienta", ""),
                "opciones": [{"valor": v["valor"], "etiqueta": texto(m, f"{base}.opcion.{v['valor']}", idioma,
                                                                     str(v["valor"]))}
                             for v in o.get("opciones", []) if _vale(v, destino, tipo)]}
    return {"exportador": m["id"], "version": m["version"], "destino": destino, "extension": m["extension"],
            "nombre": texto(m, f"destino.{destino}.nombre", idioma) or texto(m, "nombre", idioma, m["id"]),
            "descripcion": texto(m, f"destino.{destino}.descripcion", idioma) or texto(m, "descripcion", idioma),
            "tiene_instrucciones": bool(instrucciones(m, destino, idioma)),
            "experimental": bool(m.get("experimental")),
            "opciones": [opcion(o) for o in m["opciones"] if _vale(o, destino, tipo)]}


def instrucciones(m: dict, destino: str, idioma: str = IDIOMA_BASE) -> str:
    """Instrucciones de uso en Markdown («saber_mas»), propias del destino si las hay."""
    return texto(m, f"destino.{destino}.saber_mas", idioma) or texto(m, "saber_mas", idioma)


def validar_opciones(m: dict, destino: str, valores: dict | None, tipo: str | None = None) -> dict:
    """Valores de las opciones del destino, con los de por defecto para las que faltan.
    Lanza ValueError(nombre) si alguno no es válido."""
    valores = dict(valores or {})
    salida = {}
    for o in m["opciones"]:
        if not _vale(o, destino, tipo):
            continue
        v = valores.get(o["nombre"], o.get("defecto", ""))
        if o["tipo"] == "booleano":
            if isinstance(v, str):
                v = v.lower() in ("1", "true", "si", "sí", "on")
            v = bool(v)
        elif o["tipo"] == "opcion":
            permitidas = [x["valor"] for x in o["opciones"] if _vale(x, destino, tipo)]
            if v not in permitidas:
                raise ValueError(o["nombre"])
        else:
            v = str(v)[:200]
        salida[o["nombre"]] = v
    return salida


def cargar(carpeta: Path, manifiesto: dict) -> Base:
    """Importa exportador.py y crea una instancia de su clase Exportador."""
    nombre = f"emml_exportador_{manifiesto['id']}"
    spec = importlib.util.spec_from_file_location(nombre, Path(carpeta) / "exportador.py")
    codigo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = codigo
    spec.loader.exec_module(codigo)
    clase = getattr(codigo, "Exportador", None)
    if not isinstance(clase, type) or not issubclass(clase, Base):
        raise ErrorManifiesto(["exportador.py debe definir una clase Exportador que herede de Base"])
    return clase(manifiesto, Path(carpeta))


def admite(m: dict, modelo: dict) -> bool:
    """¿Sabe el exportador manejar este modelo portable? (según «formatos» del manifiesto)."""
    if modelo["tipo"] not in m["tipos"]:
        return False
    if not m["formatos"]:
        return True
    usados = {f"rasgos:{modelo['rasgos']['tipo']}", f"cabeza:{modelo['cabeza']['tipo']}"}
    if modelo.get("red"):
        usados.add("red")
    return usados <= set(m["formatos"])
