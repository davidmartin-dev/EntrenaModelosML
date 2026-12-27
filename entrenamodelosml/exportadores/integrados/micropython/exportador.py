"""MicroPython (2.0, fase 4): el modelo como un módulo de Python puro para ESP32 y Raspberry Pi Pico.

El .zip lleva ``<nombre>.py`` (el modelo y las cuentas, sin numpy), ``main.py`` (un ejemplo que se
ejecuta al encender la placa) y el LEEME con los pasos en Thonny.

- Números: árbol, bosque, k vecinos y red de capas densas. Los árboles pequeños se escriben como
  preguntas ``if/else`` (se pueden leer); los grandes, como tablas, para que el módulo quepa en la
  memoria de la placa al importarlo.
- Texto: bolsa de palabras con cabeza lineal (Naive Bayes y regresión logística).
- Variante «emlearn» (solo árboles y bosques de números): el modelo en el formato .csv de
  emlearn-micropython (https://github.com/emlearn/emlearn-micropython), que lo ejecuta en C. Usa
  números enteros de 16 bits y el voto de cada árbol, así que la clase casi siempre coincide pero
  los porcentajes son votos.

Los pesos van en base64 (float32 little-endian, como los guardan las placas): ``array('f', ...)``.
"""

from __future__ import annotations

import base64
import importlib.util
import os
import zipfile
from pathlib import Path

import numpy as np

from entrenamodelosml.exportadores.api import CARPETA_MOTOR, Base, ErrorExportacion

MAX_PREGUNTAS_CODIGO = 100        # más preguntas: tablas (al importar, cada pregunta escrita como if gasta ~0,4 KB de RAM)
LIMITE_BYTES = 96 * 1024          # tablas que caben con holgura en una Pico (264 KB) o un ESP32 sin PSRAM
ESCALA_EMLEARN = 1024             # rasgos normalizados × 1024 en int16 (de -32 a 32 desviaciones)


