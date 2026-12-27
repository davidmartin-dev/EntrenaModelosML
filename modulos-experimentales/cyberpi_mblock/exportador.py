"""CyberPi (experimental): proyecto de mBlock 5 (.mblock) con un programa de Python que lleva el modelo.

El programa mide con el mismo código con el que se registraron las filas (`cyberpi.codigo_medida`) y hace
las mismas cuentas que el exportador de MicroPython, salvo los árboles, que van en un formato más compacto
(la placa se bloquea con programas de unos 120 KB) y con números enteros. Las medidas tienen dos decimales:
cada límite de un árbol se cambia por la última centésima que cumple la pregunta en el servidor, y así la
respuesta es siempre la misma aunque la placa use decimales menos precisos.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from entrenamodelosml import cyberpi
from entrenamodelosml.exportadores.api import Base, ErrorExportacion
from entrenamodelosml.exportadores.integrados.micropython import exportador as micropython
from entrenamodelosml.microbit import etiquetas
from entrenamodelosml.modulos.comun.numeros import normalizar

SEGURIDAD = 60                  # % por debajo del cual la placa responde «no lo sé»
LIMITE_BYTES = 60 * 1024        # del programa entero
COLORES = ((0, 120, 0), (0, 0, 150), (150, 0, 0), (120, 90, 0), (100, 0, 120), (0, 100, 110), (150, 50, 0), (70, 70, 70))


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

    def bosque(self, c: dict, nc: int) -> list[str]:
        """9 bytes por pregunta. Hijo negativo: hoja (-1 - su número). Las hojas iguales se guardan una vez."""
        vistas = [int(v) for v in self.tabla(c["clases_vistas"]).ravel()]
        nv = len(vistas)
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
        self.exp.comprobar(self.e, 12 * len(rasgos) + len(hojas) * nv * 16 // 3)
        self.i16("_RAICES", raices)
        self.i16("_IZQ", izquierda)
        self.i16("_DER", derecha)
        self.cuerpo.append(f'_RASGO = _tabla("{micropython._b64(rasgos, "u1")}", "B")')      # hay 60 columnas como mucho
        limites = self.centesimas(np.array(rasgos, int), np.array(umbrales, np.float32))
        self.cuerpo.append(f'_LIMITE = _tabla("{micropython._b64(limites, "<i4")}", "i")')
        self.f32("_HOJAS", np.frombuffer(b"".join(hojas), np.float32))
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


class Exportador(Base):
    def exportar(self, e):
        columnas = list(e.modelo["rasgos"].get("columnas") or [])
        receta = cyberpi.receta_de(columnas)
        if receta is None:
            raise ErrorExportacion(e.t("error.columnas"))
        clases = etiquetas(e.modelo["clases"])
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

    def comprobar(self, e, n_bytes: int) -> None:
        if n_bytes > LIMITE_BYTES:
            raise ErrorExportacion(e.t("error.no_cabe", kb=round(n_bytes / 1024), limite=LIMITE_BYTES // 1024))
