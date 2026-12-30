"""Kit de Arduino UNO R4 WiFi: programa que mide, guarda en la placa y envía los datos por el cable.

La receta son los sensores elegidos. De ella salen las columnas, el esquema de conexiones y el programa.
Las cuentas de `recursos/arduino/medida.h` son las que usa también el programa con el modelo (exportador `kit_arduino`).
"""

from __future__ import annotations

import io
import json
import zipfile
import zlib
from dataclasses import dataclass

from . import FILAS_POR_GRABACION, html, lector, recurso, rellenar
from ..microbit import ErrorReceta, etiqueta, etiquetas

MEMORIA, PORTADA = 8192, 16      # bytes de la placa que se conservan sin corriente, y los que ocupa la portada


@dataclass(frozen=True)
class Sensor:
    id: str
    puerto: str
    columnas: tuple[tuple[str, int], ...]      # nombre y escala: 100, dos decimales; 10, uno
    biblioteca: str = ""

    @property
    def nombres(self) -> tuple[str, ...]:
        return tuple(n for n, _ in self.columnas)


# Los nombres de las columnas son distintos de los de micro:bit y CyberPi: la receta se deduce de ellos.
# Las medidas del sonido por tonos (`recursos/comun/tonos.h`), en el orden en que las da la placa.
TONOS = ("muy_graves", "graves", "medios", "altos", "agudos", "muy_agudos", "fuerza", "fuerza_max", "fuerza_var", "sonando")

SENSORES = (
    Sensor("acelerometro", "I2C", (
        *((f"eje_{e}_{r}", 100) for e in "xyz" for r in ("media", "var", "min", "max")),
        ("eje_total_media", 100), ("eje_total_var", 100)), "Adafruit LIS3DH"),
    Sensor("sonido", "A2", (("ruido_media", 10), ("ruido_var", 10), ("ruido_max", 10))),
    Sensor("luz", "A0", (("brillo_media", 10), ("brillo_var", 10))),
    Sensor("ambiente", "D4", (("ambiente_temp", 10), ("ambiente_humedad", 10)), "DHT sensor library"),
    Sensor("presion", "I2C", (("presion_aire", 10),), "Adafruit BMP085 Library"),
    Sensor("bandas", "A2", tuple((f"bandas_{x}", 10) for x in TONOS)),       # el mismo módulo que «sonido»
)
POR_ID = {s.id: s for s in SENSORES}
# Lo que no mide: elegir la clase y grabar en la propia placa, y verlo en la pantalla.
OPCIONES = {"mandos": "", "pantalla": "Adafruit SSD1306"}
SIEMPRE = (("led", "D3"), ("zumbador", "D5"))


def leer_receta(texto: str) -> tuple[list[str], list[str]]:
    """«luz,acelerometro,mandos» → (["acelerometro", "luz"], ["mandos"]), siempre en el mismo orden."""
    pedidos = {x for x in texto.split(",") if x}
    sensores = [s.id for s in SENSORES if s.id in pedidos]
    if not sensores or pedidos - set(POR_ID) - set(OPCIONES):
        raise ErrorReceta("microbit_sensores")
    return sensores, [o for o in OPCIONES if o in pedidos]


def columnas(sensores: list[str]) -> list[str]:
    return [n for s in sensores for n in POR_ID[s].nombres]


def receta_de(nombres) -> list[str] | None:
    """Los sensores cuyas columnas son exactamente `nombres`, o None si no salen de este kit."""
    sensores = [s.id for s in SENSORES if s.nombres[0] in (nombres or ())]
    return sensores if sensores and columnas(sensores) == list(nombres) else None


def filas_que_caben(sensores: list[str]) -> int:
    return (MEMORIA - PORTADA) // (2 + 2 * len(columnas(sensores)))


