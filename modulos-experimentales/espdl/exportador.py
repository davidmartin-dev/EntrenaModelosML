"""ESP-DL (experimental): redes de imagen y de sonido en ESP32-S3, ESP32-S31 y ESP32-P4 con ESP-DL.

Descarga un proyecto de ESP-IDF (no de Arduino: ESP-DL 3 solo funciona con ESP-IDF 5.4 o posterior, y
el ESP32-S31 necesita 6.1) con la red cuantizada en el formato .espdl. El programa es el común de
``comun_idf/``: puerto serie, cámara o micrófono en continuo.

La cuantización la hace esp-ppq (necesita PyTorch) en un proceso aparte, con ``cuantizar.py``:
la red de la plataforma se pasa a ONNX, se comprueba con onnxruntime que da lo mismo y se calibra
con los ejemplos que guardó el algoritmo al entrenar (``calibracion.npz``). El resultado se guarda
en la carpeta del modelo, así que la segunda descarga es inmediata.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

from entrenamodelosml.exportadores.api import CARPETA_MOTOR, Base, ErrorExportacion

TIEMPO_MAXIMO = 1800                                                # segundos para cuantizar


def _comun():
    aqui = Path(__file__).resolve().parent
    carpeta = next(c for c in (aqui / "comun_idf", aqui.parent / "comun_idf") if c.is_dir())
    spec = importlib.util.spec_from_file_location("emml_proyecto_idf_espdl", carpeta / "proyecto.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CMAKE_ANTES = """idf_build_get_property(component_targets __COMPONENT_TARGETS)
if("___idf_espressif__esp-dl" IN_LIST component_targets)
    idf_component_get_property(espdl_dir espressif__esp-dl COMPONENT_DIR)
elseif("___idf_esp-dl" IN_LIST component_targets)
    idf_component_get_property(espdl_dir esp-dl COMPONENT_DIR)
endif()
set(cmake_dir ${espdl_dir}/fbs_loader/cmake)
include(${cmake_dir}/utilities.cmake)

"""


class Exportador(Base):
    def exportar(self, e):
        m = e.modelo
        if not m.get("red") or m["cabeza"]["tipo"] != "ninguna":
            raise ErrorExportacion(e.t("error.no_admitido"))
        proyecto = _comun().Proyecto(e, "espdl")
        bits = int(e.opciones.get("bits", "8"))
        e.avance(1, 4, "empaquetando")
        cuantizado = self._cuantizar(e, proyecto.objetivo, bits)
        informe = json.loads((cuantizado / "informe.json").read_text(encoding="utf-8"))
        e.avance(2, 4, "empaquetando")
        leeme = e.t("leeme_cuantizacion", bits=bits, imagenes=informe["imagenes"],
                    coinciden=f"{informe['coinciden'] * 100:.0f}")
        if informe.get("mixto"):
            leeme += " " + e.t("leeme_mixto")
        ruta = proyecto.escribir(
            rasgos=m["rasgos"], archivo_red="modelo/modelo.espdl", kb=informe["bytes"] / 1024,
            fuentes={"main/modelo/modelo.espdl": (cuantizado / "modelo.espdl").read_bytes(),
                     "modelo.onnx": (cuantizado / "modelo.onnx").read_bytes()},
            cabecera=[f"#define EMML_SOFTMAX_EN_PLACA {0 if informe.get('softmax') else 1}"],
            requiere=["esp-dl"], componentes=['espressif/esp-dl: "^3.1.0"'], cmake_antes=CMAKE_ANTES,
            cmake_modelo="target_add_aligned_binary_data(${COMPONENT_LIB} modelo/modelo.espdl BINARY)", leeme_red=leeme)
        e.avance(3, 4, "empaquetando")
        return ruta

    # --- Cuantización (en otro proceso, con PyTorch) ---------------------------------------
    def _cuantizar(self, e, objetivo: str, bits: int) -> Path:
        calibracion = e.carpeta_modelo / "calibracion.npz"
        if not calibracion.exists():
            raise ErrorExportacion(e.t("error.sin_calibracion"))
        portable = json.dumps(e.modelo, sort_keys=True, ensure_ascii=False)
        codigo = (self.carpeta / "cuantizar.py").read_text(encoding="utf-8")       # otra versión: cuantizar otra vez
        huella = hashlib.sha256((portable + codigo).encode("utf-8")).hexdigest()[:16]
        destino = e.carpeta_modelo / "espdl" / f"{objetivo}_{bits}"
        if (destino / "huella").exists() and (destino / "huella").read_text() == huella and \
                (destino / "modelo.espdl").exists():
            return destino
        trabajo = e.salida.parent / "espdl"
        shutil.rmtree(trabajo, ignore_errors=True)
        trabajo.mkdir(parents=True)
        (trabajo / "modelo.json").write_text(portable, encoding="utf-8")
        orden = [sys.executable, str(self.carpeta / "cuantizar.py"), str(trabajo / "modelo.json"), str(calibracion),
                 str(trabajo / "salida"), objetivo, str(CARPETA_MOTOR / "motor.py"), str(bits)]
        try:
            r = subprocess.run(orden, capture_output=True, text=True, timeout=TIEMPO_MAXIMO, cwd=trabajo)
        except subprocess.TimeoutExpired:
            raise ErrorExportacion(e.t("error.cuantizar", detalle="tiempo agotado")) from None
        if r.returncode != 0 or not (trabajo / "salida" / "modelo.espdl").exists():
            lineas = [x for x in (r.stderr or r.stdout).strip().splitlines() if x.strip()]
            raise ErrorExportacion(e.t("error.cuantizar", detalle=(lineas[-1] if lineas else "?")[:300]))
        shutil.rmtree(destino, ignore_errors=True)
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(trabajo / "salida", destino)
        (destino / "huella").write_text(huella)
        shutil.rmtree(trabajo, ignore_errors=True)
        return destino
