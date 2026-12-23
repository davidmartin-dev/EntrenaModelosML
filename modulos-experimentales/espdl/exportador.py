"""ESP-DL (experimental, 2.0 fase 5): redes de imagen en ESP32-S3 y ESP32-P4 con ESP-DL.

Descarga un proyecto de ESP-IDF (no de Arduino: ESP-DL 3 solo funciona con ESP-IDF 5.4 o posterior)
con la red cuantizada en el formato .espdl y un programa que reconoce imágenes que llegan por el
puerto serie (mismo protocolo «#IMG» que el sketch de Arduino, con enviar.py) o de la cámara.

La cuantización la hace esp-ppq (necesita PyTorch) en un proceso aparte, con ``cuantizar.py``:
la red de la plataforma se pasa a ONNX, se comprueba con onnxruntime que da lo mismo y se calibra
con las imágenes que guardó el algoritmo al entrenar (``calibracion.npz``). El resultado se guarda
en la carpeta del modelo, así que la segunda descarga es inmediata.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from entrenamodelosml.exportadores.api import CARPETA_MOTOR, Base, ErrorExportacion

CAMARAS = {
    # pin_d0..d7 = Y2..Y9 (los mismos que el sketch de Arduino)
    "xiao_esp32s3": dict(pwdn=-1, reset=-1, xclk=10, sccb_sda=40, sccb_scl=39, d7=48, d6=11, d5=12, d4=14, d3=16,
                         d2=18, d1=17, d0=15, vsync=38, href=47, pclk=13),
    "esp32s3_eye": dict(pwdn=-1, reset=-1, xclk=15, sccb_sda=4, sccb_scl=5, d7=16, d6=17, d5=18, d4=12, d3=10,
                        d2=8, d1=9, d0=11, vsync=6, href=7, pclk=13),
}
# Placas con el USB del propio chip: la consola va por USB Serial/JTAG (en las demás, por la UART0).
USB_PROPIO = {"xiao_esp32s3", "esp32s3_eye"}
OBJETIVOS = {"esp32s3_espdl": "esp32s3", "esp32p4_espdl": "esp32p4"}
PARTICION = {"esp32s3": "0x7F0000", "esp32p4": "0xF00000"}         # flash de 8 MB y de 16 MB
TIEMPO_MAXIMO = 1800                                                # segundos para cuantizar


def _cadena_c(s: str) -> str:
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


class Exportador(Base):
    def exportar(self, e):
        t, m = e.t, e.modelo
        if m["rasgos"]["tipo"] != "imagen" or not m.get("red") or m["cabeza"]["tipo"] != "ninguna":
            raise ErrorExportacion(t("error.no_admitido"))
        objetivo = OBJETIVOS[e.destino]
        bits = int(e.opciones.get("bits", "8"))
        entrada = e.opciones.get("entrada", "serie")
        placa = e.opciones.get("placa_s3", "xiao_esp32s3") if objetivo == "esp32s3" else "esp32p4"
        if entrada == "camara" and placa not in CAMARAS:
            raise ErrorExportacion(t("error.sin_camara"))

        e.avance(1, 4, "empaquetando")
        cuantizado = self._cuantizar(e, objetivo, bits)
        informe = json.loads((cuantizado / "informe.json").read_text(encoding="utf-8"))
        e.avance(2, 4, "empaquetando")

        nombre = e.nombre_archivo
        lado, _, canales = informe["entrada"]
        variables = {"proyecto": e.nombre, "nombre": nombre, "clases": ", ".join(m["clases"]),
                     "placa": t(f"opcion.placa_s3.opcion.{placa}") if objetivo == "esp32s3" else "ESP32-P4",
                     "objetivo": objetivo, "bits": str(bits), "lado": str(lado), "canales": str(canales),
                     "coinciden": f"{informe['coinciden'] * 100:.0f}", "imagenes": str(informe["imagenes"]),
                     "kb": f"{informe['bytes'] / 1024:.0f}"}
        archivos: dict[str, str | bytes] = {}
        plantillas = ["CMakeLists.txt", "partitions.csv", "sdkconfig.defaults", f"sdkconfig.defaults.{objetivo}",
                      "main/CMakeLists.txt", "main/idf_component.yml", "main/app_main.cpp"]
        variables_plantilla = dict(
            variables,
            requiere=" esp32-camera" if entrada == "camara" else "",
            particion=PARTICION[objetivo],
            consola="CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" if placa in USB_PROPIO else "",
            componentes='  espressif/esp32-camera: "^2.0.0"' if entrada == "camara" else "")
        for p in plantillas:
            archivos[p] = self._plantilla(p, t, variables_plantilla)
        archivos["main/modelo.h"] = self._cabecera(e, informe, entrada, placa)
        archivos["main/modelo/modelo.espdl"] = (cuantizado / "modelo.espdl").read_bytes()
        archivos["enviar.py"] = self._plantilla("enviar.py", t, dict(
            variables, clases_py=repr(list(m["clases"]))))
        leeme = [t("leeme", **variables), t("leeme_idf", **variables), t("leeme_enviar", **variables)]
        if entrada == "camara":
            leeme.append(t("leeme_camara", **variables))
        leeme.append(t("leeme_cuantizacion", **variables) +
                     (" " + t("leeme_mixto") if informe.get("mixto") else ""))
        archivos["LEEME.md"] = "\n\n".join(leeme) + "\n\n" + e.resumen() + "\n"
        archivos["modelo.onnx"] = (cuantizado / "modelo.onnx").read_bytes()

        ruta = e.salida / f"{nombre}_{e.destino}.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for n, contenido in archivos.items():
                z.writestr(f"{nombre}_{e.destino}/{n}", contenido)
        e.avance(3, 4, "empaquetando")
        return ruta

    # --- Cuantización (en otro proceso, con PyTorch) ---------------------------------------
    def _cuantizar(self, e, objetivo: str, bits: int) -> Path:
        calibracion = e.carpeta_modelo / "calibracion.npz"
        if not calibracion.exists():
            raise ErrorExportacion(e.t("error.sin_calibracion"))
        portable = json.dumps(e.modelo, sort_keys=True, ensure_ascii=False)
        import hashlib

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

    # --- Archivos del proyecto -------------------------------------------------------------
    def _cabecera(self, e, informe: dict, entrada: str, placa: str) -> str:
        t, m = e.t, e.modelo
        lado, _, canales = informe["entrada"]
        lineas = [f"// {t('cabecera.titulo', proyecto=e.nombre)}", "#pragma once", "",
                  f"#define EMML_PROYECTO {_cadena_c(e.nombre)}",
                  f"#define EMML_CLASES {len(m['clases'])}",
                  f"#define EMML_LADO {lado}",
                  f"#define EMML_CANALES {canales}",
                  f"// {t('cabecera.normalizar')}",
                  f"#define EMML_ESCALA {float(informe['escala'])!r}f",
                  f"#define EMML_DESPLAZAMIENTO {float(informe['desplazamiento'])!r}f",
                  f"#define EMML_SOFTMAX_EN_PLACA {0 if informe.get('softmax') else 1}",
                  f"#define EMML_CAMARA {1 if entrada == 'camara' else 0}",
                  f"#define EMML_CADA_MS 1000   // {t('cabecera.cada_ms')}",
                  "static const char *const EMML_NOMBRES[EMML_CLASES] = {" +
                  ", ".join(_cadena_c(c) for c in m["clases"]) + "};"]
        if entrada == "camara":
            lineas += ["", f"// {t('cabecera.pines', placa=t(f'opcion.placa_s3.opcion.{placa}'))}",
                       "#define EMML_PINES_CAMARA(c) do { \\"] + \
                      [f"    (c).pin_{k} = {v}; \\" for k, v in CAMARAS[placa].items()] + ["  } while (0)"]
        return "\n".join(lineas) + "\n"

    def _plantilla(self, archivo: str, t, variables: dict) -> str:
        s = self.recurso(archivo).read_text(encoding="utf-8")
        s = re.sub(r"\{\{=(\w+)\}\}", lambda x: str(variables[x.group(1)]), s)
        return re.sub(r"\{\{([\w.]+)\}\}", lambda x: t(x.group(1), **variables), s)
