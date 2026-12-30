"""CyberPi (experimental): proyecto de mBlock 5 (.mblock) con un programa de Python que lleva el modelo.

El programa mide con el mismo código con el que se registraron las filas (`cyberpi.codigo_medida`) y hace
las mismas cuentas que el exportador de MicroPython, salvo los árboles, que van en un formato más compacto
(la placa se bloquea con programas de unos 120 KB) y con números enteros. Las medidas tienen dos decimales:
cada límite de un árbol se cambia por la última centésima que cumple la pregunta en el servidor, y así la
respuesta es siempre la misma aunque la placa use decimales menos precisos.
"""

from __future__ import annotations

import importlib.util
import json
import re
import zipfile
from pathlib import Path

import numpy as np

from entrenamodelosml import cyberpi, exportadores
from entrenamodelosml.exportadores.api import Base, ErrorExportacion
from entrenamodelosml.exportadores.integrados.micropython import exportador as micropython
from entrenamodelosml.microbit import etiquetas
from entrenamodelosml.modulos.comun.numeros import normalizar

SEGURIDAD = 60                  # % por debajo del cual la placa responde «no lo sé»
LIMITE_BYTES = 60 * 1024        # del programa entero
COLORES = ((0, 120, 0), (0, 0, 150), (150, 0, 0), (120, 90, 0), (100, 0, 120), (0, 100, 110), (150, 50, 0), (70, 70, 70))


LIMITE_TEXTO = 24 * 1024        # del modelo dentro de un bloque: mBlock lo muestra entero


