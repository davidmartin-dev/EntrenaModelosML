"""Auditoría: qué hace cada usuario, en un archivo de texto (ADR 0018).

Cada suceso es una línea JSON en `<datos>/registros/auditoria-AAAA-MM.log` (un archivo por mes, horas
en UTC). La escriben el servidor web, los trabajadores y las órdenes de consola: cada línea se añade
con una sola escritura, así que no se mezclan.

- `RUTAS` dice qué suceso es cada petición de la API. El servidor anota quién la hace, sobre qué
  centro, grupo y proyecto y cómo acaba; las rutas completan los detalles con `anotar()`, que fuera
  de una petición no hace nada. Una ruta nueva que modifique datos hay que añadirla a la tabla
  (`tests/test_auditoria.py` falla si no está).
- Lo que ocurre sin una petición (fin de un entrenamiento, caducidad, copia diaria, consola) se
  apunta con `registrar()`, con el perfil «sistema».
- Nunca se guardan contraseñas ni el contenido de los ejemplos.
- Si no se puede escribir, la petición sigue adelante y el fallo queda en `entrenamodelosml.log`.
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
import unicodedata
from collections.abc import Iterator
from contextvars import ContextVar
from datetime import datetime
from pathlib import Path

from .modelos import Centro, Grupo, Proyecto, Usuario, ahora

registro = logging.getLogger("entrenamodelosml.auditoria")

PERFILES = ("admin", "director", "docente", "alumnado", "sistema", "desconocido")
LIMITES = (10, 20, 50, 100, 200, 500, 1000)

# Tipos de suceso por categoría. Los textos están en locales: auditoria.tipo.* y auditoria.categoria.*
CATEGORIAS: dict[str, tuple[str, ...]] = {
    "acceso": ("sesion_iniciada", "sesion_fallida", "sesion_cerrada", "clave_cambiada", "perfil_cambiado",
               "acceso_denegado"),
    "cuentas": ("cuenta_creada", "cuenta_modificada"),
    "centros": ("centro_creado", "centro_modificado", "centro_borrado"),
    "grupos": ("grupo_creado", "grupo_modificado", "grupo_borrado"),
    "proyectos": ("proyecto_creado", "proyecto_abierto", "proyecto_modificado", "proyecto_archivado",
                  "proyecto_restaurado", "proyecto_borrado", "proyecto_exportado", "programa_descargado"),
    "ejemplos": ("clase_creada", "clase_modificada", "clase_borrada", "ejemplos_anadidos", "ejemplos_movidos",
                 "ejemplos_a_papelera", "ejemplos_restaurados", "ejemplos_borrados"),
    "modelos": ("entrenamiento_pedido", "entrenamiento_pausado", "entrenamiento_reanudado",
                "entrenamiento_cancelado", "entrenamiento_terminado", "entrenamiento_fallido", "modelo_modificado",
                "modelo_borrado", "modelo_probado", "modelo_descargado"),
    "modulos": ("modulo_instalado", "modulo_eliminado", "modulo_habilitado", "modulo_deshabilitado",
                "modulo_comprobado", "dependencias_instaladas"),
    "servidor": ("ajustes_cambiados", "caducidad_aplicada", "copia_creada", "copia_descargada", "copia_borrada",
                 "copia_restaurada", "bd_migrada"),
}
TIPOS = tuple(t for tipos in CATEGORIAS.values() for t in tipos)

# Suceso de cada petición. None: no se registra (no cambia nada). Las que leen datos solo están si se
# registran. La ruta puede precisar el tipo con anotar(tipo=...).
RUTAS: dict[tuple[str, str], str | None] = {
    ("POST", "/api/instalacion/admin"): "cuenta_creada",
    ("POST", "/api/sesion/usuario"): "sesion_iniciada",
    ("POST", "/api/sesion/proyecto"): "sesion_iniciada",
    ("DELETE", "/api/sesion"): "sesion_cerrada",
    ("PUT", "/api/sesion/clave"): "clave_cambiada",
    ("PUT", "/api/sesion/perfil"): "perfil_cambiado",
    ("POST", "/api/admin/docentes"): "cuenta_creada",
    ("PATCH", "/api/admin/docentes/{id_}"): "cuenta_modificada",
    ("POST", "/api/centros"): "centro_creado",
    ("PATCH", "/api/centros/{cid}"): "centro_modificado",
    ("DELETE", "/api/centros/{cid}"): "centro_borrado",
    ("PATCH", "/api/centros/{cid}/ajustes"): "centro_modificado",
    ("PATCH", "/api/centros/{cid}/modulos/{id_}"): "modulo_habilitado",
    ("PATCH", "/api/centros/{cid}/exportadores/{id_}"): "modulo_habilitado",
    ("POST", "/api/centros/{cid}/copias"): "copia_creada",
    ("GET", "/api/centros/{cid}/copias/{nombre}"): "copia_descargada",
    ("DELETE", "/api/centros/{cid}/copias/{nombre}"): "copia_borrada",
    ("POST", "/api/grupos"): "grupo_creado",
    ("PATCH", "/api/grupos/{id_}"): "grupo_modificado",
    ("DELETE", "/api/grupos/{id_}"): "grupo_borrado",
    ("POST", "/api/grupos/{id_}/proyectos"): "proyecto_creado",
    ("POST", "/api/grupos/{id_}/proyectos/importar"): "proyecto_creado",
    ("POST", "/api/proyectos/alta"): "proyecto_creado",
    ("PATCH", "/api/proyectos/{id_}"): "proyecto_modificado",
    ("PUT", "/api/proyectos/{id_}/instrucciones"): "proyecto_modificado",
    ("DELETE", "/api/proyectos/{id_}"): "proyecto_borrado",
    ("GET", "/api/proyectos/{pid}"): "proyecto_abierto",
    ("GET", "/api/proyectos/{pid}/exportar"): "proyecto_exportado",
    ("GET", "/api/proyectos/{pid}/microbit/{papel}"): "programa_descargado",
    ("GET", "/api/proyectos/{pid}/cyberpi/{parte}"): "programa_descargado",
    ("GET", "/api/proyectos/{pid}/kits/arduino/programa"): "programa_descargado",
    ("GET", "/api/proyectos/{pid}/kits/microbit/programa"): "programa_descargado",
    ("POST", "/api/proyectos/{pid}/clases"): "clase_creada",
    ("PATCH", "/api/proyectos/{pid}/clases/{cid}"): "clase_modificada",
    ("PUT", "/api/proyectos/{pid}/clases/orden"): "clase_modificada",
    ("DELETE", "/api/proyectos/{pid}/clases/{cid}"): "clase_borrada",
    ("PUT", "/api/proyectos/{pid}/columnas"): "proyecto_modificado",
    ("POST", "/api/proyectos/{pid}/clases/{cid}/ejemplos"): "ejemplos_anadidos",
    ("POST", "/api/proyectos/{pid}/clases/{cid}/frases"): "ejemplos_anadidos",
    ("POST", "/api/proyectos/{pid}/importar"): "ejemplos_anadidos",
    ("POST", "/api/proyectos/{pid}/ejemplos/mover"): "ejemplos_movidos",
    ("POST", "/api/proyectos/{pid}/ejemplos/papelera"): "ejemplos_a_papelera",
    ("POST", "/api/proyectos/{pid}/papelera/restaurar"): "ejemplos_restaurados",
    ("POST", "/api/proyectos/{pid}/papelera/borrar"): "ejemplos_borrados",
    ("DELETE", "/api/proyectos/{pid}/papelera"): "ejemplos_borrados",
    ("POST", "/api/proyectos/{pid}/estimar"): None,
    ("POST", "/api/proyectos/{pid}/entrenar"): "entrenamiento_pedido",
    ("POST", "/api/trabajos/{id_}/pausar"): "entrenamiento_pausado",
    ("POST", "/api/trabajos/{id_}/reanudar"): "entrenamiento_reanudado",
    ("POST", "/api/trabajos/{id_}/cancelar"): "entrenamiento_cancelado",
    ("PATCH", "/api/proyectos/{pid}/modelos/{mid}"): "modelo_modificado",
    ("DELETE", "/api/proyectos/{pid}/modelos/{mid}"): "modelo_borrado",
    ("POST", "/api/proyectos/{pid}/probar"): "modelo_probado",
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/recorrido"): None,
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/explicar"): "modelo_probado",
    ("GET", "/api/proyectos/{pid}/modelos/{mid}/descargar/{destino}"): "modelo_descargado",
    ("POST", "/api/admin/paquetes"): "modulo_instalado",
    ("PATCH", "/api/admin/modulos/{id_}"): "modulo_habilitado",
    ("DELETE", "/api/admin/modulos/{id_}"): "modulo_eliminado",
    ("POST", "/api/admin/modulos/{id_}/probar"): "modulo_comprobado",
    ("POST", "/api/admin/modulos/{id_}/dependencias"): "dependencias_instaladas",
    ("PATCH", "/api/admin/exportadores/{id_}"): "modulo_habilitado",
    ("DELETE", "/api/admin/exportadores/{id_}"): "modulo_eliminado",
    ("POST", "/api/admin/exportadores/{id_}/dependencias"): "dependencias_instaladas",
    ("PATCH", "/api/admin/ajustes"): "ajustes_cambiados",
    ("POST", "/api/admin/caducidad/aplicar"): "caducidad_aplicada",
    ("POST", "/api/admin/copias"): "copia_creada",
    ("GET", "/api/admin/copias/{nombre}"): "copia_descargada",
    ("DELETE", "/api/admin/copias/{nombre}"): "copia_borrada",
    ("POST", "/api/admin/bd/probar"): None,
    ("POST", "/api/admin/bd/migrar"): "bd_migrada",
}

# Sucesos que se repiten mucho (la cámara en vivo prueba un modelo varias veces por segundo): se apunta
# uno de cada quien, proyecto y elemento por intervalo, en segundos.
AGRUPAR = {"modelo_probado": 60, "proyecto_abierto": 600}
AGRUPAR_FALLOS_ANONIMOS = 60

MAX_TEXTO = 200
CAMPOS = ("perfil", "usuario", "usuario_id", "centro_id", "centro", "grupo_id", "grupo", "proyecto_id", "proyecto",
          "modulo", "elemento", "n", "campos", "error", "error_datos", "ip")


# --- Anotar durante una petición -----------------------------------------------------------------

_peticion: ContextVar[dict | None] = ContextVar("auditoria", default=None)


def empezar() -> dict:
    """Abre las anotaciones de una petición. Las rutas, aunque corran en otro hilo, comparten el dict."""
    datos: dict = {}
    _peticion.set(datos)
    return datos


def anotar(**datos) -> None:
    d = _peticion.get()
    if d is not None:
        d.update(datos)


def en_curso() -> dict:
    """Copia de lo anotado, para completar el suceso desde una tarea en segundo plano."""
    return dict(_peticion.get() or {})


def _de_centro(c: Centro | None) -> dict:
    return {"centro_id": c.id if c else None, "centro": c.nombre if c else ""}


def _de_grupo(g: Grupo | None) -> dict:
    if g is None:
        return {"grupo_id": None, "grupo": ""}
    return {**_de_centro(g.centro), "grupo_id": g.id, "grupo": g.nombre}


def de_proyecto(p: Proyecto) -> dict:
    return {**_de_grupo(p.grupo), **_de_centro(p.centro), "proyecto_id": p.id, "proyecto": p.nombre}


def anotar_actor(usuario: Usuario | None = None, proyecto: Proyecto | None = None) -> None:
    """Quién hace la petición. El alumnado no tiene cuenta: su usuario es el nombre del proyecto.
    Lo del administrador no es de ningún centro, salvo que actúe sobre algo que sí lo sea."""
    if usuario is not None:
        anotar(perfil=usuario.rol, usuario=usuario.usuario, usuario_id=usuario.id,
               **_de_centro(None if usuario.rol == "admin" else usuario.centro))
    elif proyecto is not None:
        anotar(perfil="alumnado", usuario=proyecto.nombre, usuario_id=None, **de_proyecto(proyecto))


def anotar_centro(c: Centro | None) -> None:
    anotar(**_de_centro(c))


def anotar_grupo(g: Grupo) -> None:
    anotar(**_de_grupo(g))


def anotar_proyecto(p: Proyecto) -> None:
    anotar(**de_proyecto(p))


def anotar_cuenta(u: Usuario) -> None:
    """La cuenta sobre la que se actúa. Las de administración no son de ningún centro."""
    anotar(elemento=u.usuario, **_de_centro(None if u.rol == "admin" else u.centro))


# --- Escribir ------------------------------------------------------------------------------------

_cerrojo = threading.Lock()
_vistos: dict[tuple, float] = {}


def _repetido(clave: tuple, segundos: float) -> bool:
    momento = time.monotonic()
    with _cerrojo:
        if len(_vistos) > 5000:
            for k in [k for k, hasta in _vistos.items() if hasta <= momento]:
                del _vistos[k]
        if _vistos.get(clave, 0.0) > momento:
            return True
        _vistos[clave] = momento + segundos
        return False


def _valor(v):
    if isinstance(v, str):
        return v[:MAX_TEXTO]
    if isinstance(v, (list, tuple)):
        return [_valor(x) for x in v[:50]]
    return v


def _marca(momento: datetime) -> str:
    return momento.isoformat(timespec="milliseconds")


def registrar(carpeta: Path, tipo: str, correcto: bool = True, momento: datetime | None = None, **datos) -> None:
    """Añade un suceso. `datos` son los de CAMPOS; los vacíos no se escriben."""
    momento = momento or ahora()
    datos.setdefault("perfil", "sistema")
    suceso = {"momento": _marca(momento), "tipo": tipo, "resultado": "correcto" if correcto else "fallido",
              **{k: _valor(datos[k]) for k in CAMPOS if datos.get(k) not in (None, "", [], {})}}
    linea = (json.dumps(suceso, ensure_ascii=False, separators=(",", ":"), default=str) + "\n").encode("utf-8", "replace")
    try:
        carpeta.mkdir(parents=True, exist_ok=True)
        # O_APPEND y una sola escritura: varios procesos pueden añadir líneas a la vez.
        f = os.open(carpeta / f"auditoria-{momento:%Y-%m}.log",
                    os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o640)
        try:
            os.write(f, linea)
        finally:
            os.close(f)
    except OSError as e:
        registro.error("No se puede escribir en la auditoría: %s", e)


def registrar_peticion(carpeta: Path, metodo: str, ruta: str | None, estado: int, ip: str, datos: dict) -> None:
    """Apunta una petición terminada, si es de las que se registran."""
    if ruta is None:
        return
    tipo = RUTAS.get((metodo, ruta))
    correcto = estado < 400
    identificado = "perfil" in datos
    if tipo is None:
        if not (estado == 403 and identificado):
            return
        tipo = "acceso_denegado"
    elif not correcto and tipo == "sesion_iniciada":
        tipo = "sesion_fallida"
    elif not correcto and not identificado and estado == 401:
        return  # sesión caducada: no se sabe quién es ni se ha hecho nada
    else:
        tipo = datos.get("tipo", tipo)
        if tipo == "sesion_cerrada" and not identificado:
            return
    datos = {"perfil": "desconocido", **datos, "ip": ip}
    if not correcto and "usuario_id" not in datos and estado not in (401, 404):
        # Intentos ya bloqueados o mal formados de quien no ha entrado: que no llenen el disco.
        if _repetido((str(carpeta), tipo, ip, estado), AGRUPAR_FALLOS_ANONIMOS):
            return
    elif correcto and tipo in AGRUPAR:
        quien = (datos["perfil"], datos.get("usuario"), datos.get("proyecto_id"), datos.get("elemento"), ip)
        if _repetido((str(carpeta), tipo, *quien), AGRUPAR[tipo]):
            return
    registrar(carpeta, tipo, correcto, **{k: datos.get(k) for k in CAMPOS})


# --- Buscar --------------------------------------------------------------------------------------

RE_ARCHIVO = re.compile(r"^auditoria-(\d{4}-\d{2})\.log$")


def archivos(carpeta: Path) -> list[tuple[str, Path]]:
    """[("AAAA-MM", ruta)], del más reciente al más antiguo."""
    if not carpeta.is_dir():
        return []
    return sorted(((m[1], f) for f in carpeta.iterdir() if (m := RE_ARCHIVO.match(f.name))), reverse=True)


def _lineas_desde_el_final(ruta: Path, bloque: int = 1 << 16) -> Iterator[bytes]:
    with open(ruta, "rb") as f:
        pos = f.seek(0, os.SEEK_END)
        resto = b""
        while pos > 0:
            leer = min(bloque, pos)
            pos -= leer
            f.seek(pos)
            partes = (f.read(leer) + resto).split(b"\n")
            resto = partes[0]
            yield from reversed(partes[1:])
        yield resto


def normalizar(texto: str) -> str:
    sin_tildes = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.casefold().split())


def buscar(carpeta: Path, limite: int, *, perfil: str = "", usuario: str = "", centro_id: int | None = None,
           centro_desde: datetime | None = None, grupo: str = "", modulo: str = "", modulos: set[str] | None = None,
           tipo: str = "", desde: datetime | None = None, hasta: datetime | None = None) -> tuple[list[dict], bool]:
    """Los sucesos más recientes que cumplen todos los filtros y si hay más que no caben en `limite`.

    `usuario`, `grupo` y `modulo` valen con una parte del texto, sin distinguir mayúsculas ni tildes.
    `centro_id` = 0 son los que no son de ningún centro. `centro_desde` es la fecha de alta del centro:
    descarta lo de otro centro borrado que tuviera el mismo identificador. `modulos` son otros
    identificadores que valen para `modulo` (los de los módulos con ese nombre). `tipo` admite un
    suceso o una categoría. `hasta` no se incluye."""
    usuario, grupo, modulo = normalizar(usuario), normalizar(grupo), normalizar(modulo)
    tipos = set(CATEGORIAS.get(tipo, (tipo,))) if tipo else None
    minimo, maximo = _marca(desde) if desde else "", _marca(hasta) if hasta else "~"
    if centro_desde is not None:
        minimo = max(minimo, _marca(centro_desde))
    # Trozos que tiene que llevar la línea tal como se escribe: evita leer el JSON de las demás.
    trozos = []
    if perfil:
        trozos.append(f'"perfil":"{perfil}"'.encode())
    if centro_id:
        trozos.append(f'"centro_id":{centro_id},'.encode())
    if tipos and len(tipos) == 1:
        trozos.append(f'"tipo":"{next(iter(tipos))}"'.encode())
    encontrados: list[dict] = []
    for mes, ruta in archivos(carpeta):
        if mes < minimo[:7] or mes > maximo[:7]:
            continue
        for linea in _lineas_desde_el_final(ruta):
            if not linea or not all(x in linea for x in trozos):
                continue
            try:
                d = json.loads(linea)
                if not minimo <= d["momento"] < maximo:
                    continue
            except (ValueError, KeyError, TypeError):  # línea a medias (corte de luz, disco lleno)
                continue
            if ((perfil and d.get("perfil") != perfil)
                    or (tipos is not None and d.get("tipo") not in tipos)
                    or (centro_id is not None and (d.get("centro_id") or 0) != centro_id)
                    or (usuario and usuario not in normalizar(d.get("usuario", "")))
                    or (grupo and grupo not in normalizar(d.get("grupo", "")))
                    or (modulo and not (modulo in normalizar(d.get("modulo", ""))
                                        or modulos and modulos.intersection(d.get("modulo", "").split(", "))))):
                continue
            encontrados.append(d)
            if len(encontrados) > limite:
                break
        if len(encontrados) > limite:
            break
    hay_mas = len(encontrados) > limite
    return sorted(encontrados[:limite], key=lambda d: d["momento"], reverse=True), hay_mas


# --- Conservar -----------------------------------------------------------------------------------

def podar(carpeta: Path, meses: int, momento: datetime | None = None) -> list[str]:
    """Borra los archivos de hace más de `meses` meses completos (0 = se conservan todos)."""
    if meses <= 0:
        return []
    momento = momento or ahora()
    total = momento.year * 12 + momento.month - 1 - meses
    limite = f"{total // 12:04d}-{total % 12 + 1:02d}"
    borrados = []
    for mes, ruta in archivos(carpeta):
        if mes < limite:
            ruta.unlink(missing_ok=True)
            borrados.append(ruta.name)
    if borrados:
        registro.info("Auditoría: borrados %s", ", ".join(borrados))
    return borrados
