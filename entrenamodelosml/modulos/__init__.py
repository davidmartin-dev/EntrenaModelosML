"""Cargador de módulos de algoritmos.

Los módulos están en dos sitios:

- ``entrenamodelosml/modulos/integrados/<id>/``: los que vienen con la aplicación.
- ``<datos>/modulos/<id>/``: los que instala el administrador (fase 7).

Cada carpeta tiene ``manifest.toml`` (descrito en docs/modulos.md) y ``modulo.py``.
"""

from __future__ import annotations

import importlib.util
import re
import sys
import tomllib
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..modelos import Modulo
from .api import VERSION_API, Algoritmo

CARPETA_INTEGRADOS = Path(__file__).parent / "integrados"
TIPOS = {"texto", "imagen", "audio"}
DESTINOS = {"turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4"}
TIPOS_PARAMETRO = {"entero", "real", "opcion", "booleano"}
NIVELES = {"principiante", "avanzado"}
RE_ID = re.compile(r"^[a-z][a-z0-9_]{1,63}$")


class ErrorManifiesto(Exception):
    def __init__(self, problemas: list[str]):
        super().__init__("; ".join(problemas))
        self.problemas = problemas


def carpeta_instalados(datos: Path) -> Path:
    return Path(datos) / "modulos"


def _texto(valor, nombre: str, problemas: list[str], obligatorio: bool = True) -> None:
    if valor is None and not obligatorio:
        return
    if not isinstance(valor, dict) or not isinstance(valor.get("es"), str) or not valor["es"].strip():
        problemas.append(f"«{nombre}» debe ser una tabla de idiomas con al menos «es»")


def _validar_parametro(p: dict, i: int, problemas: list[str]) -> None:
    donde = f"parametros[{i}]"
    if not isinstance(p, dict):
        problemas.append(f"{donde} no es una tabla")
        return
    if not isinstance(p.get("nombre"), str) or not RE_ID.match(p["nombre"]):
        problemas.append(f"{donde}.nombre no es válido")
    tipo = p.get("tipo")
    if tipo not in TIPOS_PARAMETRO:
        problemas.append(f"{donde}.tipo debe ser uno de {sorted(TIPOS_PARAMETRO)}")
        return
    _texto(p.get("etiqueta"), f"{donde}.etiqueta", problemas)
    _texto(p.get("ayuda"), f"{donde}.ayuda", problemas, obligatorio=False)
    defecto = p.get("defecto")
    if tipo == "entero" and (not isinstance(defecto, int) or isinstance(defecto, bool)):
        problemas.append(f"{donde}.defecto debe ser un entero")
    if tipo == "real" and (not isinstance(defecto, (int, float)) or isinstance(defecto, bool)):
        problemas.append(f"{donde}.defecto debe ser un número")
    if tipo == "booleano" and not isinstance(defecto, bool):
        problemas.append(f"{donde}.defecto debe ser true o false")
    if tipo == "opcion":
        opciones = p.get("opciones")
        if not isinstance(opciones, list) or not opciones:
            problemas.append(f"{donde}.opciones debe ser una lista")
        else:
            valores = [o.get("valor") for o in opciones if isinstance(o, dict)]
            if defecto not in valores:
                problemas.append(f"{donde}.defecto debe ser una de las opciones")
            for j, o in enumerate(opciones):
                _texto(o.get("etiqueta") if isinstance(o, dict) else None, f"{donde}.opciones[{j}].etiqueta", problemas)
    if tipo in ("entero", "real"):
        for limite in ("min", "max"):
            if limite in p and not isinstance(p[limite], (int, float)):
                problemas.append(f"{donde}.{limite} debe ser un número")
        if isinstance(defecto, (int, float)) and not (p.get("min", defecto) <= defecto <= p.get("max", defecto)):
            problemas.append(f"{donde}.defecto está fuera de [min, max]")