def _motor_py():
    spec = importlib.util.spec_from_file_location("emml_motor_mp", CARPETA_MOTOR / "motor.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _b64(a, tipo="<f4") -> str:
    return base64.b64encode(np.asarray(a).astype(tipo).ravel().tobytes()).decode("ascii")


def _num(v: float) -> str:
    return repr(float(np.float32(v)))


def _cadena(s: str) -> str:
    return repr(str(s))


class Modulo:
    """Escribe el módulo del modelo para MicroPython. El exportador experimental «cyberpi_mblock» la amplía."""

    def __init__(self, exp, e, motor):
        self.exp, self.e, self.motor, self.m = exp, e, motor, e.modelo
        self.cuerpo: list[str] = []
        self.bytes = 0

    def tabla(self, d):
        return self.motor.tabla(d) if isinstance(d, dict) else np.asarray(d)

    def f32(self, nombre: str, valores) -> None:
        a = np.asarray(valores, np.float32).ravel()
        self.bytes += 4 * a.size
        self.cuerpo.append(f'{nombre} = _tabla("{_b64(a)}")')

    def i16(self, nombre: str, valores) -> None:
        a = np.asarray(valores, np.int64).ravel()
        if a.size and (a.min() < -32768 or a.max() > 32767):
            raise ErrorExportacion(self.e.t("error.no_cabe"))
        self.bytes += 2 * a.size
        self.cuerpo.append(f'{nombre} = _tabla("{_b64(a, "<i2")}", "h")')

    # --- rasgos ----------------------------------------------------------------------------
    def rasgos(self) -> None:
        r = self.m["rasgos"]
        if r["tipo"] == "vector":
            self.cuerpo.append("COLUMNAS = (" + ", ".join(_cadena(c) for c in r["columnas"]) + ",)")
            self.f32("_MEDIA", self.tabla(r["media"]))
            self.f32("_ESCALA", self.tabla(r["escala"]))
            self.cuerpo.append("_ERROR_FILA = " + _cadena(self.e.t(
                "modulo.error_fila", n=len(r["columnas"]), columnas=", ".join(r["columnas"]))))
            self.cuerpo.append(self.exp.recurso("nucleo_numeros.py").read_text(encoding="utf-8"))
            self.cuerpo.append("_rasgos = leer_fila")
        elif r["tipo"] == "bolsa":
            voc = list(r["vocabulario"])
            if any(" " in w for w in voc):
                raise ErrorExportacion(self.e.t("error.no_admitido"))
            texto = " ".join(voc)
            self.bytes += len(texto.encode()) + 16 * len(voc)
            self.cuerpo.append(f"_VOCABULARIO = {_cadena(texto)}")
            self.cuerpo.append("_INDICE = {p: i for i, p in enumerate(_VOCABULARIO.split())}")
            idf = self.tabla(r["idf"]) if r.get("idf") is not None else None
            if idf is not None:
                self.f32("_IDF", idf)
            self.cuerpo.append(self.exp.recurso("nucleo_texto.py").read_text(encoding="utf-8"))
            self.cuerpo += [
                "",
                "def _rasgos(texto):",
                "    cuenta = {}",
                "    for p in tokenizar(str(texto)):",
                "        i = _INDICE.get(p)",
                "        if i is not None:",
                "            cuenta[i] = cuenta.get(i, 0) + 1",
            ]
            if idf is not None:
                self.cuerpo.append("    cuenta = {i: v * _IDF[i] for i, v in cuenta.items()}")
            if r.get("norma_l2"):
                self.cuerpo += ["    n = math.sqrt(sum(v * v for v in cuenta.values()))",
                                "    if n > 0:",
                                "        cuenta = {i: v / n for i, v in cuenta.items()}"]
            self.cuerpo.append("    return cuenta")
        else:
            raise ErrorExportacion(self.e.t("error.no_admitido"))

    # --- red de capas densas -----------------------------------------------------------------
    def red(self) -> None:
        red = self.m.get("red")
        lineas = ["", "def _red(x):"]
        if not red:
            lineas.append("    return x")
            self.cuerpo += lineas
            return
        nombres = ["x"]
        for k, n in enumerate(red["nodos"], start=1):
            if len(n["x"]) != 1 or n["op"] not in ("densa", "act", "forma"):
                raise ErrorExportacion(self.e.t("error.no_admitido"))
            entrada = nombres[n["x"][0]]
            act = n.get("act") or None
            if act == "lineal":
                act = None
            if n["op"] == "densa":
                w = self.tabla(n["w"]).astype(np.float32)
                if w.ndim != 2:
                    raise ErrorExportacion(self.e.t("error.no_admitido"))
                self.f32(f"_C{k}_W", w)
                b = None
                if n.get("b") is not None:
                    self.f32(f"_C{k}_B", self.tabla(n["b"]))
                    b = f"_C{k}_B"
                lineas.append(f"    y{k} = _densa({entrada}, _C{k}_W, {b}, {w.shape[1]}, {act!r})")
            elif act:
                lineas.append(f"    y{k} = _activar(list({entrada}), {act!r})")
            else:
                lineas.append(f"    y{k} = {entrada}")
            nombres.append(f"y{k}")
        lineas.append(f"    return {nombres[-1]}")
        self.cuerpo += lineas

    # --- cabeza ------------------------------------------------------------------------------
    def cabeza(self) -> None:
        c, nc = self.m["cabeza"], len(self.m["clases"])
        t = c["tipo"]
        lineas = ["", "def _cabeza(x):"]
        if t == "ninguna":
            lineas.append("    return list(x)")
        elif t == "lineal":
            self.f32("_LIN_W", self.tabla(c["w"]))
            self.f32("_LIN_B", self.tabla(c["b"]))
            lineas += ["    z = list(_LIN_B)",
                       "    pares = x.items() if isinstance(x, dict) else enumerate(x)",
                       "    for i, v in pares:",
                       "        if v == 0:",
                       "            continue",
                       f"        base = i * {nc}",
                       f"        for k in range({nc}):",
                       "            z[k] += v * _LIN_W[base + k]",
                       "    return _softmax(z)"]
        elif t == "knn" and c.get("metrica") == "euclidea":
            memoria = self.tabla(c["memoria"]).astype(np.float32)
            n, d = memoria.shape
            self.f32("_MEMORIA", memoria)
            self.i16("_ETIQUETAS", self.tabla(c["etiquetas"]))
            k = min(int(c["k"]), n)
            lineas += [f"    mejores = []                      # los {k} ejemplos más cercanos: (distancia, número)",
                       f"    for j in range({n}):",
                       f"        base = j * {d}",
                       "        s = 0.0",
                       f"        for i in range({d}):",
                       "            e = _MEMORIA[base + i] - x[i]",
                       "            s += e * e",
                       "        mejores.append((math.sqrt(s), j))",
                       "        mejores.sort()",
                       f"        if len(mejores) > {k}:",
                       "            mejores.pop()",
                       f"    p = [0.0] * {nc}",
                       "    for dist, j in mejores:",
                       "        p[_ETIQUETAS[j]] += 1 / (dist + 1e-6)",
                       "    s = sum(p)",
                       "    return [v / s for v in p]"]
        elif t == "bosque":
            lineas = self.bosque(c, nc)
        else:
            raise ErrorExportacion(self.e.t("error.no_admitido"))
        self.cuerpo += lineas

    def bosque(self, c: dict, nc: int) -> list[str]:
        vistas = [int(v) for v in self.tabla(c["clases_vistas"]).ravel()]
        nv = len(vistas)
        arboles = []
        for a in c["arboles"]:
            izq, der = self.tabla(a["izq"]).astype(int), self.tabla(a["der"]).astype(int)
            rasgo, umbral = self.tabla(a["rasgo"]).astype(int), self.tabla(a["umbral"]).astype(np.float32)
            valor = np.asarray(self.tabla(a["valor"]), np.float32).reshape(len(izq), -1)
            arboles.append((izq, der, rasgo, umbral, valor))
        preguntas = sum(int((x[0] >= 0).sum()) for x in arboles)
        hojas: dict[bytes, int] = {}

        def hoja(v) -> int:
            return hojas.setdefault(np.asarray(v, np.float32).tobytes(), len(hojas))

        columnas = self.m["rasgos"].get("columnas")
        r = self.m["rasgos"]
        if columnas:
            media, escala = self.tabla(r["media"]), self.tabla(r["escala"])
        lineas: list[str] = []
        maximo = int(os.environ.get("EMML_MP_MAX_PREGUNTAS", MAX_PREGUNTAS_CODIGO))   # variable: para pruebas
        if preguntas <= maximo:
            # Cada árbol, como preguntas.
            for n, (izq, der, rasgo, umbral, valor) in enumerate(arboles, start=1):
                lineas += ["", f"def _arbol{n}(x):"]

                def nodo(j, sangria, izq=izq, der=der, rasgo=rasgo, umbral=umbral, valor=valor):
                    s = "    " * sangria
                    if izq[j] < 0:
                        k = int(np.argmax(valor[j]))
                        nombre = self.m["clases"][vistas[k]]
                        lineas.append(f"{s}return {hoja(valor[j]) * nv}   # {nombre} ({valor[j][k]:.0%})")
                        return
                    f, u = int(rasgo[j]), float(umbral[j])
                    nota = ""
                    if columnas:
                        nota = f"   # {columnas[f]} <= {u * float(escala[f]) + float(media[f]):.6g}"
                    self.bytes += 24
                    lineas.append(f"{s}if x[{f}] <= {_num(u)}:{nota}")
                    nodo(int(izq[j]), sangria + 1)
                    lineas.append(f"{s}else:")
                    nodo(int(der[j]), sangria + 1)

                nodo(0, 1)
            lineas += ["", "_ARBOLES = (" + ", ".join(f"_arbol{n}" for n in range(1, len(arboles) + 1)) + ",)"]
            recorrer = ["        h = arbol(x)"]
        else:
            # Muchos árboles: tablas. Hijo negativo = hoja (-1 - número de hoja).
            hijos_i, hijos_d, rasgos, umbrales, desde = [], [], [], [], []
            for izq, der, rasgo, umbral, valor in arboles:
                base = len(hijos_i)
                desde.append(base)
                for j in range(len(izq)):
                    if izq[j] < 0:
                        hijos_i.append(-1 - hoja(valor[j]))
                        hijos_d.append(0)
                        rasgos.append(0)
                        umbrales.append(0.0)
                    else:
                        hijos_i.append(int(izq[j]))
                        hijos_d.append(int(der[j]))
                        rasgos.append(int(rasgo[j]))
                        umbrales.append(float(umbral[j]))
            self.i16("_IZQ", hijos_i)
            self.i16("_DER", hijos_d)
            self.i16("_RASGO", rasgos)
            self.f32("_UMBRAL", umbrales)
            self.cuerpo.append("_DESDE = (" + ", ".join(map(str, desde)) + ",)")
            lineas += ["", "def _arbol_tabla(base, x):",
                       "    j = 0",
                       "    while _IZQ[base + j] >= 0:",
                       "        i = base + j",
                       "        j = _IZQ[i] if x[_RASGO[i]] <= _UMBRAL[i] else _DER[i]",
                       f"    return (-1 - _IZQ[base + j]) * {nv}",
                       "",
                       "_ARBOLES = _DESDE"]
            recorrer = ["        h = _arbol_tabla(arbol, x)"]
        valores = np.zeros((max(len(hojas), 1), nv), np.float32)
        for clave, h in hojas.items():
            valores[h] = np.frombuffer(clave, np.float32)
        self.f32("_HOJAS", valores)
        return lineas + ["", "def _cabeza(x):",
                         f"    parcial = [0.0] * {nv}",
                         "    for arbol in _ARBOLES:",
                         *recorrer,
                         f"        for c in range({nv}):",
                         "            parcial[c] += _HOJAS[h + c]",
                         f"    p = [0.0] * {nc}",
                         *[f"    p[{v}] = parcial[{k}] / {len(arboles)}" for k, v in enumerate(vistas)],
                         "    return p"]

    # --- todo --------------------------------------------------------------------------------
    def escribir(self, cabecera: list[str]) -> str:
        m = self.m
        self.cuerpo += ["import math", "from array import array", "from binascii import a2b_base64", "",
                        "CLASES = (" + ", ".join(_cadena(c) for c in m["clases"]) + ",)",
                        f"TIPO = {m['tipo']!r}",
                        self.exp.recurso("nucleo.py").read_text(encoding="utf-8")]
        self.rasgos()
        self.red()
        self.cabeza()
        self.cuerpo += [
            "",
            "def probabilidades(entrada):",
            '    """Probabilidad de cada clase (de 0 a 1), en el orden de CLASES."""',
            "    return _cabeza(_red(_rasgos(entrada)))",
            "",
            "def predecir(entrada):",
            '    """(clase, confianza de 0 a 1, diccionario con la confianza de cada clase)."""',
            "    p = probabilidades(entrada)",
            "    mejor = 0",
            "    for i in range(1, len(p)):",
            "        if p[i] > p[mejor]:",
            "            mejor = i",
            "    return CLASES[mejor], p[mejor], {CLASES[i]: p[i] for i in range(len(p))}",
        ]
        if self.bytes > LIMITE_BYTES:
            raise ErrorExportacion(self.e.t("error.no_cabe", kb=round(self.bytes / 1024),
                                            limite=round(LIMITE_BYTES / 1024)))
        return "\n".join(cabecera + self.cuerpo) + "\n"


def emlearn_csv(m: dict, motor) -> str:
    """Árboles en el formato .csv que carga emlearn_trees.load_model (hoja = clase más votada)."""
    c = m["cabeza"]
    tabla = (lambda d: motor.tabla(d) if isinstance(d, dict) else np.asarray(d))
    vistas = [int(v) for v in tabla(c["clases_vistas"]).ravel()]
    nodos, raices, hojas = [], [], []
    for a in c["arboles"]:
        izq, der = tabla(a["izq"]).astype(int), tabla(a["der"]).astype(int)
        rasgo, umbral = tabla(a["rasgo"]).astype(int), tabla(a["umbral"]).astype(np.float64)
        valor = np.asarray(tabla(a["valor"]), np.float32).reshape(len(izq), -1)
        internos = [j for j in range(len(izq)) if izq[j] >= 0]
        if not internos:      # árbol de una sola hoja: una pregunta que siempre da lo mismo
            internos = [0]
        pos = {j: len(nodos) + k for k, j in enumerate(internos)}
        raices.append(len(nodos))

        def hijo(j, desde):
            if izq[j] < 0:
                clase = vistas[int(np.argmax(valor[j]))]
                if clase not in hojas:
                    hojas.append(clase)
                return -1 - hojas.index(clase)
            return pos[j] - desde      # emlearn guarda los hijos relativos al nodo

        for j in internos:
            p = pos[j]
            if izq[j] < 0:
                h = hijo(j, p)
                nodos.append((0, 32767, h, h))
                continue
            # x <= u  <=>  x*E < floor(u*E) + 1 (enteros); emlearn pregunta «valor < umbral».
            u = int(np.floor(umbral[j] * ESCALA_EMLEARN)) + 1
            u = max(-32768, min(32767, u))
            nodos.append((int(rasgo[j]), u, hijo(int(izq[j]), p), hijo(int(der[j]), p)))
    lineas = [f"f,{int(m['rasgos']['dimension'])}", f"c,{len(m['clases'])}"]
    lineas += [f"l,{h}" for h in hojas]
    lineas += [f"r,{r}" for r in raices]
    lineas += [f"n,{f},{u}.0,{i},{d}" for f, u, i, d in nodos]
    return "\n".join(lineas) + "\n", len(nodos), len(raices), len(hojas)


class Exportador(Base):
    def exportar(self, e):
        t, m = e.t, e.modelo
        nombre = e.nombre_archivo
        motor = _motor_py()
        variante = e.opciones.get("motor", "python") if m["tipo"] == "numeros" else "python"
        columnas = m["rasgos"].get("columnas") or []
        variables = {"proyecto": e.nombre, "nombre": nombre, "clases": ", ".join(m["clases"]),
                     "columnas": ", ".join(columnas), "n": str(len(columnas))}
        cabecera = [f"# {t('modulo.titulo', **variables)}",
                    f"# {t('modulo.uso', **variables)}",
                    "#", f"#   import {nombre}", f"#   clase, confianza, confianzas = {nombre}.predecir(...)", "#",
                    "# " + t("modulo.licencia"), ""]
        archivos = {}
        if variante == "emlearn":
            if m["cabeza"]["tipo"] != "bosque" or m.get("red"):
                raise ErrorExportacion(t("error.emlearn_solo_arboles"))
            csv, n_nodos, n_arboles, n_hojas = emlearn_csv(m, motor)
            archivos[f"{nombre}.csv"] = csv
            g = Modulo(self, e, motor)
            g.cuerpo += ["import emlearn_trees", "from array import array", "from binascii import a2b_base64", "",
                         "CLASES = (" + ", ".join(_cadena(c) for c in m["clases"]) + ",)",
                         "TIPO = 'numeros'",
                         self.recurso("nucleo.py").read_text(encoding="utf-8").split("def _softmax")[0]]
            g.cuerpo.insert(0, "import math")
            g.rasgos()
            g.cuerpo += ["",
                         f"_modelo = emlearn_trees.new({n_arboles}, {n_nodos}, {n_hojas})",
                         f"with open({_cadena(nombre + '.csv')}) as _f:",
                         "    emlearn_trees.load_model(_modelo, _f)",
                         f"_x = array('h', [0] * {len(columnas)})",
                         "_salida = array('f', [0.0] * len(CLASES))",
                         "",
                         "def probabilidades(entrada):",
                         '    """Votos de los árboles para cada clase (de 0 a 1), en el orden de CLASES."""',
                         "    x = _rasgos(entrada)",
                         "    for i in range(len(x)):",
                         f"        _x[i] = max(-32768, min(32767, int(math.floor(x[i] * {ESCALA_EMLEARN} + 0.5))))",
                         "    _modelo.predict(_x, _salida)",
                         "    return list(_salida)",
                         "",
                         "def predecir(entrada):",
                         "    p = probabilidades(entrada)",
                         "    mejor = 0",
                         "    for i in range(1, len(p)):",
                         "        if p[i] > p[mejor]:",
                         "            mejor = i",
                         "    return CLASES[mejor], p[mejor], {CLASES[i]: p[i] for i in range(len(p))}"]
            modulo = "\n".join(cabecera + g.cuerpo) + "\n"
        else:
            modulo = Modulo(self, e, motor).escribir(cabecera)
        archivos[f"{nombre}.py"] = modulo
        e.avance(1, 3, "empaquetando")
        archivos["main.py"] = self._plantilla(f"main_{m['tipo']}.py", t, variables)
        leeme = [t("leeme", **variables), t("leeme_thonny", **variables), t(f"leeme_{m['tipo']}", **variables)]
        if variante == "emlearn":
            leeme.append(t("leeme_emlearn", **variables))
        archivos["LEEME.md"] = "\n\n".join(leeme) + "\n\n" + e.resumen() + "\n"
        ruta = e.salida / f"{nombre}_micropython.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for n, contenido in archivos.items():
                z.writestr(f"{nombre}_micropython/{n}", contenido)
        e.avance(2, 3, "empaquetando")
        return ruta

    def _plantilla(self, archivo: str, t, variables: dict) -> str:
        import re

        s = self.recurso(archivo).read_text(encoding="utf-8")
        s = re.sub(r"\{\{=(\w+)\}\}", lambda x: str(variables[x.group(1)]), s)
        return re.sub(r"\{\{([\w.]+)\}\}", lambda x: t(x.group(1), **variables), s)
