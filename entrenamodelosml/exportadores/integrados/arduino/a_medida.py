"""Generador «a medida» (2.0, fase 3), al estilo de emlearn: escribe en C++ el cálculo de cada modelo
en lugar de recorrer tablas con un intérprete genérico.

- Árboles y bosques: cada árbol es una función con sus preguntas como ``if/else``. Las hojas
  iguales se guardan una sola vez. En los modelos de números, cada pregunta lleva un comentario con
  el nombre de la columna y el umbral en sus unidades («// pico <= 15.04»).
- Redes densas y cabezas lineales: una función por capa con sus tamaños fijos y los pesos en
  ``const`` (en la memoria flash).

Las cuentas son las mismas, y en el mismo orden, que las del generador genérico (emml_nucleo.h), así
que da las mismas probabilidades que el servidor. Lo que no sabe escribir (convoluciones, SVM,
k vecinos, TensorFlow Lite) se queda con el generador genérico.
"""

from __future__ import annotations

import numpy as np

ACTIVACIONES = {None: "", "lineal": "", "relu": "RELU", "relu6": "RELU6", "sigmoide": "SIGMOIDE",
                "tanh": "TANH", "softmax": "SOFTMAX"}
MAX_NODOS = 60_000        # más preguntas que esto harían un programa enorme: mejor el genérico


def admite(m: dict) -> bool:
    """¿Sabe escribir a medida la red y la cabeza de este modelo?"""
    if m.get("tflite") or m["rasgos"]["tipo"] == "bolsa":
        return False
    if m.get("red"):
        for n in m["red"]["nodos"]:
            if n["op"] not in ("densa", "act", "forma") or n.get("act") not in ACTIVACIONES:
                return False
            if len(n["x"]) != 1:
                return False
    c = m["cabeza"]
    if c["tipo"] == "bosque":
        return sum(_nodos(a["izq"]) for a in c["arboles"]) <= MAX_NODOS
    return c["tipo"] in ("ninguna", "lineal")


def _nodos(t) -> int:
    return int(np.prod(t["forma"])) if isinstance(t, dict) else len(t)