def leer_manifiesto(carpeta: Path) -> dict:
    """Lee y valida manifest.toml. Lanza ErrorManifiesto con la lista de problemas."""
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
    _texto(m.get("nombre"), "nombre", problemas)
    _texto(m.get("descripcion"), "descripcion", problemas)
    _texto(m.get("como_aprende"), "como_aprende", problemas, obligatorio=False)
    tipos = m.get("tipos")
    if not isinstance(tipos, list) or not tipos or not set(tipos) <= TIPOS:
        problemas.append(f"«tipos» debe ser una lista con valores de {sorted(TIPOS)}")
    if m.get("nivel", "principiante") not in NIVELES:
        problemas.append(f"«nivel» debe ser uno de {sorted(NIVELES)}")
    if not isinstance(m.get("pausable", False), bool):
        problemas.append("«pausable» debe ser true o false")
    destinos = m.get("destinos", [])
    if not isinstance(destinos, list) or not set(destinos) <= DESTINOS:
        problemas.append(f"«destinos» debe ser una lista con valores de {sorted(DESTINOS)}")
    coste = m.get("coste", {})
    if not isinstance(coste, dict):
        problemas.append("«coste» debe ser una tabla")
    else:
        for clave in ("fijo", "por_ejemplo", "por_ejemplo_epoca", "por_epoca"):
            if not isinstance(coste.get(clave, 0), (int, float)) or coste.get(clave, 0) < 0:
                problemas.append(f"coste.{clave} debe ser un número positivo")
    parametros = m.get("parametros", [])
    if not isinstance(parametros, list):
        problemas.append("«parametros» debe ser una lista")
        parametros = []
    nombres = [p.get("nombre") for p in parametros if isinstance(p, dict)]
    if len(nombres) != len(set(nombres)):
        problemas.append("hay parámetros repetidos")
    for i, p in enumerate(parametros):
        _validar_parametro(p, i, problemas)
    if isinstance(coste, dict) and coste.get("parametro_epocas") and coste["parametro_epocas"] not in nombres:
        problemas.append("coste.parametro_epocas no es un parámetro")
    if not (Path(carpeta) / "modulo.py").is_file():
        problemas.append("falta modulo.py")
    if problemas:
        raise ErrorManifiesto(problemas)
    m.setdefault("nivel", "principiante")
    m.setdefault("pausable", False)
    m.setdefault("destinos", [])
    m.setdefault("coste", {})
    m.setdefault("parametros", [])
    m.setdefault("dependencias", [])
    m.setdefault("orden", 100)
    m.setdefault("habilitar_al_instalar", True)
    return m


def dependencias_que_faltan(manifiesto: dict) -> list[str]:
    """Paquetes de Python (nombre de importación) que pide el módulo y no están instalados."""
    import importlib.util

    return [d for d in manifiesto.get("dependencias", []) if importlib.util.find_spec(d) is None]


def cargar_algoritmo(carpeta: Path, manifiesto: dict) -> Algoritmo:
    """Importa modulo.py y crea una instancia de su clase Modulo."""
    nombre = f"emml_modulo_{manifiesto['id']}"
    spec = importlib.util.spec_from_file_location(nombre, Path(carpeta) / "modulo.py")
    codigo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = codigo
    spec.loader.exec_module(codigo)
    clase = getattr(codigo, "Modulo", None)
    if not isinstance(clase, type) or not issubclass(clase, Algoritmo):
        raise ErrorManifiesto(["modulo.py debe definir una clase Modulo que herede de Algoritmo"])
    return clase(manifiesto, Path(carpeta))


def carpetas_de_modulos(datos: Path) -> dict[str, tuple[Path, bool]]:
    """{id: (carpeta, integrado)}. Un módulo instalado con el mismo id que uno integrado lo sustituye."""
    encontrados: dict[str, tuple[Path, bool]] = {}
    for base, integrado in ((CARPETA_INTEGRADOS, True), (carpeta_instalados(datos), False)):
        if base.is_dir():
            for c in sorted(base.iterdir()):
                if c.is_dir() and (c / "manifest.toml").exists():
                    encontrados[c.name] = (c, integrado)
    return encontrados


