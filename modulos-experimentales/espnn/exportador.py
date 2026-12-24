"""ESP-NN (experimental): redes de 8 bits en ESP32-S3, ESP32-S31 y ESP32-P4 con TensorFlow Lite Micro.

Lleva el mismo ``modelo_int8.tflite`` que el sketch de Arduino, pero en un proyecto de ESP-IDF con los
componentes oficiales de Espressif: esp-tflite-micro llama a ESP-NN, que hace las convoluciones con
las instrucciones vectoriales del chip. El programa es el común de ``comun_idf/``.
"""

from __future__ import annotations

import importlib.util
import struct
from pathlib import Path

from entrenamodelosml.exportadores.api import Base, ErrorExportacion

# Operaciones de TensorFlow Lite (código «builtin») -> método de MicroMutableOpResolver.
OPS = {
    0: "AddAdd", 1: "AddAveragePool2D", 3: "AddConv2D", 4: "AddDepthwiseConv2D", 6: "AddDequantize",
    9: "AddFullyConnected", 14: "AddLogistic", 17: "AddMaxPool2D", 18: "AddMul", 19: "AddRelu", 21: "AddRelu6",
    22: "AddReshape", 25: "AddSoftmax", 28: "AddTanh", 34: "AddPad", 39: "AddTranspose", 40: "AddMean",
    43: "AddSqueeze", 60: "AddPadV2", 74: "AddSum", 114: "AddQuantize",
}


def _comun():
    aqui = Path(__file__).resolve().parent
    carpeta = next(c for c in (aqui / "comun_idf", aqui.parent / "comun_idf") if c.is_dir())
    spec = importlib.util.spec_from_file_location("emml_proyecto_idf_espnn", carpeta / "proyecto.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ops_tflite(datos: bytes) -> list[int]:
    """Códigos de las operaciones que usa un .tflite (lectura mínima del FlatBuffer)."""
    def u32(o):
        return struct.unpack_from("<I", datos, o)[0]

    def campo(pos, i):
        vt = pos - struct.unpack_from("<i", datos, pos)[0]
        if 4 + 2 * i >= struct.unpack_from("<H", datos, vt)[0]:
            return None
        off = struct.unpack_from("<H", datos, vt + 4 + 2 * i)[0]
        return pos + off if off else None

    f = campo(u32(0), 1)
    if f is None:
        return []
    vec = f + u32(f)
    codigos = set()
    for k in range(u32(vec)):
        p = vec + 4 + 4 * k
        p += u32(p)
        antiguo, nuevo = campo(p, 0), campo(p, 3)
        codigos.add(max(struct.unpack_from("<b", datos, antiguo)[0] if antiguo else 0,
                        struct.unpack_from("<i", datos, nuevo)[0] if nuevo else 0))
    return sorted(codigos)


class Exportador(Base):
    def exportar(self, e):
        proyecto = _comun().Proyecto(e, "espnn")
        info = e.modelo.get("tflite")
        ruta = Path(e.carpeta_modelo) / info["archivo"] if info else None
        if ruta is None or not ruta.is_file():
            raise ErrorExportacion(e.t("error.no_admitido"))
        red = ruta.read_bytes()
        ops = ops_tflite(red)
        desconocidas = [o for o in ops if o not in OPS]
        if desconocidas:
            raise ErrorExportacion(e.t("error.operacion", ops=", ".join(map(str, desconocidas))))
        e.avance(1, 3, "empaquetando")
        filas = ",\n  ".join(", ".join(f"0x{b:02x}" for b in red[i:i + 20]) for i in range(0, len(red), 20))
        fuente = (f"// {proyecto.t('red.datos')}\n#include <cstdint>\n\n"
                  f"extern const uint8_t modelo_tflite[];\nalignas(16) const uint8_t modelo_tflite[] = {{\n  {filas}}};\n")
        salida = proyecto.escribir(
            rasgos=info["rasgos"], archivo_red="modelo_tflite.cc", kb=len(red) / 1024,
            fuentes={"main/modelo_tflite.cc": fuente, "modelo_int8.tflite": red},
            cabecera=[f"#define EMML_NUM_OPS {len(ops)}",
                      "#define EMML_OPS(r) do { " + " ".join(f"r.{OPS[o]}();" for o in ops) + " } while (0)",
                      f"#define EMML_ARENA_KB 1536   // {proyecto.t('cabecera.arena')}"],
            requiere=["esp-tflite-micro"], componentes=['espressif/esp-tflite-micro: "^1.3.4"'],
            leeme_red=e.t("leeme_red"))
        e.avance(2, 3, "empaquetando")
        return salida