class AMedida:
    """Añade al Generador (g) las tablas y el código de ``modeloAMedida(x, prob)``."""

    def __init__(self, g, motor, m: dict, num):
        self.g, self.motor, self.m, self.num = g, motor, m, num
        self.codigo: list[str] = []
        r = m["rasgos"]
        self.columnas = r.get("columnas") if r["tipo"] == "vector" else None
        if self.columnas:
            self.media = motor.tabla(r["media"])
            self.escala = motor.tabla(r["escala"])

    def tabla(self, d):
        return self.motor.tabla(d) if isinstance(d, dict) else np.asarray(d)

    # --- red de capas densas ----------------------------------------------------------------
    def red(self) -> tuple[str, int]:
        """Escribe una función por capa; devuelve (llamadas, tamaño de la salida)."""
        nodos = self.m["red"]["nodos"]
        tam = int(np.prod(self.m["red"]["entrada"]))
        tams = [tam]
        llamadas, nombres = [], ["x"]
        for k, n in enumerate(nodos, start=1):
            entrada = nombres[n["x"][0]]
            nin = tams[n["x"][0]]
            if n["op"] == "densa":
                w = self.tabla(n["w"]).astype(np.float32)
                if w.ndim != 2 or w.shape[0] != nin:
                    raise ValueError("capa densa sobre algo que no es un vector")
                nout = w.shape[1]
                self.g.floats(f"EMML_C{k}_W", w)
                b = n.get("b")
                if b is not None:
                    self.g.floats(f"EMML_C{k}_B", self.tabla(b))
                act = ACTIVACIONES[n.get("act")]
                cuerpo = [f"// Capa {k}: {nin} entradas, {nout} salidas" + (f", {n['act']}" if act else ""),
                          f"static void capa{k}(const float* x, float* y) {{",
                          f"  for (int k = 0; k < {nout}; k++) y[k] = {f'EMML_C{k}_B[k]' if b is not None else '0.0f'};",
                          f"  for (int e = 0; e < {nin}; e++) {{",
                          "    const float v = x[e];",
                          "    if (v == 0.0f) continue;",
                          f"    const float* q = EMML_C{k}_W + e * {nout};",
                          f"    for (int k = 0; k < {nout}; k++) y[k] += v * q[k];",
                          "  }"]
                if act == "RELU":
                    cuerpo.append(f"  for (int k = 0; k < {nout}; k++) if (y[k] < 0) y[k] = 0;")
                elif act:
                    cuerpo.append(f"  activar(y, 1, {nout}, {act});")
                cuerpo.append("}")
                self.codigo += cuerpo + [""]
                llamadas += [f"  static float b{k}[{nout}];", f"  capa{k}({entrada}, b{k});"]
                nombres.append(f"b{k}")
                tams.append(nout)
            else:   # act o forma sobre un vector
                act = ACTIVACIONES[n.get("act")]
                if act:
                    llamadas += [f"  static float b{k}[{nin}];", f"  memcpy(b{k}, {entrada}, sizeof(float) * {nin});",
                                 f"  activar(b{k}, 1, {nin}, {act});"]
                    nombres.append(f"b{k}")
                else:
                    nombres.append(entrada)
                tams.append(nin)
        self.salida_red = nombres[-1]
        return "\n".join(llamadas), tams[-1]

    # --- árboles ----------------------------------------------------------------------------
    def bosque(self, c: dict, entrada: str) -> list[str]:
        vistas = [int(v) for v in self.tabla(c["clases_vistas"]).ravel()]
        nv = len(vistas)
        hojas: dict[tuple, int] = {}
        for i, a in enumerate(c["arboles"], start=1):
            izq, der = self.tabla(a["izq"]), self.tabla(a["der"])
            rasgo, umbral = self.tabla(a["rasgo"]), self.tabla(a["umbral"]).astype(np.float32)
            valor = np.asarray(self.tabla(a["valor"]), np.float32).reshape(len(izq), -1)
            lineas = [f"// Árbol {i} de {len(c['arboles'])}", f"static const float* arbol{i}(const float* x) {{"]

            def nodo(j: int, sangria: int):
                s = "  " * sangria
                if izq[j] < 0:
                    clave = tuple(np.float32(v).tobytes() for v in valor[j])
                    h = hojas.setdefault(clave, len(hojas))
                    k = int(np.argmax(valor[j]))
                    nombre = self.m["clases"][vistas[k]].replace("\n", " ")
                    lineas.append(f"{s}return EMML_HOJAS + {h * nv};   // {nombre} ({valor[j][k]:.0%})")
                    return
                f, u = int(rasgo[j]), float(umbral[j])
                nota = ""
                if self.columnas:
                    original = u * float(self.escala[f]) + float(self.media[f])
                    nota = f"   // {self.columnas[f]} <= {original:.6g}"
                self.g.bytes += 10      # código de una pregunta (unos 10 bytes en ARM y en Xtensa)
                lineas.append(f"{s}if (x[{f}] <= {self.num(u)}) {{{nota}")
                nodo(int(izq[j]), sangria + 1)
                lineas.append(f"{s}}} else {{")
                nodo(int(der[j]), sangria + 1)
                lineas.append(f"{s}}}")

            nodo(0, 1)
            lineas += ["}", ""]
            self.codigo += lineas
        valores = np.zeros((len(hojas), nv), np.float32)
        for clave, h in hojas.items():
            valores[h] = [np.frombuffer(b, np.float32)[0] for b in clave]
        self.g.floats("EMML_HOJAS", valores)
        n = len(c["arboles"])
        self.g.macro("EMML_HOJAS_DISTINTAS", len(hojas))
        cuerpo = [f"  float parcial[{nv}] = {{0}};", "  const float* v;"]
        for i in range(1, n + 1):
            cuerpo.append(f"  v = arbol{i}({entrada});")
            cuerpo.append(f"  for (int c = 0; c < {nv}; c++) parcial[c] += v[c];")
        cuerpo.append("  for (int c = 0; c < EMML_CLASES; c++) prob[c] = 0;")
        cuerpo += [f"  prob[{v}] = parcial[{k}] / {n};" for k, v in enumerate(vistas)]
        return cuerpo

    # --- todo ---------------------------------------------------------------------------
    def escribir(self) -> None:
        m, g = self.m, self.g
        cuerpo, entrada = [], "x"
        if m.get("red"):
            llamadas, salida = self.red()
            cuerpo.append(llamadas)
            entrada = self.salida_red
        c = m["cabeza"]
        if c["tipo"] == "ninguna":
            cuerpo.append(f"  for (int c = 0; c < EMML_CLASES; c++) prob[c] = {entrada}[c];")
        elif c["tipo"] == "lineal":
            w = self.tabla(c["w"]).astype(np.float32)
            g.floats("EMML_LIN_W", w)
            g.floats("EMML_LIN_B", self.tabla(c["b"]))
            cuerpo += ["  for (int k = 0; k < EMML_CLASES; k++) prob[k] = EMML_LIN_B[k];",
                       f"  for (int e = 0; e < {w.shape[0]}; e++) {{",
                       f"    const float v = {entrada}[e];",
                       "    if (v == 0.0f) continue;",
                       "    const float* q = EMML_LIN_W + e * EMML_CLASES;",
                       "    for (int k = 0; k < EMML_CLASES; k++) prob[k] += v * q[k];",
                       "  }",
                       "  activar(prob, 1, EMML_CLASES, SOFTMAX);"]
        else:
            cuerpo += self.bosque(c, entrada)
        g.macro("EMML_A_MEDIDA", 1)
        g.codigo += ["namespace emml {", "// --- Modelo a medida (generado para este modelo) ---", "",
                     *self.codigo,
                     "// Las probabilidades de cada clase a partir de los rasgos.",
                     "static void modeloAMedida(const float* x, float* prob) {", *cuerpo, "}",
                     "}  // namespace emml"]