def sincronizar(s: Session, datos: Path) -> None:
    """Registra en la base de datos los módulos que hay en disco y retira los que ya no están.
    Los integrados se habilitan al registrarse; los instalados esperan a pasar la prueba."""
    en_disco = carpetas_de_modulos(datos)
    registrados = {m.id: m for m in s.scalars(select(Modulo))}
    for id_, (carpeta, integrado) in en_disco.items():
        habilitar = True
        try:
            m = leer_manifiesto(carpeta)
            version, error, habilitar = m["version"], "", m["habilitar_al_instalar"]
            faltan = dependencias_que_faltan(m)
            if faltan:
                error = "faltan los paquetes de Python: " + ", ".join(faltan)
        except ErrorManifiesto as e:
            version, error = "", str(e)
        fila = registrados.get(id_)
        if fila is None:
            fila = Modulo(id=id_, integrado=integrado, habilitado=integrado and habilitar and not error)
            s.add(fila)
        if fila.version != version or fila.ruta != str(carpeta):
            if fila.version and fila.version != version:
                fila.prueba = "sin_probar"  # versión nueva: hay que volver a probarla
            fila.version, fila.ruta, fila.integrado = version, str(carpeta), integrado
        if error:
            fila.habilitado = False
            fila.prueba, fila.prueba_mensaje = "fallido", error
        elif fila.prueba == "fallido" and fila.prueba_mensaje.startswith("faltan los paquetes"):
            # Se han instalado las dependencias que faltaban.
            fila.prueba, fila.prueba_mensaje = "sin_probar", ""
            fila.habilitado = integrado and habilitar
    for id_, fila in registrados.items():
        if id_ not in en_disco:
            s.delete(fila)
    s.flush()


def info_modulo(s: Session, id_: str) -> tuple[Modulo, dict]:
    """Fila de la base de datos y manifiesto de un módulo. Lanza KeyError si no existe o está roto."""
    fila = s.get(Modulo, id_)
    if fila is None or not fila.ruta:
        raise KeyError(id_)
    try:
        return fila, leer_manifiesto(Path(fila.ruta))
    except ErrorManifiesto:
        raise KeyError(id_) from None


# --- Parámetros y coste ------------------------------------------------------------------

def validar_parametros(manifiesto: dict, valores: dict | None) -> dict:
    """Completa con los valores por defecto y comprueba tipos y límites.
    Lanza ValueError(nombre del parámetro) si alguno no es válido."""
    valores = dict(valores or {})
    resultado = {}
    for p in manifiesto.get("parametros", []):
        nombre, tipo = p["nombre"], p["tipo"]
        v = valores.pop(nombre, p["defecto"])
        try:
            if tipo == "entero":
                if isinstance(v, bool) or float(v) != int(float(v)):
                    raise ValueError
                v = int(float(v))
            elif tipo == "real":
                if isinstance(v, bool):
                    raise ValueError
                v = float(v)
            elif tipo == "booleano":
                if not isinstance(v, bool):
                    raise ValueError
            elif tipo == "opcion":
                if v not in [o["valor"] for o in p["opciones"]]:
                    raise ValueError
        except (TypeError, ValueError):
            raise ValueError(nombre) from None
        if tipo in ("entero", "real") and not (p.get("min", v) <= v <= p.get("max", v)):
            raise ValueError(nombre)
        resultado[nombre] = v
    if valores:
        raise ValueError(next(iter(valores)))
    return resultado


def coste_bruto(manifiesto: dict, ejemplos: int, parametros: dict) -> float:
    """Segundos estimados según la fórmula del manifiesto, antes de calibrar:
    fijo + por_ejemplo·n + (por_ejemplo_epoca·n + por_epoca + Σ factor·parámetro)·épocas."""
    c = manifiesto.get("coste", {})
    epocas = parametros.get(c.get("parametro_epocas", ""), 1) or 1
    por_epoca = c.get("por_epoca", 0) + sum(
        factor * float(parametros.get(nombre, 0)) for nombre, factor in c.get("por_epoca_segun", {}).items())
    return max(0.5, c.get("fijo", 1.0) + c.get("por_ejemplo", 0) * ejemplos
               + (c.get("por_ejemplo_epoca", 0) * ejemplos + por_epoca) * epocas)
