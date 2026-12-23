"""Placas: sketch de Arduino (C++) para ESP32-S3, ESP32-P4 y Arduino UNO R4.

El sketch lleva el modelo en ``modelo.h`` (tablas de C++ generadas aquí) y el motor en
``emml_nucleo.h`` + ``emml.h``; las redes int8 van con TensorFlow Lite para
microcontroladores (librería Chirale_TensorFlowLite). El servidor no compila: el LEEME.md
explica qué instalar y cómo configurar la placa para compilarlo en el ordenador del alumnado.
"""

from __future__ import annotations

import importlib.util
import math
import re
import struct
import zipfile
from pathlib import Path

import numpy as np

from entrenamodelosml.exportadores.api import CARPETA_MOTOR, Base, ErrorExportacion

FS = 16000

# Placa (opción) -> (nombre, FQBN para compilar, cámara, micrófono)
PLACAS = {
    "xiao_esp32s3": ("Seeed Studio XIAO ESP32S3 Sense", "esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app",
                     "xiao", "xiao"),
    "esp32s3_eye": ("ESP32-S3-EYE / Freenove ESP32-S3 WROOM CAM",
                    "esp32:esp32:esp32s3:PSRAM=opi,FlashSize=8M,PartitionScheme=huge_app,CDCOnBoot=cdc", "eye", "eye"),
    "esp32s3": ("ESP32-S3 (DevKitC u otra)", "esp32:esp32:esp32s3:PSRAM=opi,FlashSize=8M,PartitionScheme=huge_app",
                None, "inmp441_s3"),
    "esp32p4": ("ESP32-P4", "esp32:esp32:esp32p4:PSRAM=enabled,FlashSize=16M,PartitionScheme=app3M_fat9M_16MB",
                None, "inmp441_p4"),
    "minima": ("Arduino UNO R4 Minima", "arduino:renesas_uno:minima", None, None),
    "unor4wifi": ("Arduino UNO R4 WiFi", "arduino:renesas_uno:unor4wifi", None, None),
}

CAMARAS = {
    # pin_d0..d7 = Y2..Y9
    "xiao": dict(pwdn=-1, reset=-1, xclk=10, sccb_sda=40, sccb_scl=39, d7=48, d6=11, d5=12, d4=14, d3=16, d2=18,
                 d1=17, d0=15, vsync=38, href=47, pclk=13),
    "eye": dict(pwdn=-1, reset=-1, xclk=15, sccb_sda=4, sccb_scl=5, d7=16, d6=17, d5=18, d4=12, d3=10, d2=8,
                d1=9, d0=11, vsync=6, href=7, pclk=13),
}

MICROFONOS = {
    "xiao": "#define MIC_PDM 1\n#define MIC_RELOJ 42\n#define MIC_DATOS 41\n#define MIC_GANANCIA 4",
    "eye": "#define MIC_PDM 0\n#define MIC_BCLK 41\n#define MIC_WS 42\n#define MIC_DATOS 2\n#define MIC_GANANCIA 8",
    "inmp441_s3": "#define MIC_PDM 0\n#define MIC_BCLK 41  // SCK\n#define MIC_WS 42    // WS\n"
                  "#define MIC_DATOS 2   // SD\n#define MIC_GANANCIA 8",
    "inmp441_p4": "#define MIC_PDM 0\n#define MIC_BCLK 22  // SCK\n#define MIC_WS 21    // WS\n"
                  "#define MIC_DATOS 20  // SD\n#define MIC_GANANCIA 8",
}

# Ajustes del menú Herramientas de cada placa (claves «compilar.<clave>» de los textos).
AJUSTES = {
    "xiao_esp32s3": ["ajuste.placa_xiao", "ajuste.psram_opi", "ajuste.particion_huge"],
    "esp32s3_eye": ["ajuste.placa_s3", "ajuste.flash_8", "ajuste.psram_opi", "ajuste.particion_huge",
                    "ajuste.cdc"],
    "esp32s3": ["ajuste.placa_s3", "ajuste.flash_8_o_16", "ajuste.psram_opi_o_qspi", "ajuste.particion_huge"],
    "esp32p4": ["ajuste.placa_p4", "ajuste.variante_p4", "ajuste.flash_16", "ajuste.psram_p4",
                "ajuste.particion_p4"],
    "minima": ["ajuste.placa_minima"],
    "unor4wifi": ["ajuste.placa_wifi"],
}

