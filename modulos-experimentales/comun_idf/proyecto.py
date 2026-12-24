"""Proyecto de ESP-IDF común a los exportadores ESP-DL y ESP-NN.

Los dos descargan el mismo programa (``recursos/``) y solo cambia quién ejecuta la red
(``main/red.cpp``). El programa reconoce imágenes o sonidos que llegan por el puerto serie
(``enviar.py``), lo que ve la cámara o, con micrófono, lo que suena todo el rato: calcula el
espectro trama a trama, pregunta a la red cada EMML_CADA_MS y avisa cuando un sonido empieza y acaba.

``empaquetar.py`` mete esta carpeta dentro del .zip de cada exportador.
"""

from __future__ import annotations

import importlib.util
import re
import unicodedata
import zipfile
from pathlib import Path

import numpy as np

from entrenamodelosml.exportadores.api import CARPETA_MOTOR, ErrorExportacion
from entrenamodelosml.textos import buscar, leer_textos

AQUI = Path(__file__).resolve().parent
FS = 16000
CAMARAS = {
    # pin_d0..d7 = Y2..Y9 (los mismos que el sketch de Arduino)
    "xiao_esp32s3": dict(pwdn=-1, reset=-1, xclk=10, sccb_sda=40, sccb_scl=39, d7=48, d6=11, d5=12, d4=14, d3=16,
                         d2=18, d1=17, d0=15, vsync=38, href=47, pclk=13),
    "esp32s3_eye": dict(pwdn=-1, reset=-1, xclk=15, sccb_sda=4, sccb_scl=5, d7=16, d6=17, d5=18, d4=12, d3=10,
                        d2=8, d1=9, d0=11, vsync=6, href=7, pclk=13),
}
MICROFONOS = {
    # Los de las placas que lo traen; en las demás, un INMP441 (I2S) conectado a estos pines.
    "xiao_esp32s3": dict(PDM=1, RELOJ=42, DATOS=41, GANANCIA=4),
    "esp32s3_eye": dict(PDM=0, BCLK=41, WS=42, DATOS=2, GANANCIA=8),
    "esp32s3": dict(PDM=0, BCLK=41, WS=42, DATOS=2, GANANCIA=8),
    "esp32p4": dict(PDM=0, BCLK=22, WS=21, DATOS=20, GANANCIA=8),
    "esp32s31": dict(PDM=0, BCLK=10, WS=11, DATOS=12, GANANCIA=8),
}
# Placas con el USB del propio chip: la consola va por USB Serial/JTAG (en las demás, por la UART0).
USB_PROPIO = {"xiao_esp32s3", "esp32s3_eye"}
PARTICION = {"esp32s3": "0x7F0000", "esp32p4": "0xF00000", "esp32s31": "0xF00000"}   # flash de 8 o 16 MB
# Los ESP32-P4 anteriores a la revisión 3 necesitan otra compilación (ESP-IDF 5.5.2 y 6 compilan para la 3).
REVISION_P4 = "CONFIG_ESP32P4_SELECTS_REV_LESS_V3=y\nCONFIG_ESP32P4_REV_MIN_100=y"
IDF_MINIMO = {"esp32s3": "5.4", "esp32p4": "5.4", "esp32s31": "6.1"}
NOMBRE_CHIP = {"esp32s3": "ESP32-S3", "esp32p4": "ESP32-P4", "esp32s31": "ESP32-S31"}
# Clases que significan «no pasa nada»: no lanzan avisos con el micrófono.
RE_FONDO = re.compile(r"^(fondo|fons|hondo|ruido|soroll|zarata|silenci|isiltasun|nada|res$|ezer|background|noise|"
                      r"silence|nothing|none$|hintergrund|rauschen|gerausch|stille|nichts|fond|bruit|rien$|sfondo|rumore|"
                      r"niente|nulla|fundo)")


