"""CyberPi de Makeblock (2.1, experimental): programas de Python de mBlock para medir con sus sensores.

Una «receta» son los sensores elegidos y cuántos hay de cada uno. Decide las columnas de cada fila y el
código que las calcula (`recursos/medida.py`), que usará también el programa que reconozca con el modelo:
así la placa mide igual al aprender y al reconocer. Sirve para cualquier combinación de módulos: para
admitir uno nuevo basta con añadirlo a `SENSORES`.

El programa se entrega como proyecto de mBlock (.mblock) y los datos salen por el cable, hacia una página
que se abre en el ordenador (`recursos/lector.html`). Ver ADR 0024.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from ..microbit import ErrorReceta, etiqueta, etiquetas
from ..textos import buscar, leer_textos

RECURSOS = Path(__file__).parent / "recursos"

FILAS_POR_GRABACION = 10
MAX_IGUALES = 4            # módulos iguales en una misma cadena
MAX_COLUMNAS = 60
VERSION_EXTENSION = "1.1.46"   # la del dispositivo CyberPi en mBlock con la que se probó

# Cómo se resume un segundo de lecturas y con qué final se nombra cada columna.
RESUMENES = {
    "media": ("",),
    "max": ("",),                                  # 1 si ha pasado en algún momento
    "ultimo": ("",),                               # códigos y ángulos: la media no tendría sentido
    "media_max": ("_media", "_max"),
    "media_var": ("_media", "_var"),
    "completo": ("_media", "_var", "_min", "_max"),
}


@dataclass(frozen=True)
class Senal:
    """Un dato que se lee de la placa. `formas`: (objeto, función, argumentos), por orden de preferencia.

    Los nombres de las funciones cambian entre versiones del firmware, y alguna no existe. Sin formas, es la
    fuerza total de las tres señales anteriores.
    """

    nombre: str
    formas: tuple[tuple, ...]
    resumen: str = "media"
    rapida: bool = False       # 50 lecturas por segundo; las demás se reparten el tiempo que queda


@dataclass(frozen=True)
class Sensor:
    id: str
    grupo: str                 # placa, modulos, camara o mbot2
    senales: tuple[Senal, ...]

    @property
    def repetible(self) -> bool:
        return self.grupo == "modulos"

    @property
    def columnas(self) -> tuple[str, ...]:
        return tuple(s.nombre + final for s in self.senales for final in RESUMENES[s.resumen])


def _ejes(nombre: str, objeto: str, funcion: str, resumen: str) -> tuple[Senal, ...]:
    return tuple(Senal(f"{nombre}_{e}", ((objeto, funcion, (e,)),), resumen, True) for e in "xyz")


def _modulo(id_: str, *formas: tuple, resumen: str = "media", rapida: bool = False) -> Sensor:
    return Sensor(id_, "modulos", (Senal(id_, formas, resumen, rapida),))


# Los módulos reciben siempre un último argumento: su número en la cadena.
SENSORES = (
    Sensor("acelerometro", "placa", (*_ejes("acel", "cyberpi", "get_acc", "completo"),
                                     Senal("acel_fuerza", (), "media_var", True))),
    Sensor("giroscopio", "placa", _ejes("giro", "cyberpi", "get_gyro", "media_var")),
    Sensor("inclinacion", "placa", (Senal("cabeceo", (("cyberpi", "get_pitch", ()),)),
                                    Senal("balanceo", (("cyberpi", "get_roll", ()),)))),
    Sensor("luz_placa", "placa", (Senal("luz_placa", (("cyberpi", "get_bri", ()),)),)),
    Sensor("volumen_placa", "placa", (Senal("volumen", (("cyberpi", "get_loudness", ()),), "media_max", True),)),

    _modulo("distancia", ("ranging_sensor", "get", ()), ("ranging_sensor", "get_distance", ())),
    _modulo("ultrasonidos", ("ultrasonic", "get", ()), ("ultrasonic_sensor", "get_distance", ())),
    _modulo("ultrasonidos2", ("ultrasonic2", "get", ())),
    _modulo("luz", ("light_sensor", "get", ()), ("light_sensor", "get_value", ())),
    _modulo("sonido", ("sound_sensor", "get", ()), ("sound_sensor", "get_loudness", ()),
            resumen="media_max", rapida=True),
    _modulo("temperatura", ("temp_sensor", "get", ()), ("temp_sensor", "get_temperature", ("celsius",))),
    Sensor("aire", "modulos", (
        Senal("aire_temp", (("humiture", "get_temp", ()), ("humiture_sensor", "get_temperature", ("celsius",)),
                            ("humiture", "get_temperature", ("celsius",)))),
        Senal("aire_humedad", (("humiture", "get_humidity", ()), ("humiture_sensor", "get_relative_humidity", ()),
                               ("humiture", "get_relative_humidity", ()))))),
    _modulo("suelo", ("soil_sensor", "get", ()), ("soil_sensor", "get_humidity", ()),
            ("soil_moisture", "get_humidity", ())),
    # El MQ2 suelto solo dice si hay gas: en el firmware 44.01.016, `mq2.get` no existe.
    _modulo("gas", ("mq2", "is_detect", ("high",)), ("gas_sensor", "is_active", ("high",)),
            ("mq2_gas_sensor", "is_active", ("high",)), resumen="max"),
    _modulo("llama", ("flame_sensor", "get", ()), ("flame_sensor", "get_value", ())),
    _modulo("iman", ("magnetic_sensor", "is_detect", ()), ("magnetic_sensor", "is_active", ()), resumen="max"),
    _modulo("presencia", ("pir", "is_detect", ()), ("pir_sensor", "is_activated", ()), resumen="max"),
    _modulo("boton", ("button", "is_press", ()), ("button", "is_pressed", ()), resumen="max"),
    _modulo("deslizador", ("slider", "get", ()), ("slider", "get_value", ())),
    Sensor("palanca", "modulos", (
        Senal("palanca_x", (("joystick", "get_x", ()), ("joystick", "get_value", ("x",)))),
        Senal("palanca_y", (("joystick", "get_y", ()), ("joystick", "get_value", ("y",)))))),
    Sensor("angulo", "modulos", (Senal("angulo", (("angle_sensor", "get", ()),), "ultimo"),
                                 Senal("angulo_vel", (("angle_sensor", "get_speed", ()),)))),
    _modulo("tactil", ("multi_touch", "is_touch", ("any",)), ("multi_touch", "is_active", ("any",)), resumen="max"),
    Sensor("color_doble", "modulos", tuple(
        Senal(f"color_{n}", (("dual_rgb_sensor", f"get_{i}", (1,)),))
        for n, i in (("rojo", "red"), ("verde", "green"), ("azul", "blue")))),
    Sensor("color_cuadruple", "modulos", (
        Senal("linea", (("quad_rgb_sensor", "get_line_sta", ()), ("quad_rgb_sensor", "get_line_sta", ("all",))), "ultimo"),
        *(Senal(f"gris_{c.lower()}", (("quad_rgb_sensor", "get_gray", (c,)),)) for c in ("L2", "L1", "R1", "R2")))),
    Sensor("movimiento", "modulos", tuple(
        Senal(f"mov_{e}", (("motion_sensor", "get_accel", (e,)),), "media_var", True) for e in "xyz")),
    Sensor("ciencias", "modulos", (
        *(Senal(f"cien_{n}", (("science", f, ()),)) for n, f in (
            ("temp", "humiture_get_temp"), ("humedad", "humiture_get_humidity"), ("suelo", "soil_get"),
            ("gas", "mq2_get"), ("llama", "flame_get"), ("presion", "atmos_get"))),
        Senal("cien_presencia", (("science", "pir_is_active", ()),), "max"),
        Senal("cien_brujula", (("science", "compass_get_angle", ()),), "ultimo"))),

    Sensor("camara", "camara", (
        Senal("cam_visto", (("smart_camera", "detect_sign", (1,)),), "max"),
        *(Senal(f"cam_{n}", (("smart_camera", f"get_sign_{f}", (1,)),), "ultimo")
          for n, f in (("x", "x"), ("y", "y"), ("ancho", "wide"), ("alto", "hight"))))),
    Sensor("ruedas", "mbot2", tuple(
        Senal(f"rueda_{n}", (("mbot2", "EM_get_speed", (f"EM{n}",)),)) for n in (1, 2))),
)
POR_ID = {s.id: s for s in SENSORES}


# --- Recetas -----------------------------------------------------------------------------

def leer_receta(texto: str) -> dict[str, int]:
    """«distancia:2,luz» → {"distancia": 2, "luz": 1}, siempre en el orden de `SENSORES`."""
    pedidos: dict[str, int] = {}
    for trozo in filter(None, texto.split(",")):
        id_, _, n = trozo.partition(":")
        s = POR_ID.get(id_)
        if s is None or not re.fullmatch(r"[1-9]?", n) or int(n or 1) > (MAX_IGUALES if s.repetible else 1):
            raise ErrorReceta("microbit_sensores")
        pedidos[id_] = int(n or 1)
    if not pedidos:
        raise ErrorReceta("microbit_sensores")
    receta = {s.id: pedidos[s.id] for s in SENSORES if s.id in pedidos}
    if len(columnas(receta)) > MAX_COLUMNAS:
        raise ErrorReceta("cyberpi_columnas")
    return receta


def _final(numero: int) -> str:
    return "" if numero == 1 else f"_{numero}"


def columnas(receta: dict[str, int]) -> list[str]:
    """Las columnas del segundo módulo igual acaban en «_2», y así sucesivamente."""
    return [c + _final(n) for id_, total in receta.items() for n in range(1, total + 1) for c in POR_ID[id_].columnas]


def receta_de(nombres) -> dict[str, int] | None:
    """La receta cuyas columnas son exactamente `nombres`, o None si no salen de una CyberPi."""
    if not nombres:
        return None
    receta = {}
    for s in SENSORES:
        n = 0
        while n < (MAX_IGUALES if s.repetible else 1) and s.columnas[0] + _final(n + 1) in nombres:
            n += 1
        if n:
            receta[s.id] = n
    return receta if receta and columnas(receta) == list(nombres) else None


def traductor(idioma: str):
    """Función que da los textos de `locales/` en ese idioma (o en castellano, si falta)."""
    textos = leer_textos(Path(__file__).parent)
    return lambda clave: buscar(textos, clave, idioma) or clave


# --- Programa ----------------------------------------------------------------------------

def _recurso(nombre: str) -> str:
    return (RECURSOS / nombre).read_text(encoding="utf-8")


def _rellenar(texto: str, valores: dict[str, str]) -> str:
    return re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m.group(1)], texto)


def codigo_medida(receta: dict[str, int]) -> str:
    """El código que mide un segundo con esos sensores: funciones `preparar` y `medir`."""
    filas, objetos = [], set()
    for id_, total in receta.items():
        s = POR_ID[id_]
        for n in range(1, total + 1):
            for x in s.senales:
                numero = () if s.grupo in ("placa", "mbot2") else (n,)
                formas = tuple((o, f, (*a, *numero)) for o, f, a in x.formas)
                objetos |= {o for o, _, _ in formas}
                filas.append(f"    {(x.nombre + _final(n), x.resumen, x.rapida, formas)!r},")
    modulos = ["cyberpi", *(["mbuild"] if objetos - {"cyberpi", "mbot2"} else []),
               *(["mbot2"] if "mbot2" in objetos else [])]
    return _rellenar(_recurso("medida.py"), {"modulos": ", ".join(modulos), "senales": "\n".join(filas)})


def _textos(codigo: str, t) -> dict[str, str]:
    """Los textos de la pantalla que pide ese código, en ASCII."""
    return {f"t.{c}": json.dumps(etiqueta_pantalla(t(f"cyberpi.pantalla_{c}")))
            for c in re.findall(r"\{\{t\.(\w+)\}\}", codigo)}


def codigo_pantalla(receta: dict[str, int], t) -> str:
    """Pantalla, teclas y `revisar` (sensores en directo): lo que comparten el registro y el modelo exportado."""
    codigo = _recurso("pantalla.py")
    return _rellenar(codigo, _textos(codigo, t) | {"camara": str("camara" in receta)})


def programa(receta: dict[str, int], clases: list[str], t) -> str:
    """Programa de Python que registra datos. Los textos de la pantalla van en ASCII, como las clases."""
    if not clases:
        raise ErrorReceta("microbit_sin_clases")
    registro = _recurso("registro.py")
    return _rellenar(registro, _textos(registro, t) | {
        "medida": codigo_medida(receta).rstrip(), "pantalla": codigo_pantalla(receta, t).rstrip(),
        "clases": repr(tuple(etiquetas(clases))), "cabecera": repr(",".join(["clase", *columnas(receta)])),
        "filas": str(FILAS_POR_GRABACION)})


def etiqueta_pantalla(texto: str) -> str:
    """Como `etiqueta`, pero conserva los dos puntos."""
    return ": ".join(etiqueta(x) for x in texto.split(":")).strip()


def proyecto(codigo: str) -> bytes:
    """Proyecto de mBlock 5 (.mblock) con la CyberPi y el programa de Python ya puesto."""
    dibujos = {n: _recurso(f"{n}.svg").encode() for n in ("escenario", "objeto", "placa")}
    huellas = {n: hashlib.md5(d, usedforsecurity=False).hexdigest() for n, d in dibujos.items()}
    escena = _rellenar(_recurso("project.json"), huellas)
    estado = json.loads(_rellenar(_recurso("mscratch.json"), {"version": VERSION_EXTENSION}))
    estado["spritesState"]["emml-cyberpi"]["codes"] = {"python": codigo}
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", escena)
        for n, d in dibujos.items():
            z.writestr(f"{huellas[n]}.svg", d)
        z.writestr("mscratch.json", json.dumps(estado, ensure_ascii=False))
        z.writestr("mblock5", '{"version":"5.6.1","createdAt":0}')
    return b.getvalue()


def lector(idioma: str, t) -> str:
    """Página que recibe las filas por el cable (Web Serial) y las guarda en un CSV. Funciona sin internet."""
    pagina = _recurso("lector.html")
    html = set(re.findall(r"\{\{h\.(\w+)\}\}", pagina))
    textos = {c: t(f"cyberpi.lector_{c}") for c in
              ("listo", "conectado", "filas", "faltan", "sin_puerto", "ocupado", "desconectado", "navegador",
               "otra", "clase", "numero")}
    valores = {f"h.{c}": t(f"cyberpi.lector_{c}").replace("&", "&amp;").replace("<", "&lt;") for c in html}
    return _rellenar(pagina, valores | {"idioma": idioma, "textos": json.dumps(textos, ensure_ascii=False).replace("<", "\\u003c")})