def conexiones(sensores: list[str], opciones: list[str]) -> list[tuple[str, str]]:
    """(módulo, puerto) de todo lo que se conecta, en el orden de los puertos."""
    lista = [(s, POR_ID[s].puerto) for s in dict.fromkeys("sonido" if x == "bandas" else x for x in sensores)] + list(SIEMPRE)
    if "mandos" in opciones:
        lista += [("potenciometro", "A1"), ("pulsador", "D2")]
    if "pantalla" in opciones:
        lista.append(("pantalla", "I2C"))
    return sorted(lista, key=lambda x: x[1])


def bibliotecas(sensores: list[str], opciones: list[str]) -> list[str]:
    return [b for b in [*(POR_ID[s].biblioteca for s in sensores), *(OPCIONES[o] for o in opciones)] if b]


# --- Memoria para el modelo ---------------------------------------------------------------

# Medida compilando siete modelos con el núcleo 1.6.0 de Arduino. Con todos los sensores y la pantalla, el programa sin
# modelo ocupa 86 KB de los 245 que hay para programas.
BYTES_ARBOL, BYTES_PREGUNTA = 28, 22.5
LIBRES, AVISO_BYTES, MAX_BYTES = 159_000, 60_000, 120_000


def bytes_estimados(arboles: int, preguntas: int, votos: int) -> int:
    """Memoria de programa de un árbol o un bosque. `votos`: números de las hojas distintas (hojas por clases)."""
    return round(BYTES_ARBOL * arboles + BYTES_PREGUNTA * preguntas + 4 * votos)


# --- Programa ----------------------------------------------------------------------------

def _vistas(sensores: list[str]) -> list[str]:
    """Las columnas que se ven en la pantalla: caben cinco."""
    todas = columnas(sensores)
    ejes = [c for c in todas if c in ("eje_x_media", "eje_y_media", "eje_z_media")]
    otras = [c for c in todas if c in ("ruido_media", "brillo_media", "ambiente_temp", "ambiente_humedad", "presion_aire",
                                      "bandas_fuerza", "bandas_medios", "bandas_agudos")]
    return ((ejes if len(ejes + otras) <= 5 else ejes and ["eje_total_media"]) + otras)[:5]


def codigo_sensores(sensores: list[str], opciones: list[str], clases: list[str], t) -> str:
    """`sensores.h`: lo único que cambia de un proyecto a otro."""
    nombres = columnas(sensores)
    escalas = [e for s in sensores for _, e in POR_ID[s].columnas]
    cabecera = ",".join(["clase", *nombres])
    vistas = _vistas(sensores)
    lineas = [f"// {etiqueta(t('kits.sensores_h'))}", "#pragma once", "#include <Arduino.h>", ""]
    lineas += [f"#define CON_{s.id.upper()} {int(s.id in sensores)}" for s in SENSORES]
    lineas += [f"#define CON_{o.upper()} {int(o in opciones)}" for o in OPCIONES]
    lineas += ["", f"const int N_CLASES = {len(clases)};",
               f"const char* const CLASES[N_CLASES] = {{{', '.join(json.dumps(c) for c in clases)}}};", "",
               f"const int N_COLUMNAS = {len(nombres)};",
               f"const char CABECERA[] = {json.dumps(cabecera)};",
               f"const int ESCALA[N_COLUMNAS] = {{{', '.join(map(str, escalas))}}};      // 100: dos decimales; 10: uno", "",
               f"const int N_VISTAS = {len(vistas)};",
               f"const int VISTAS[N_VISTAS] = {{{', '.join(str(nombres.index(v)) for v in vistas)}}};",
               f"const char* const NOMBRES_VISTAS[N_VISTAS] = {{{', '.join(json.dumps(v.removesuffix('_media').removeprefix('ambiente_')) for v in vistas)}}};", "",
               "// Si cambia, lo guardado en la placa es de otro programa.",
               f"const uint32_t HUELLA = 0x{zlib.crc32(json.dumps([cabecera, *clases]).encode()):08X};", ""]
    return "\n".join(lineas)


def medida(sensores: list[str]) -> dict[str, str]:
    """Los archivos que miden: los mismos al registrar las filas y con el modelo."""
    return {"medida.h": recurso("arduino/medida.h"), **({"tonos.h": recurso("comun/tonos.h")} if "bandas" in sensores else {})}