def cadena_c(s: str) -> str:
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def motor():
    spec = importlib.util.spec_from_file_location("emml_motor_idf", CARPETA_MOTOR / "motor.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def clase_fondo(clases: list[str]) -> int:
    for i, c in enumerate(clases):
        s = unicodedata.normalize("NFKD", c).encode("ascii", "ignore").decode().lower().strip()
        if RE_FONDO.match(s):
            return i
    return -1


def forma_audio(r: dict) -> tuple[int, int]:
    """(tramas, bandas) de la entrada de la red de sonido, como las calcula motor.py con 1 s."""
    if r["tipo"] == "log_mel":
        return 1 + (FS - r["ventana"]) // r["salto"], int(r["bandas"])
    return int(r["parche"]), int(r["mel"]["forma"][1])


class Proyecto:
    """Prepara el .zip. El exportador da la red: `fuentes` ({ruta: contenido}) y `cabecera` (líneas de C)."""

    def __init__(self, e, motor_red: str):
        self.e, self.m, self.motor_red = e, e.modelo, motor_red
        self.objetivo = e.destino.split("_")[0]
        self.placa = e.opciones.get("placa_s3", "xiao_esp32s3") if self.objetivo == "esp32s3" else self.objetivo
        self.entrada = e.opciones.get("entrada", "serie")
        self.textos = leer_textos(AQUI)
        self.audio = self.m["tipo"] == "audio"
        if self.entrada == "camara" and self.placa not in CAMARAS:
            raise ErrorExportacion(self.t("error.sin_camara"))
        if self.audio and self.m["rasgos"]["tipo"] == "yamnet" and \
                (self.m["rasgos"]["parche"] - 1) * self.m["rasgos"]["salto"] + self.m["rasgos"]["ventana"] < FS:
            raise ErrorExportacion(self.t("error.varios_parches"))

    def t(self, clave: str, **v) -> str:
        """Texto común (locales/ de esta carpeta) o, si no está, del exportador."""
        s = buscar(self.textos, clave, self.e.idioma)
        if s is None:
            return self.e.t(clave, **v)
        for k, x in v.items():
            s = s.replace("{" + k + "}", str(x))
        return s

    def nombre_placa(self) -> str:
        return self.t(f"placa.{self.placa}")

    def escribir(self, *, rasgos: dict, fuentes: dict, cabecera: list[str], requiere: list[str], componentes: list[str],
                 cmake_antes: str = "", cmake_modelo: str = "", archivo_red: str, kb: float, leeme_red: str) -> Path:
        e, t = self.e, self.t
        nombre = e.nombre_archivo
        requiere, componentes = list(requiere), list(componentes)
        plantillas = {f: f for f in ("CMakeLists.txt", "partitions.csv", "sdkconfig.defaults", "main/CMakeLists.txt",
                                     f"sdkconfig.defaults.{self.objetivo}", "main/idf_component.yml", "main/app_main.cpp",
                                     "main/red.h", "enviar.py")}
        prueba = self._prueba_h(rasgos)
        plantillas["main/red.cpp"] = f"main/red_{self.motor_red}.cpp"
        fuentes_cpp = ""
        if self.audio:
            plantillas.update({f: f for f in ("main/espectro.h", "main/espectro.cpp")})
            fuentes_cpp += " espectro.cpp"
            requiere.append("esp-dsp")
            componentes.append('espressif/esp-dsp: "^1.5.2"')
        if self.entrada == "microfono":
            plantillas.update({f: f for f in ("main/microfono.h", "main/detector.h")})
            requiere.append("esp_driver_i2s")
        if self.entrada == "camara":
            plantillas["main/camara.h"] = "main/camara.h"
            requiere.append("esp32-camera")
            componentes.append('espressif/esp32-camera: "^2.0.0"')
        for f in fuentes:
            if f.endswith((".cc", ".c")):
                fuentes_cpp += " " + f.removeprefix("main/")
        v = {"proyecto": e.nombre, "nombre": nombre, "clases": ", ".join(self.m["clases"]), "placa": self.nombre_placa(),
             "objetivo": self.objetivo, "chip": NOMBRE_CHIP[self.objetivo], "tipo": self.m["tipo"],
             "motor": t("motor"), "idf": IDF_MINIMO[self.objetivo], "idf_minimo": ">=" + IDF_MINIMO[self.objetivo],
             "lado": rasgos.get("lado", 0), "canales": 1 if self.audio or rasgos.get("gris") else 3,
             "clases_py": repr(list(self.m["clases"])), "particion": PARTICION[self.objetivo],
             "consola": "CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y" if self.placa in USB_PROPIO else "",
             "revision": REVISION_P4 if e.opciones.get("revision_p4", "v1") == "v1" else "",
             "fuentes": fuentes_cpp, "requiere": "".join(" " + r for r in requiere),
             "componentes": "\n".join("  " + c for c in componentes), "cmake_antes": cmake_antes,
             "cmake_modelo": cmake_modelo, "archivo_red": archivo_red, "kb": f"{kb:.0f}",
             "ejemplo": t("ejemplo.audio" if self.audio else "ejemplo.imagen"),
             "pines": self._pines_texto()}
        archivos: dict[str, str | bytes] = {n: self._plantilla(p, v) for n, p in plantillas.items()}
        archivos.update(fuentes)
        cabecera = cabecera + [f"#define EMML_PRUEBA {int(prueba is not None)}   // {t('cabecera.prueba')}"]
        archivos["main/modelo.h"] = self._modelo_h(rasgos, cabecera)
        if prueba:
            archivos["main/prueba.h"] = prueba
        leeme = [t("leeme", **v), t("leeme_idf", **v), t("leeme_enviar_audio" if self.audio else "leeme_enviar", **v)]
        if self.entrada != "serie":
            leeme.append(t(f"leeme_{self.entrada}", **v))
        if self.objetivo == "esp32p4":
            leeme.insert(2, t("leeme_revision_p4", **v))
        archivos["LEEME.md"] = "\n\n".join(leeme + [leeme_red, e.resumen()]) + "\n"
        carpeta = f"{nombre}_{e.destino}"
        ruta = e.salida / f"{carpeta}.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for n, contenido in archivos.items():
                z.writestr(f"{carpeta}/{n}", contenido)
        return ruta

    def _prueba_h(self, r: dict) -> str | None:
        """Un ejemplo de los que guardó el entrenamiento y lo que responde la plataforma: la placa lo
        comprueba al arrancar, porque un fallo en la red acelerada no da error, solo malos resultados."""
        ruta = Path(self.e.carpeta_modelo) / "calibracion.npz"
        if not ruta.is_file() or not self.m.get("red") or self.m["cabeza"]["tipo"] != "ninguna":
            return None
        red = motor().Red(self.m["red"])
        ejemplos = np.load(ruta)
        if self.audio:
            X = ejemplos["rasgos"][:8].astype(np.float32)
        else:
            X = ejemplos["pixeles"][:8].astype(np.float32) * np.float32(r["escala"]) + np.float32(r["desplazamiento"])
        # La red de la placa puede esperar los píxeles en otra escala que la de la plataforma.
        plataforma = self.m["rasgos"]
        factor, suma = 1.0, 0.0
        if not self.audio:
            factor = plataforma["escala"] / r["escala"]
            suma = plataforma["desplazamiento"] - r["desplazamiento"] * factor
        mejor = None
        for x in X.reshape(-1, *red.entrada):
            cero = float(x.min())
            paso = max(float(x.max()) - cero, 1e-6) / 255
            q = np.clip(np.round((x - cero) / paso), 0, 255).astype(np.uint8)
            en_placa = q.astype(np.float32) * np.float32(paso) + np.float32(cero)
            p = np.asarray(red(en_placa * np.float32(factor) + np.float32(suma)))
            if mejor is None or p.max() > mejor[3].max():
                mejor = (q.ravel(), cero, paso, p)
        q, cero, paso, p = mejor
        filas = ",\n  ".join(", ".join(map(str, q[i:i + 24])) for i in range(0, len(q), 24))
        return (f"// {self.t('prueba.cabecera')}\n#pragma once\n#include <cstdint>\n#include \"modelo.h\"\n\n"
                f"#define EMML_PRUEBA_CERO {cero:.8e}f\n#define EMML_PRUEBA_PASO {paso:.8e}f\n"
                "static const float EMML_PRUEBA_PROB[EMML_CLASES] = {" + ", ".join(f"{float(v):.6e}f" for v in p) + "};\n"
                f"static const uint8_t EMML_PRUEBA_X[EMML_ENTRADA] = {{\n  {filas}}};\n")

    def _pines_texto(self) -> str:
        p = MICROFONOS[self.placa]
        if p["PDM"]:
            return f"CLK = GPIO {p['RELOJ']}, DATA = GPIO {p['DATOS']}"
        return f"SCK = GPIO {p['BCLK']}, WS = GPIO {p['WS']}, SD = GPIO {p['DATOS']}"

    def _modelo_h(self, r: dict, extra: list[str]) -> str:
        t, clases = self.t, self.m["clases"]
        s = [f"// {t('cabecera.titulo', proyecto=self.e.nombre)}", "#pragma once", "#include <cstdint>", "",
             f"#define EMML_PROYECTO {cadena_c(self.e.nombre)}", f"#define EMML_CLASES {len(clases)}",
             f"#define EMML_AUDIO {int(self.audio)}", f"#define EMML_CAMARA {int(self.entrada == 'camara')}",
             f"#define EMML_MICROFONO {int(self.entrada == 'microfono')}"]
        if self.audio:
            tramas, bandas = forma_audio(r)
            s += [f"#define EMML_ENTRADA {tramas * bandas}   // {tramas} x {bandas}"]
        else:
            canales = 1 if r["gris"] else 3
            s += [f"#define EMML_LADO {int(r['lado'])}", f"#define EMML_CANALES {canales}",
                  f"#define EMML_ENTRADA {int(r['lado']) ** 2 * canales}", f"// {t('cabecera.normalizar')}",
                  f"#define EMML_ESCALA {float(r['escala'])!r}f",
                  f"#define EMML_DESPLAZAMIENTO {float(r['desplazamiento'])!r}f"]
        s += extra
        s.append("static const char *const EMML_NOMBRES[EMML_CLASES] = {" + ", ".join(cadena_c(c) for c in clases) + "};")
        if self.entrada == "camara":
            s += ["", f"#define EMML_CADA_MS 1000   // {t('cabecera.cada_ms')}",
                  f"// {t('cabecera.pines', placa=self.nombre_placa())}", "#define EMML_PINES_CAMARA(c) do { \\"] + \
                 [f"    (c).pin_{k} = {v}; \\" for k, v in CAMARAS[self.placa].items()] + ["  } while (0)"]
        if self.entrada == "microfono":
            s += ["", f"// {t('cabecera.escucha')}"]
            for nombre, valor, clave in (("CADA_MS", "250", "cada_ms_audio"), ("UMBRAL", "0.70f", "umbral"),
                                         ("CONFIRMAR", "2", "confirmar"), ("UMBRAL_FIN", "0.40f", "umbral_fin"),
                                         ("CONFIRMAR_FIN", "3", "confirmar_fin"), ("NIVEL_MINIMO", "-50.0f", "nivel"),
                                         ("CLASE_FONDO", str(clase_fondo(clases)), "fondo")):
                s.append(f"#define EMML_{nombre} {valor}   // {t('cabecera.' + clave)}")
            s += ["", f"// {t('cabecera.microfono', placa=self.nombre_placa())}"]
            s += [f"#define EMML_MIC_{k} {v}" for k, v in MICROFONOS[self.placa].items()]
        if self.audio:
            s += self._espectro(r)
        return "\n".join(s) + "\n"

    def _espectro(self, r: dict) -> list[str]:
        """Cómo pasar el sonido a la entrada de la red, con el banco de filtros mel (solo lo distinto de cero)."""
        mo = motor()
        tramas, bandas = forma_audio(r)
        yamnet = r["tipo"] == "yamnet"
        banco = np.asarray(mo.tabla(r["mel"])).T if yamnet else mo._banco_mel(r["bandas"], r["fft"], r["fmin"], r["fmax"])
        inicio, largo, pesos = [], [], []
        for fila in banco:
            nz = np.nonzero(fila)[0]
            a, b = (int(nz[0]), int(nz[-1]) + 1) if len(nz) else (0, 0)
            inicio.append(a)
            largo.append(b - a)
            pesos += [f"{float(x):.8g}" for x in fila[a:b]]
        pesos = [(p if "." in p or "e" in p else p + ".0") + "f" for p in pesos]

        def lista(xs, por_linea=16):
            xs = [str(x) for x in xs]
            return ",\n  ".join(", ".join(xs[i:i + por_linea]) for i in range(0, len(xs), por_linea))

        return ["", f"// {self.t('cabecera.espectro')}", f"#define EMML_TRAMAS {tramas}", f"#define EMML_BANDAS {bandas}",
                f"#define EMML_VENTANA {int(r['ventana'])}", f"#define EMML_SALTO {int(r['salto'])}",
                f"#define EMML_FFT {int(r['fft'])}", f"#define EMML_EPS {float(r['eps'])!r}f",
                f"#define EMML_MAGNITUD {int(yamnet)}   // {self.t('cabecera.magnitud')}",
                f"#define EMML_MEDIA {float(r.get('media', 0.0))!r}f",
                f"#define EMML_DESVIACION {float(r.get('desviacion', 1.0))!r}f",
                f"static const uint16_t EMML_MEL_INICIO[EMML_BANDAS] = {{\n  {lista(inicio)}}};",
                f"static const uint16_t EMML_MEL_LARGO[EMML_BANDAS] = {{\n  {lista(largo)}}};",
                f"static const float EMML_MEL_PESOS[{len(pesos)}] = {{\n  {lista(pesos, 10)}}};"]

    def _plantilla(self, archivo: str, variables: dict) -> str:
        """«{{=var}}» → variable; «{{clave}}» → texto traducido (escapado si va dentro de una cadena)."""
        s = (AQUI / "recursos" / archivo).read_text(encoding="utf-8")
        s = re.sub(r"\{\{=(\w+)\}\}", lambda x: str(variables[x.group(1)]), s)
        salida = []
        for linea in s.split("\n"):
            def poner(x, linea=linea):
                texto = self.t(x.group(1), **variables)
                if linea[:x.start()].replace('\\"', "").replace('"""', "").count('"') % 2:
                    return texto.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%" if archivo.endswith("cpp") else "%")
                return texto
            linea_nueva = re.sub(r"\{\{([\w.]+)\}\}", poner, linea)
            if "\n" in linea_nueva and linea.startswith("//"):      # textos de varias líneas en un comentario
                linea_nueva = linea_nueva.replace("\n", "\n// ")
            salida.append(linea_nueva)
        return "\n".join(salida)