# Operaciones de TensorFlow Lite (código «builtin») -> método de MicroMutableOpResolver.
OPS_TFLITE = {
    0: "AddAdd", 1: "AddAveragePool2D", 2: "AddConcatenation", 3: "AddConv2D", 4: "AddDepthwiseConv2D",
    6: "AddDequantize", 9: "AddFullyConnected", 14: "AddLogistic", 17: "AddMaxPool2D", 18: "AddMul",
    19: "AddRelu", 21: "AddRelu6", 22: "AddReshape", 25: "AddSoftmax", 28: "AddTanh", 34: "AddPad",
    39: "AddTranspose", 40: "AddMean", 41: "AddSub", 43: "AddSqueeze", 45: "AddStridedSlice", 55: "AddMaximum",
    57: "AddMinimum", 60: "AddPadV2", 70: "AddExpandDims", 74: "AddSum", 114: "AddQuantize", 117: "AddHardSwish",
}

LIMITE_UNO_R4 = 180 * 1024        # bytes de tablas que caben con holgura en los 256 KB de flash
LIMITE_ESP32 = 2_500_000          # bytes de tablas (la partición de la aplicación es de 3 MB)
LIMITE_RAM_RED = 400_000          # floats de memoria de trabajo de la red sin TensorFlow Lite