def _bloques():
    """bloques.py, que está en la carpeta de este módulo."""
    spec = importlib.util.spec_from_file_location("emml_cyberpi_bloques", Path(__file__).parent / "bloques.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


bloques = _bloques()


class ModuloCompacto(micropython.Modulo):
    """El modelo dentro del programa: sin nombres de columnas y con los bosques en tablas pequeñas."""

    def escribir(self, clases: list[str]) -> str:
        r = self.m["rasgos"]
        self.cuerpo += ["from array import array", "try:", "    from ubinascii import a2b_base64", "except ImportError:",
                        "    from binascii import a2b_base64", "", f"CLASES = {tuple(clases)!r}", "",
                        (Path(micropython.__file__).parent / "recursos" / "nucleo.py").read_text(encoding="utf-8")]
        arboles = self.m["cabeza"]["tipo"] == "bosque"
        if arboles and self.m.get("red"):
            raise ErrorExportacion(self.e.t("error.no_admitido"))
        if not arboles:
            self.f32("_MEDIA", self.tabla(r["media"]))
            self.f32("_ESCALA", self.tabla(r["escala"]))
            self.red()
        self.cabeza()
        rasgos = "[round(v * 100) for v in fila]" if arboles else \
            "_red([(fila[i] - _MEDIA[i]) / _ESCALA[i] for i in range(len(fila))])"
        self.cuerpo += ["", "def probabilidades(fila):", "    # De 0 a 1, en el orden de CLASES.",
                        f"    return _cabeza({rasgos})"]
        return "\n".join(self.cuerpo)

    def centesimas(self, rasgo, umbral) -> np.ndarray:
        """Para cada pregunta, el mayor número de centésimas que la cumple, con las mismas cuentas que el servidor."""
        media, escala = (np.asarray(self.tabla(self.m["rasgos"][x]), np.float32)[rasgo] for x in ("media", "escala"))

        def cumple(n):
            return normalizar(n / 100, media, escala) <= umbral

        n = np.floor((umbral.astype(np.float64) * escala + media) * 100)
        for _ in range(100):
            sube, baja = cumple(n + 1), ~cumple(n)
            if not (sube | baja).any():
                break
            n += sube.astype(int) - baja.astype(int)
        return np.clip(n, -2**31, 2**31 - 1).astype(np.int64)

    def tablas_bosque(self, c: dict) -> tuple[list[int], ...]:
        """Las preguntas de todos los árboles seguidas: raíces, izquierda, derecha, columna, límite y hojas.
        Hijo negativo: hoja (-1 - su número). Las hojas iguales se guardan una vez."""
        izquierda, derecha, rasgos, umbrales, raices = [], [], [], [], []
        hojas: dict[bytes, int] = {}
        for a in c["arboles"]:
            izq, der = self.tabla(a["izq"]).astype(int), self.tabla(a["der"]).astype(int)
            rasgo, umbral = self.tabla(a["rasgo"]).astype(int), self.tabla(a["umbral"]).astype(np.float32)
            valor = np.asarray(self.tabla(a["valor"]), np.float32).reshape(len(izq), -1)
            ref, n = [], len(rasgos)
            for j in range(len(izq)):
                if izq[j] < 0:
                    ref.append(-1 - hojas.setdefault(valor[j].tobytes(), len(hojas)))
                else:
                    ref.append(n)
                    n += 1
            raices.append(ref[0])
            for j in np.flatnonzero(izq >= 0):
                izquierda.append(ref[izq[j]])
                derecha.append(ref[der[j]])
                rasgos.append(int(rasgo[j]))
                umbrales.append(float(umbral[j]))
        limites = self.centesimas(np.array(rasgos, int), np.array(umbrales, np.float32))
        return raices, izquierda, derecha, rasgos, limites, np.frombuffer(b"".join(hojas), np.float32)

    def bosque(self, c: dict, nc: int) -> list[str]:
        vistas = [int(v) for v in self.tabla(c["clases_vistas"]).ravel()]
        nv = len(vistas)
        raices, izquierda, derecha, rasgos, limites, hojas = self.tablas_bosque(c)
        self.exp.comprobar(self.e, 12 * len(rasgos) + len(hojas) * 16 // 3)       # 9 bytes por pregunta, en base64
        self.i16("_RAICES", raices)
        self.i16("_IZQ", izquierda)
        self.i16("_DER", derecha)
        self.cuerpo.append(f'_RASGO = _tabla("{micropython._b64(rasgos, "u1")}", "B")')      # hay 60 columnas como mucho
        self.cuerpo.append(f'_LIMITE = _tabla("{micropython._b64(limites, "<i4")}", "i")')
        self.f32("_HOJAS", hojas)
        return ["", "def _cabeza(x):",
                f"    suma = [0.0] * {nv}",
                "    for j in _RAICES:",
                "        while j >= 0:",
                "            j = _IZQ[j] if x[_RASGO[j]] <= _LIMITE[j] else _DER[j]",
                f"        h = (-1 - j) * {nv}",
                f"        for c in range({nv}):",
                "            suma[c] += _HOJAS[h + c]",
                f"    p = [0.0] * {nc}",
                *[f"    p[{v}] = suma[{k}] / {len(raices)}" for k, v in enumerate(vistas)],
                "    return p"]

    def texto(self, receta: dict[str, int], clases: list[str]) -> str:
        """El modelo como texto, para el bloque «usar el modelo». Lo lee recursos/motor_bloques.py."""
        salida = bloques.Texto(receta, clases, [" ".join(c.split()) for c in self.m["clases"]])
        c, red = self.m["cabeza"], self.m.get("red")
        if c["tipo"] == "bosque" and not red:
            raices, izquierda, derecha, rasgos, limites, hojas = self.tablas_bosque(c)
            salida.datos.update(k="bosque", v=[int(v) for v in self.tabla(c["clases_vistas"]).ravel()])
            for hijos in (izquierda, derecha):       # respecto a la propia pregunta: casi todos caben en un byte
                hijos[:] = [h if h < 0 else h - i for i, h in enumerate(hijos)]
            for x in (raices, izquierda, derecha, rasgos, limites):
                salida.tabla(x)
            salida.tabla(hojas, decimales=True)
            return str(salida)
        for x in ("media", "escala"):
            salida.tabla(self.tabla(self.m["rasgos"][x]), decimales=True)
        capas = []
        for n in red["nodos"] if red else []:
            if len(n["x"]) != 1 or n["op"] not in ("densa", "act", "forma"):
                raise ErrorExportacion(self.e.t("error.no_admitido"))
            w, b, salidas = None, None, 0
            if n["op"] == "densa":
                pesos = self.tabla(n["w"])
                w, salidas = salida.tabla(pesos, decimales=True), pesos.shape[1]
                b = salida.tabla(self.tabla(n["b"]), decimales=True) if n.get("b") is not None else None
            capas.append([n["x"][0], w, b, salidas, n.get("act")])
        if c["tipo"] == "lineal":
            pesos = self.tabla(c["w"])
            capas.append([len(capas), salida.tabla(pesos, decimales=True), salida.tabla(self.tabla(c["b"]), decimales=True),
                          pesos.shape[1], "softmax"])
        salida.datos.update(k="red", r=capas)
        if c["tipo"] == "knn" and c.get("metrica") == "euclidea":
            memoria = self.tabla(c["memoria"])
            salida.datos.update(k="vecinos", q=min(int(c["k"]), len(memoria)), m=salida.tabla(memoria, decimales=True),
                                e=salida.tabla(self.tabla(c["etiquetas"])))
        elif c["tipo"] not in ("ninguna", "lineal"):
            raise ErrorExportacion(self.e.t("error.no_admitido"))
        return str(salida)


class Exportador(Base):
    def exportar(self, e):
        columnas = list(e.modelo["rasgos"].get("columnas") or [])
        receta = cyberpi.receta_de(columnas)
        if receta is None:
            raise ErrorExportacion(e.t("error.columnas"))
        clases = etiquetas(e.modelo["clases"])
        if e.opciones.get("formato") == "bloques":
            return self.en_bloques(e, receta, clases)
        base = cyberpi.traductor(e.idioma)
        valores = {
            "titulo": e.t("titulo", proyecto=" ".join(e.nombre.split())), "seguridad": str(SEGURIDAD),
            "acciones": "\n".join(
                f"    {'if' if i == 0 else 'elif'} clase == {c!r}:\n        cyberpi.led.on{COLORES[i % len(COLORES)]}"
                for i, c in enumerate(clases)),
            "columnas": repr(tuple(columnas)), "medida": cyberpi.codigo_medida(receta).rstrip(),
            "modelo": ModuloCompacto(self, e, micropython._motor_py()).escribir(clases),
            "pantalla": cyberpi.codigo_pantalla(receta, base).rstrip(),
        }

        def texto(m) -> str:
            clave = m.group(1)
            if clave.startswith("t."):          # texto de la pantalla, en ASCII
                return json.dumps(cyberpi.etiqueta_pantalla(e.t(clave[2:])))
            return valores.get(clave) or e.t(clave)

        codigo = re.sub(r"\{\{([\w.]+)\}\}", texto, self.recurso("programa.py").read_text(encoding="utf-8"))
        self.comprobar(e, len(codigo.encode()))
        ruta = e.salida / f"cyberpi-{e.nombre_archivo}.mblock"
        ruta.write_bytes(cyberpi.proyecto(codigo))
        return ruta

    def en_bloques(self, e, receta: dict[str, int], clases: list[str]) -> Path:
        """Un .zip con la extensión (la misma para todos los modelos), el modelo como texto y un proyecto de ejemplo."""
        texto = ModuloCompacto(self, e, micropython._motor_py()).texto(receta, clases)
        if len(texto) > LIMITE_TEXTO:
            raise ErrorExportacion(e.t("error.texto_largo", kb=round(len(texto) / 1024), limite=LIMITE_TEXTO // 1024))
        lib = bloques.codigo(self.recurso("motor_bloques.py"), e.t)
        version = self.manifiesto["version"]
        columnas = "\n".join(f"- `{c}`" for c in cyberpi.columnas(receta))
        leeme = e.t("bloques.leeme", proyecto=" ".join(e.nombre.split()), version=version, columnas=columnas,
                    clases="\n".join(f"- `{c}`" for c in clases))
        carpeta = f"cyberpi-{e.nombre_archivo}"
        ruta = e.salida / f"{carpeta}-bloques.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{carpeta}/{bloques.ID}.mext", bloques.extension(
                lib, version, e.idioma, lambda i: exportadores.traductor(self.manifiesto, i), self.carpeta / "recursos"))
            z.writestr(f"{carpeta}/{e.t('bloques.archivo_modelo')}.txt", texto)
            z.writestr(f"{carpeta}/{e.t('bloques.archivo_ejemplo')}.mblock", bloques.proyecto(texto, version))
            z.writestr(f"{carpeta}/LEEME.md", leeme + "\n\n" + e.resumen() + "\n")
        return ruta

    def comprobar(self, e, n_bytes: int) -> None:
        if n_bytes > LIMITE_BYTES:
            raise ErrorExportacion(e.t("error.no_cabe", kb=round(n_bytes / 1024), limite=LIMITE_BYTES // 1024))