def programa(sensores: list[str], opciones: list[str], clases: list[str], t) -> dict[str, str]:
    """Los archivos del programa. Lo que se ve en la pantalla y los comentarios van en ASCII."""
    if not clases:
        raise ErrorReceta("microbit_sin_clases")
    pantalla = {f"t.{c}": json.dumps(etiqueta(t(f"kits.pantalla_{c}")))
                for c in ("clase", "averia", "falta", "grabando", "llena", "ajena", "listo")}
    cables = [f"//   {puerto:4} {etiqueta(t(f'kits.modulo.{m}'))}" for m, puerto in conexiones(sensores, opciones)]
    libs = bibliotecas(sensores, opciones)
    valores = pantalla | {
        "t.programa": etiqueta(t("kits.programa_ino")), "filas": str(FILAS_POR_GRABACION),
        "conexiones": "\n".join([f"// {etiqueta(t('kits.guia_conexiones'))}:", *cables]),
        "bibliotecas": f"// {etiqueta(t('kits.guia_bibliotecas'))}: {', '.join(libs) or '-'}"}
    return {"programa.ino": rellenar(recurso("arduino/programa.ino"), valores),
            "sensores.h": codigo_sensores(sensores, opciones, etiquetas(clases), t),
            **medida(sensores), **{n: recurso(f"arduino/{n}") for n in ("memoria.h", "pantalla.h")}}


def guia(sensores: list[str], opciones: list[str], clases: list[str], carpeta: str, idioma: str, t, titulo: str = "",
         pasos_propios: list[str] | None = None) -> str:
    """Hoja para imprimir: qué va en cada puerto, bibliotecas y pasos (los de registrar datos, si no se dan otros)."""
    def fila(modulo, puerto):
        return f"<tr><td>{html(puerto if puerto != 'I2C' else t('kits.puerto_i2c'))}</td><td>{html(t(f'kits.modulo.{modulo}'))}</td></tr>"
    datos = {"carpeta": carpeta, "n": str(filas_que_caben(sensores))}

    def texto(clave):
        x = t(f"kits.guia_{clave}")
        for c, v in datos.items():
            x = x.replace(f"{{{c}}}", v)
        return html(x)
    pasos = ["paso_montar", "paso_bibliotecas", "paso_subir", "paso_lector",
             "paso_grabar" if "mandos" in opciones else "paso_grabar_lector", "paso_lejos", "paso_guardar"]
    return rellenar(recurso("arduino/guia.html"), {
        "idioma": idioma, "titulo": html(titulo) or texto("titulo"), "conexiones": texto("conexiones"), "puerto": texto("puerto"),
        "modulo": texto("modulo"), "aviso": texto("aviso"), "bibliotecas": texto("bibliotecas"), "clases": texto("clases"),
        "pasos_titulo": texto("pasos"),
        "filas": "".join(fila(m, p) for m, p in conexiones(sensores, opciones)),
        "lista_bibliotecas": "".join(f"<li>{html(b)}</li>" for b in bibliotecas(sensores, opciones)) or "<li>–</li>",
        "lista_clases": "".join(f"<li>{html(c)}</li>" for c in etiquetas(clases)),
        "pasos": "".join(f"<li>{x}</li>" for x in (map(html, pasos_propios) if pasos_propios else map(texto, pasos)))})


def paquete(sensores: list[str], opciones: list[str], clases: list[str], idioma: str, t) -> bytes:
    """El .zip con el programa (en la carpeta que pide el IDE de Arduino), el lector y la hoja de conexiones."""
    carpeta = "datos_kit_arduino"
    archivos = {f"{carpeta}/{carpeta + '.ino' if n == 'programa.ino' else n}": x
                for n, x in programa(sensores, opciones, clases, t).items()}
    archivos["lector.html"] = lector(idioma, t)
    archivos["conexiones.html"] = guia(sensores, opciones, clases, carpeta, idioma, t)
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, x in archivos.items():
            z.writestr(n, x)
    return b.getvalue()