def _motor_py():
    """motor.py de referencia (para el banco mel y las formas de la red)."""
    spec = importlib.util.spec_from_file_location("emml_motor_ref", CARPETA_MOTOR / "motor.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --- Escritura de C++ ----------------------------------------------------------------------

def _cargar_a_medida():
    spec = importlib.util.spec_from_file_location("emml_arduino_a_medida", Path(__file__).with_name("a_medida.py"))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


a_medida = _cargar_a_medida()


def _cadena_c(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _num(v: float) -> str:
    v = float(np.float32(v))
    if math.isinf(v):
        return "INFINITY" if v > 0 else "-INFINITY"
    s = repr(v)
    return s + ("f" if ("." in s or "e" in s) else ".0f")


def _lista(valores, fmt, por_linea=12) -> str:
    valores = list(valores)
    if not valores:
        valores = [0]
    filas = [", ".join(fmt(v) for v in valores[i:i + por_linea]) for i in range(0, len(valores), por_linea)]
    return "{\n  " + ",\n  ".join(filas) + "\n}"


class Generador:
    """Escribe modelo.h: macros de configuración, tablas y, si hace falta, la función red()."""

    def __init__(self):
        self.macros: list[str] = []
        self.tablas: list[str] = []
        self.codigo: list[str] = []
        self.bytes = 0

    def macro(self, nombre: str, valor) -> None:
        if isinstance(valor, bool):
            valor = int(valor)
        elif isinstance(valor, float):
            valor = _num(valor)
        self.macros.append(f"#define {nombre} {valor}")

    def floats(self, nombre: str, valores) -> None:
        a = np.asarray(valores, dtype=np.float32).ravel()
        self.bytes += 4 * a.size
        self.tablas.append(f"static const float {nombre}[{max(a.size, 1)}] = {_lista(a, _num, 8)};")

    def enteros(self, nombre: str, valores, tipo: str = "int32_t") -> None:
        a = np.asarray(valores, dtype=np.int64).ravel()
        self.bytes += {"int16_t": 2, "uint16_t": 2, "int32_t": 4, "uint32_t": 4}[tipo] * a.size
        self.tablas.append(f"static const {tipo} {nombre}[{max(a.size, 1)}] = {_lista(a, str, 16)};")

    def palabras(self, palabras: list[str], indices: list[int]) -> None:
        """Vocabulario ordenado (para buscar con búsqueda binaria) y su número en el modelo."""
        orden = sorted(range(len(palabras)), key=lambda i: palabras[i].encode())
        desde, pos, trozos = [], 0, []
        for i in orden:
            p = palabras[i].encode("ascii", "replace").decode()
            desde.append(pos)
            pos += len(p) + 1
            trozos.append(_cadena_c(p + "\0").replace("\x00", "\\0"))
        self.bytes += pos
        filas = ["  " + " ".join(trozos[i:i + 8]) for i in range(0, len(trozos), 8)] or ['  ""']
        self.tablas.append("static const char EMML_PALABRAS[] =\n" + "\n".join(filas) + ";")
        self.enteros("EMML_DESDE", desde, "uint32_t")
        self.enteros("EMML_INDICE", [indices[i] for i in orden])
        self.macro("EMML_VOCABULARIO", len(palabras))
        self.macro("EMML_LARGO_PALABRA", max([len(p) for p in palabras] + [1]))

    def texto(self, cabecera: str) -> str:
        return "\n".join([cabecera, "#pragma once", "#include \"emml_nucleo.h\"", "", *self.macros, "",
                          *self.tablas, "", *self.codigo, ""])


def _tabla(motor, d):
    return motor.tabla(d)


# --- TensorFlow Lite -----------------------------------------------------------------------

def ops_tflite(datos: bytes) -> list[int]:
    """Códigos de las operaciones que usa un .tflite (lectura mínima del FlatBuffer)."""
    def u32(o):
        return struct.unpack_from("<I", datos, o)[0]

    def tabla(pos):
        vt = pos - struct.unpack_from("<i", datos, pos)[0]
        largo = struct.unpack_from("<H", datos, vt)[0]

        def campo(i):
            if 4 + 2 * i >= largo:
                return None
            off = struct.unpack_from("<H", datos, vt + 4 + 2 * i)[0]
            return pos + off if off else None
        return campo

    modelo = tabla(u32(0))
    f = modelo(1)
    if f is None:
        return []
    vec = f + u32(f)
    codigos = []
    for k in range(u32(vec)):
        p = vec + 4 + 4 * k
        c = tabla(p + u32(p))
        antiguo = struct.unpack_from("<b", datos, c(0))[0] if c(0) else 0
        nuevo = struct.unpack_from("<i", datos, c(3))[0] if c(3) else 0
        codigos.append(max(antiguo, nuevo))
    return sorted(set(codigos))


# --- Exportador ----------------------------------------------------------------------------

class Exportador(Base):
    def exportar(self, e):
        t, m = e.t, e.modelo
        tipo = m["tipo"]
        placa = {"esp32s3": e.opciones.get("placa_s3", "xiao_esp32s3"), "esp32p4": "esp32p4",
                 "unor4": e.opciones.get("placa_r4", "minima")}[e.destino]
        placa_nombre, fqbn, camara, microfono = PLACAS[placa]
        entrada = e.opciones.get("entrada", "serie")
        if entrada == "camara" and (tipo != "imagen" or not camara):
            raise ErrorExportacion(t("error.sin_camara", placa=placa_nombre))
        if entrada == "microfono" and (tipo != "audio" or not microfono):
            raise ErrorExportacion(t("error.sin_microfono", placa=placa_nombre))
        if entrada == "sensores" and tipo != "numeros":
            raise ErrorExportacion(t("error.no_admitido"))

        g = self.modelo_h(e, m, placa)
        limite = LIMITE_UNO_R4 if e.destino == "unor4" else LIMITE_ESP32
        if g.bytes > limite:
            raise ErrorExportacion(t("error.no_cabe", placa=placa_nombre, kb=round(g.bytes / 1024),
                                     limite=round(limite / 1024)))
        g.macro("EMML_ENTRADA_SERIE", entrada == "serie")
        g.macro("EMML_ENTRADA_CAMARA", entrada == "camara")
        g.macro("EMML_ENTRADA_MICROFONO", entrada == "microfono")
        g.macro("EMML_ENTRADA_SENSORES", entrada == "sensores")
        e.avance(1, 4, "empaquetando")

        nombre = e.nombre_archivo
        variables = {"proyecto": e.nombre, "placa": placa_nombre, "nombre": nombre, "fqbn": fqbn,
                     "clases": ", ".join(m["clases"]),
                     "columnas": ", ".join((m["rasgos"].get("columnas") or []))}
        archivos = {
            "modelo.h": g.texto("// " + t("modelo_h", **variables)),
            "emml.h": self.recurso("emml.h").read_text(encoding="utf-8"),
            "emml_nucleo.h": self.recurso("emml_nucleo.h").read_text(encoding="utf-8"),
        }
        includes = []
        if "EMML_TFLITE 1" in "\n".join(g.macros):
            archivos["emml_tflite.h"] = self.recurso("emml_tflite.h").read_text(encoding="utf-8")
        if entrada == "camara":
            pines = "\n".join(f"  c.pin_{k} = {v};" for k, v in CAMARAS[camara].items())
            archivos["camara.h"] = self._plantilla("camara.h", t, {"pines": pines, "placa_nombre": placa_nombre})
            includes.append('#include "camara.h"')
        if entrada == "microfono":
            archivos["microfono.h"] = self._plantilla("microfono.h", t, {"pines": MICROFONOS[microfono],
                                                                         "placa_nombre": placa_nombre})
            includes.append('#include "microfono.h"')
        if entrada == "sensores":
            archivos["sensores.h"] = self._plantilla("sensores.h", t, {
                "columnas": "\n".join(f"//   valores[{i}] = {c}" for i, c in enumerate(m["rasgos"]["columnas"])),
                "n": str(m["rasgos"]["dimension"])})
            includes.append('#include "sensores.h"')
        archivos[f"{nombre}.ino"] = self._sketch(e, m, tipo, entrada, placa, includes, variables)

        carpeta = e.salida / f"{nombre}_{e.destino}"
        sketch = carpeta / nombre
        sketch.mkdir(parents=True)
        for n, contenido in archivos.items():
            (sketch / n).write_text(contenido, encoding="utf-8")
        (carpeta / "enviar.py").write_text(self._enviar(m, t), encoding="utf-8")
        e.avance(2, 4, "empaquetando")

        leeme = t("leeme", **variables) + "\n\n" + self._como_compilar(e, m, placa, entrada, variables) + \
            "\n\n" + t(f"leeme_{tipo}", **variables) + "\n\n" + t(f"leeme_entrada_{entrada}", **variables)
        (carpeta / "LEEME.md").write_text(leeme + "\n\n" + e.resumen() + "\n", encoding="utf-8")
        e.avance(3, 4, "empaquetando")

        ruta = e.salida / f"{nombre}_{e.destino}.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(carpeta.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(e.salida).as_posix())
        return ruta

    # --- modelo.h ------------------------------------------------------------------------

    def modelo_h(self, e, m, placa) -> Generador:
        motor = _motor_py()
        g = Generador()
        tipo = m["tipo"]
        clases = m["clases"]
        g.macro("EMML_CLASES", len(clases))
        for t_ in ("texto", "imagen", "audio", "numeros"):
            g.macro(f"EMML_TIPO_{t_.upper()}", tipo == t_)
        g.tablas.append("static const char* const EMML_NOMBRES[EMML_CLASES] = {"
                        + ", ".join(_cadena_c(c) for c in clases) + "};")

        tflite = None
        if m.get("tflite") and e.destino != "unor4":
            ruta = Path(e.carpeta_modelo) / m["tflite"]["archivo"]
            if ruta.is_file():
                tflite = ruta.read_bytes()
        rasgos = dict(m["tflite"]["rasgos"]) if tflite else dict(m["rasgos"])
        tr = rasgos["tipo"]
        for nombre in ("bolsa", "secuencia", "imagen", "log_mel", "mfcc", "vector"):
            g.macro(f"EMML_RASGOS_{nombre.upper().replace('_', '')}", tr == nombre)
        if tr not in ("bolsa", "secuencia", "imagen", "log_mel", "mfcc", "vector"):
            raise ErrorExportacion(e.t("error.no_admitido"))
        g.macro("EMML_TFLITE", tflite is not None)

        n_rasgos = None
        if tr == "bolsa":
            if m["cabeza"]["tipo"] != "lineal" or m.get("red"):
                raise ErrorExportacion(e.t("error.no_admitido"))
            voc = list(rasgos["vocabulario"])
            if not voc:
                raise ErrorExportacion(e.t("error.no_admitido"))
            g.palabras(voc, list(range(len(voc))))
            g.macro("EMML_MAX_PALABRAS", 128)
            idf = _tabla(motor, rasgos.get("idf"))
            g.macro("EMML_IDF", idf is not None)
            if idf is not None:
                g.floats("EMML_IDF_VALORES", idf)
            g.macro("EMML_NORMA_L2", bool(rasgos.get("norma_l2")))
            c = m["cabeza"]
            g.floats("EMML_LIN_W", _tabla(motor, c["w"]))
            g.floats("EMML_LIN_B", _tabla(motor, c["b"]))
            return g
        if tr == "secuencia":
            voc = rasgos["vocabulario"]
            palabras = list(voc.keys())
            g.palabras(palabras, [int(voc[p]) for p in palabras])
            g.macro("EMML_LARGO", int(rasgos["largo"]))
            g.macro("EMML_DESCONOCIDA", int(rasgos["desconocida"]))
            g.macro("EMML_RELLENO", int(rasgos["relleno"]))
            n_rasgos = int(rasgos["largo"])
        elif tr == "imagen":
            canales = 1 if rasgos["gris"] else 3
            g.macro("EMML_LADO", int(rasgos["lado"]))
            g.macro("EMML_CANALES", canales)
            g.macro("EMML_ESCALA", float(rasgos["escala"]))
            g.macro("EMML_DESPLAZAMIENTO", float(rasgos["desplazamiento"]))
            n_rasgos = int(rasgos["lado"]) ** 2 * canales
        elif tr == "vector":
            n_rasgos = int(rasgos["dimension"])
            g.floats("EMML_VEC_MEDIA", _tabla(motor, rasgos["media"]))
            g.floats("EMML_VEC_ESCALA", _tabla(motor, rasgos["escala"]))
            g.tablas.append(f"static const char* const EMML_COLUMNAS[{n_rasgos}] = {{"
                            + ", ".join(_cadena_c(c) for c in rasgos["columnas"]) + "};")
        else:
            n_rasgos = self._audio(g, motor, rasgos)
        g.macro("EMML_RASGOS", n_rasgos)

        if tflite is not None:
            ops = ops_tflite(tflite)
            desconocidas = [o for o in ops if o not in OPS_TFLITE]
            if desconocidas:
                raise ErrorExportacion(e.t("error.operacion_tflite", ops=", ".join(map(str, desconocidas))))
            g.macro("EMML_TFLITE_NUM_OPS", len(ops))
            g.macro("EMML_TFLITE_OPS(r)", " ".join(f"r.{OPS_TFLITE[o]}();" for o in ops))
            g.macro("EMML_ARENA_KB", 1536 if tipo == "imagen" else 512)
            g.bytes += len(tflite)
            g.tablas.append(f"alignas(16) static const unsigned char EMML_TFLITE_DATOS[{len(tflite)}] = "
                            + _lista(tflite, lambda b: f"0x{b:02x}", 20) + ";")
            return g

        if e.opciones.get("generador", "medida") == "medida" and a_medida.admite(m):
            a_medida.AMedida(g, motor, m, _num).escribir()
            return g
        g.macro("EMML_A_MEDIDA", 0)
        salida = n_rasgos
        if m.get("red"):
            salida = self._red(g, motor, m["red"], e.t)
        g.macro("EMML_RED", bool(m.get("red")))
        c = m["cabeza"]
        for nombre in ("ninguna", "lineal", "bosque", "svm", "knn"):
            g.macro(f"EMML_CABEZA_{nombre.upper()}", c["tipo"] == nombre)
        if c["tipo"] == "lineal":
            w = _tabla(motor, c["w"])
            g.macro("EMML_LIN_ENTRADA", w.shape[0])
            g.floats("EMML_LIN_W", w)
            g.floats("EMML_LIN_B", _tabla(motor, c["b"]))
        elif c["tipo"] == "bosque":
            self._bosque(g, motor, c, e.t)
        elif c["tipo"] == "svm":
            self._svm(g, motor, c)
        elif c["tipo"] == "knn" and c.get("metrica") == "euclidea":
            memoria = _tabla(motor, c["memoria"])
            g.macro("EMML_KNN_K", min(int(c["k"]), memoria.shape[0]))
            g.macro("EMML_KNN_N", memoria.shape[0])
            g.floats("EMML_KNN_MEMORIA", memoria)
            g.enteros("EMML_KNN_ETIQUETAS", _tabla(motor, c["etiquetas"]), "uint16_t")
        elif c["tipo"] != "ninguna":
            raise ErrorExportacion(e.t("error.no_admitido"))
        if c["tipo"] == "ninguna" and salida != len(clases):
            raise ErrorExportacion(e.t("error.no_admitido"))
        return g

    def _audio(self, g: Generador, motor, r: dict) -> int:
        ventana, salto, fft, bandas = int(r["ventana"]), int(r["salto"]), int(r["fft"]), int(r["bandas"])
        tramas = 1 + (FS - ventana) // salto
        for k, v in (("VENTANA", ventana), ("SALTO", salto), ("FFT", fft), ("BANDAS", bandas), ("TRAMAS", tramas)):
            g.macro(f"EMML_MEL_{k}", v)
        g.macro("EMML_MEL_EPS", float(r["eps"]))
        hann = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(ventana) / ventana)).astype(np.float32)
        g.floats("EMML_MEL_HANN", hann)
        k = np.arange(fft // 2)
        g.floats("EMML_MEL_COS", np.cos(2 * np.pi * k / fft))
        g.floats("EMML_MEL_SIN", -np.sin(2 * np.pi * k / fft))
        banco = motor._banco_mel(bandas, fft, r["fmin"], r["fmax"])
        inicio, largo, pesos = [], [], []
        for fila in banco:
            nz = np.nonzero(fila)[0]
            a, b = (int(nz[0]), int(nz[-1]) + 1) if len(nz) else (0, 0)
            inicio.append(a)
            largo.append(b - a)
            pesos.extend(fila[a:b])
        g.enteros("EMML_MEL_INICIO", inicio, "uint16_t")
        g.enteros("EMML_MEL_LARGO", largo, "uint16_t")
        g.floats("EMML_MEL_PESOS", pesos)
        if r["tipo"] == "log_mel":
            g.macro("EMML_MEL_NORMALIZAR", "media" in r)
            if "media" in r:
                g.macro("EMML_MEL_MEDIA", float(r["media"]))
                g.macro("EMML_MEL_DESVIACION", float(r["desviacion"]))
            return tramas * bandas
        coef, segmentos = int(r["coeficientes"]), int(r["segmentos"])
        kk = np.arange(coef)[:, None]
        dct = np.cos(np.pi / bandas * (np.arange(bandas) + 0.5) * kk) * np.sqrt(2.0 / bandas)
        dct[0] /= np.sqrt(2.0)
        g.macro("EMML_MFCC_COEF", coef)
        g.macro("EMML_MFCC_SEGMENTOS", segmentos)
        g.floats("EMML_MFCC_DCT", dct.astype(np.float32))
        return coef * (2 + segmentos)

    def _red(self, g: Generador, motor, red: dict, t) -> int:
        """Genera `static void red(const float* x, float* salida)` con las capas en orden."""
        r = motor.Red(red)
        valores = [np.zeros(r.entrada, dtype=np.float32)]
        formas = [tuple(r.entrada)]
        for n in r.nodos:      # formas de cada nodo, ejecutando la red con ceros
            xs = [valores[i] for i in n["x"]]
            sub = motor.Red.__new__(motor.Red)
            sub.entrada = list(xs[0].shape)
            sub.nodos = [dict(n, x=[0] + ([1] if len(n["x"]) > 1 else []))]
            if len(n["x"]) > 1:
                y = xs[0] + xs[1]
            else:
                y = sub(xs[0])
            valores.append(np.asarray(y, dtype=np.float32))
            formas.append(tuple(y.shape))
        total = sum(int(np.prod(f)) for f in formas[1:])
        if total > LIMITE_RAM_RED:
            raise ErrorExportacion(t("error.red_grande"))
        acts = {None: None, "lineal": None, "relu": "RELU", "relu6": "RELU6", "sigmoide": "SIGMOIDE",
                "tanh": "TANH", "softmax": "SOFTMAX"}
        cuerpo = []
        nombres = ["x"]
        for k, n in enumerate(r.nodos, start=1):
            op = n["op"]
            fx = formas[n["x"][0]]
            fy = formas[k]
            entrada = nombres[n["x"][0]]
            b = f"b{k}"
            ny = int(np.prod(fy))
            filas_y = int(np.prod(fy[:-1])) if len(fy) > 1 else 1
            cuerpo.append(f"  static float {b}[{max(ny, 1)}];")
            w = f"EMML_R{k}_W"
            if op in ("conv", "dwconv"):
                H, W_, C = fx
                Ho, Wo, Co = fy
                kh, kw = n["w"].shape[:2]
                g.floats(w, n["w"])
                bias = "nullptr"
                if n.get("b") is not None:
                    g.floats(f"EMML_R{k}_B", n["b"])
                    bias = f"EMML_R{k}_B"
                pt, _, pl, _ = n["relleno"]
                sh, sw = n["paso"]
                cuerpo.append(f"  conv({entrada}, {H}, {W_}, {C}, {w}, {bias}, {kh}, {kw}, {Co}, {sh}, {sw}, {pt}, {pl}, "
                              f"{'true' if op == 'dwconv' else 'false'}, {b}, {Ho}, {Wo});")
            elif op == "maxpool":
                H, W_, C = fx
                Ho, Wo, _ = fy
                pt, _, pl, _ = n["relleno"]
                cuerpo.append(f"  maxpool({entrada}, {H}, {W_}, {C}, {n['tam'][0]}, {n['tam'][1]}, {n['paso'][0]}, "
                              f"{n['paso'][1]}, {pt}, {pl}, {b}, {Ho}, {Wo});")
            elif op == "relleno":
                H, W_, C = fx
                Ho, Wo, _ = fy
                pt, _, pl, _ = n["relleno"]
                cuerpo.append(f"  relleno({entrada}, {H}, {W_}, {C}, {pt}, {pl}, {b}, {Ho}, {Wo});")
            elif op == "densa":
                g.floats(w, n["w"])
                bias = "nullptr"
                if n.get("b") is not None:
                    g.floats(f"EMML_R{k}_B", n["b"])
                    bias = f"EMML_R{k}_B"
                cuerpo.append(f"  densa({entrada}, {filas_y}, {fx[-1]}, {w}, {bias}, {fy[-1]}, {b});")
            elif op == "media":
                cuerpo.append(f"  media({entrada}, {int(np.prod(fx[:-1]))}, {fx[-1]}, {b});")
            elif op == "suma":
                cuerpo.append(f"  suma({entrada}, {nombres[n['x'][1]]}, {ny}, {b});")
            elif op == "afin":
                a, c = np.asarray(n["a"], np.float32).ravel(), np.asarray(n["c"], np.float32).ravel()
                if a.size != fx[-1] or c.size != fx[-1]:
                    raise ErrorExportacion(t("error.no_admitido"))
                g.floats(f"EMML_R{k}_A", a)
                g.floats(f"EMML_R{k}_C", c)
                cuerpo.append(f"  afin({entrada}, {filas_y}, {fy[-1]}, EMML_R{k}_A, EMML_R{k}_C, {b});")
            elif op == "embedding":
                g.floats(w, n["w"])
                cuerpo.append(f"  embedding({entrada}, {int(np.prod(fx))}, {w}, {n['w'].shape[0]}, {n['w'].shape[1]}, {b});")
            elif op in ("forma", "act"):
                cuerpo.append(f"  memcpy({b}, {entrada}, sizeof(float) * {ny});")
            else:
                raise ErrorExportacion(t("error.no_admitido"))
            act = acts.get(n.get("act"), "x")
            if act == "x":
                raise ErrorExportacion(t("error.no_admitido"))
            if act:
                canales = fy[-1] if len(fy) else 1
                cuerpo.append(f"  activar({b}, {filas_y}, {canales}, {act});")
            nombres.append(b)
        ny = int(np.prod(formas[-1]))
        cuerpo.append(f"  memcpy(salida, {nombres[-1]}, sizeof(float) * {ny});")
        g.macro("EMML_RED_SALIDA", ny)
        g.codigo += ["namespace emml {", "static void red(const float* x, float* salida) {", *cuerpo, "}",
                     "}  // namespace emml"]
        return ny

    def _bosque(self, g: Generador, motor, c: dict, t) -> None:
        izq, der, rasgo, umbral, valor, desde = [], [], [], [], [], []
        for a in c["arboles"]:
            a = {k: _tabla(motor, v) for k, v in a.items()}
            if len(a["izq"]) > 32767:
                raise ErrorExportacion(t("error.red_grande"))
            desde.append(len(izq))
            izq += a["izq"].tolist()
            der += a["der"].tolist()
            rasgo += a["rasgo"].tolist()
            umbral += a["umbral"].tolist()
            valor.append(np.asarray(a["valor"], np.float32).reshape(len(a["izq"]), -1))
        cv = c["clases_vistas"]
        vistas = [int(v) for v in (_tabla(motor, cv) if isinstance(cv, dict) else np.asarray(cv)).ravel()]
        g.macro("EMML_BOS_ARBOLES", len(c["arboles"]))
        g.macro("EMML_BOS_COLUMNAS", len(vistas))
        g.enteros("EMML_VISTAS", vistas)
        g.enteros("EMML_BOS_DESDE", desde)
        g.enteros("EMML_BOS_IZQ", izq, "int16_t")
        g.enteros("EMML_BOS_DER", der, "int16_t")
        g.enteros("EMML_BOS_RASGO", rasgo, "int16_t")
        g.floats("EMML_BOS_UMBRAL", umbral)
        g.floats("EMML_BOS_VALOR", np.concatenate(valor))

    def _svm(self, g: Generador, motor, c: dict) -> None:
        def valores(v):
            return _tabla(motor, v) if isinstance(v, dict) else np.asarray(v)
        n_vec = [int(v) for v in valores(c["n_vectores"]).ravel()]
        vistas = [int(v) for v in valores(c["clases_vistas"]).ravel()]
        g.macro("EMML_SVM_COLUMNAS", len(n_vec))
        g.macro("EMML_SVM_VECTORES", sum(n_vec))
        g.macro("EMML_SVM_GAMMA", repr(float(c["gamma"])))
        g.enteros("EMML_VISTAS", vistas)
        g.enteros("EMML_SVM_DESDE", np.concatenate([[0], np.cumsum(n_vec)]))
        for k, nombre in (("media", "MEDIA"), ("escala", "ESCALA"), ("vectores", "SV"), ("coef", "COEF"),
                          ("sesgo", "SESGO"), ("prob_a", "PROB_A"), ("prob_b", "PROB_B")):
            g.floats(f"EMML_SVM_{nombre}", _tabla(motor, c[k]) if isinstance(c[k], dict) else c[k])

    # --- sketch, enviar.py y compilación ---------------------------------------------------

    def _sketch(self, e, m, tipo, entrada, placa, includes, variables) -> str:
        t = e.t
        requisitos = [t("requisito.placa", placa=PLACAS[placa][0])]
        if e.destino != "unor4":
            requisitos.append(t("requisito.nucleo_esp32"))
            requisitos.append(t("requisito.psram_p4" if placa == "esp32p4" else "requisito.psram_s3"))
        else:
            requisitos.append(t("requisito.nucleo_r4"))
        if m.get("tflite") and e.destino != "unor4":
            requisitos.append(t("requisito.tflite"))
        requisitos = "\n".join("// - " + r for r in requisitos)
        como = "\n".join("// " + linea for linea in t(f"sketch.como_{tipo}_{entrada}", **variables).splitlines())
        listo = t(f"sketch.listo_{tipo}_{entrada}", **variables)
        vars_ = dict(variables, requisitos=requisitos, como_funciona=como, includes="\n".join(includes),
                     lista_clases=", ".join(f"{i} = {c}" for i, c in enumerate(m["clases"])),
                     mensaje_listo=_cadena_c(listo)[1:-1], proyecto_c=_cadena_c(e.nombre)[1:-1])
        return self._plantilla("sketch.ino", t, vars_)

    def _enviar(self, m, t) -> str:
        r = (m.get("tflite") or {}).get("rasgos") or m["rasgos"]
        vars_ = {"tipo": m["tipo"], "lado": r.get("lado", 0), "gris": bool(r.get("gris", False)),
                 "clases": repr(list(m["clases"]))}
        return self._plantilla("enviar.py", t, vars_, c=False)

    def _como_compilar(self, e, m, placa, entrada, variables) -> str:
        """Sección del LEEME.md: programas, paquete de placas, librerías y ajustes de la placa para
        compilar en el ordenador del alumnado, más los problemas habituales."""
        t = e.t
        esp32 = e.destino != "unor4"
        tflite = bool(m.get("tflite")) and esp32
        lineas = [f"## {t('compilar.titulo')}", "", t("compilar.intro"), "",
                  f"### {t('compilar.programas')}", "", "- " + t("compilar.ide")]
        lineas += ["", f"### {t('compilar.paquete')}", ""]
        lineas.append("- " + t("compilar.paquete_esp32" if esp32 else "compilar.paquete_r4"))
        lineas += ["", f"### {t('compilar.librerias')}", ""]
        librerias = []
        if tflite:
            librerias.append(t("compilar.lib_tflite"))
        if entrada == "microfono":
            librerias.append(t("compilar.lib_i2s"))
        if entrada == "camara":
            librerias.append(t("compilar.lib_camara"))
        lineas += ["- " + x for x in librerias] if librerias else [t("compilar.sin_librerias")]
        lineas += ["", f"### {t('compilar.ajustes')}", "", t("compilar.ajustes_intro"), "",
                   f"| {t('compilar.ajuste')} | {t('compilar.valor')} |", "|---|---|"]
        for clave in AJUSTES[placa]:
            ajuste, valor = t(f"compilar.{clave}").split(" = ", 1)
            lineas.append(f"| {ajuste} | {valor} |")
        lineas += ["", f"### {t('compilar.cli')}", "", "```sh"]
        if esp32:
            url = "https://espressif.github.io/arduino-esp32/package_esp32_index.json"
            lineas += [f"arduino-cli core update-index --additional-urls {url}",
                       f"arduino-cli core install esp32:esp32 --additional-urls {url}"]
        else:
            lineas += ["arduino-cli core update-index", "arduino-cli core install arduino:renesas_uno"]
        if tflite:
            lineas.append("arduino-cli lib install Chirale_TensorFlowLite")
        lineas += [f"arduino-cli compile --fqbn {variables['fqbn']} {variables['nombre']}",
                   f"arduino-cli upload -p PUERTO --fqbn {variables['fqbn']} {variables['nombre']}", "```",
                   "", f"### {t('compilar.problemas')}", ""]
        problemas = ["carpeta", "particion" if esp32 else "memoria_r4"]
        if esp32:
            problemas += ["psram", "puerto_esp32", "monitor_esp32"]
        else:
            problemas += ["puerto_r4"]
        if placa == "esp32p4":
            problemas.append("variante_p4")
        if tflite:
            problemas.append("tarda")
        problemas.append("versiones")
        lineas += ["- " + t(f"compilar.problema.{x}") for x in problemas]
        return "\n".join(lineas)

    def _plantilla(self, archivo: str, t, variables: dict, c: bool = True) -> str:
        """«{{clave}}» -> texto traducido (escapado si está dentro de una cadena de C);
        «{{=var}}» -> variable."""
        s = self.recurso(archivo).read_text(encoding="utf-8")
        s = re.sub(r"\{\{=(\w+)\}\}", lambda x: str(variables[x.group(1)]), s)
        salida = []
        for linea in s.split("\n"):
            def sustituir(x, linea=linea):
                texto = t(x.group(1), **{k: v for k, v in variables.items() if isinstance(v, str)})
                antes = linea[:x.start()].replace('\\"', "")
                if antes.count('"') % 2 == 1:
                    return _cadena_c(texto)[1:-1] if c else texto.replace("\\", "\\\\").replace('"', '\\"')
                return texto.replace("\n", " ")
            salida.append(re.sub(r"\{\{([\w.]+)\}\}", sustituir, linea))
        return "\n".join(salida)
