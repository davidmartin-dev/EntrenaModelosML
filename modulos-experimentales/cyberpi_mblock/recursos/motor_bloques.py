import math, time
from array import array
try:
    import ujson as json
    from ubinascii import a2b_base64
except ImportError:
    import json
    from binascii import a2b_base64

RESUMENES = {{resumenes}}
# Sensor, si lleva número en la cadena y sus señales: nombre, resumen, si es rápida y formas de leerla.
SENSORES = (
{{sensores}}
)
SENALES = ()
_funciones = []
{{medida}}


def linea(texto):
    cyberpi.console.println(texto)


def titulo(texto):
    cyberpi.console.clear()
    cyberpi.console.set_font(12)
    linea(texto)


def numero(v):
    return "%d" % v if v == int(v) else "%.2f" % v


_modelo = None
_tablas = []
CLASES = []
NOMBRES = []
COLUMNAS = []
_probabilidades = []
_fila = []
_clase = "?"
_anterior = ""
_minima = 60
_envio = 0


def _activar(y, act):
    if act == "relu":
        return [v if v > 0 else 0.0 for v in y]
    if act == "softmax":
        m = max(y)
        e = [math.exp(v - m) for v in y]
        s = sum(e)
        return [v / s for v in e]
    if act == "sigmoide":
        return [1 / (1 + math.exp(-v)) for v in y]
    if act == "tanh":
        return [math.tanh(v) for v in y]
    if act == "relu6":
        return [min(max(v, 0.0), 6.0) for v in y]
    return y


def _densa(x, w, b, salidas, act):
    y = list(b) if b else [0.0] * salidas
    for e in range(len(x)):
        v = x[e]
        if v:
            base = e * salidas
            for k in range(salidas):
                y[k] += v * w[base + k]
    return _activar(y, act)


def _bosque(fila):
    raices, izq, der, rasgo, limite, hojas = _tablas
    vistas = _modelo["v"]
    x = [round(v * 100) for v in fila]
    suma = [0.0] * len(vistas)
    for j in raices:
        while j >= 0:
            h = izq[j] if x[rasgo[j]] <= limite[j] else der[j]
            j = h if h < 0 else j + h
        h = (-1 - j) * len(vistas)
        for c in range(len(vistas)):
            suma[c] += hojas[h + c]
    p = [0.0] * len(CLASES)
    for c in range(len(vistas)):
        p[vistas[c]] = suma[c] / len(raices)
    return p


def _vecinos(x, memoria, etiquetas, k):
    d = len(x)
    mejores = []
    for j in range(len(etiquetas)):
        base = j * d
        s = 0.0
        for i in range(d):
            e = memoria[base + i] - x[i]
            s += e * e
        mejores.append((math.sqrt(s), j))
        mejores.sort()
        if len(mejores) > k:
            mejores.pop()
    p = [0.0] * len(CLASES)
    for s, j in mejores:
        p[etiquetas[j]] += 1 / (s + 1e-6)
    s = sum(p)
    return [v / s for v in p]


def probabilidades(fila):
    if _modelo["k"] == "bosque":
        return _bosque(fila)
    media, escala = _tablas[:2]
    y = [[(fila[i] - media[i]) / escala[i] for i in range(len(fila))]]
    for x, w, b, salidas, act in _modelo["r"]:
        y.append(_activar(y[x], act) if w is None else
                 _densa(y[x], _tablas[w], None if b is None else _tablas[b], salidas, act))
    if _modelo["k"] == "vecinos":
        return _vecinos(y[-1], _tablas[_modelo["m"]], _tablas[_modelo["e"]], _modelo["q"])
    return y[-1]


def _leer(texto):
    global _modelo, _tablas, CLASES, NOMBRES, COLUMNAS, SENALES, _funciones, mbuild, mbot2
    texto = "".join(texto.split())
    if texto[:5] != "EMML1":
        raise ValueError("EMML1")
    datos = a2b_base64(texto[5:])
    i = datos.find(b"\n")
    m = json.loads(datos[:i].decode())
    i += 1
    _tablas = []
    for tipo, n in m["t"]:
        n *= (4 if tipo in "if" else 2 if tipo == "h" else 1)
        _tablas.append(array(tipo, datos[i:i + n]))
        i += n
    if i != len(datos):
        raise ValueError(i)
    senales = []
    COLUMNAS = []
    for trozo in m["s"].split(","):
        nombre, _, n = trozo.partition(":")
        for s in SENSORES:
            if s[0] == nombre:
                break
        else:
            raise ValueError(nombre)
        for k in range(1, int(n or 1) + 1):
            final = "" if k == 1 else "_%d" % k
            for x in s[2]:
                senales.append((x[0] + final, x[1], x[2],
                                [(f[0], f[1], f[2] + (k,)) if s[1] else f for f in x[3]]))
                for r in RESUMENES:
                    if r[0] == x[1]:
                        COLUMNAS += [x[0] + r2 + final for r2 in r[1]]
    usados = [f[0] for x in senales for f in x[3]]
    if [x for x in usados if x not in ("cyberpi", "mbot2")]:
        mbuild = __import__("mbuild")
    if "mbot2" in usados:
        mbot2 = __import__("mbot2")
    SENALES = senales
    _funciones = [None] * len(senales)
    CLASES = m["c"]
    NOMBRES = m.get("n", CLASES)
    if "smart_camera" in usados:
        mbuild.smart_camera.set_mode("color", 1)
    _modelo = m


def usar(texto):
    # Lee el modelo y espera hasta que todos sus sensores respondan.
    try:
        _leer(texto)
    except Exception as error:
        titulo({{t.pantalla_pega}})
        linea(repr(error))
        return
    while True:
        fallan = [SENALES[k][0] for k in range(len(SENALES)) if SENALES[k][3] and preparar(k) is None]
        if not fallan:
            return
        titulo({{t.pantalla_falla}})
        for x in fallan[:6]:
            linea(x)
        time.sleep(1)


def decidir():
    global _clase, _anterior, _probabilidades, _fila
    if _modelo is None:
        time.sleep(1)
        return
    _fila = medir()
    p = probabilidades(_fila)
    _anterior = _clase if _probabilidades else ""
    _probabilidades = p
    mejor = p.index(max(p))
    _clase = CLASES[mejor] if round(p[mejor] * 100) >= _minima else "?"


def _cual(nombre):
    # Vale el nombre con tildes o sin ellas, en mayúsculas o minúsculas.
    nombre = str(nombre).strip().lower()
    for i in range(len(CLASES)):
        if nombre in (CLASES[i].lower(), NOMBRES[i].lower()):
            return i
    return -1


def es(nombre):
    if not _probabilidades:
        return False
    if str(nombre).strip() == "?":
        return _clase == "?"
    i = _cual(nombre)
    return i >= 0 and CLASES[i] == _clase


def empieza(nombre):
    return es(nombre) and _clase != _anterior


def clase():
    return _clase


def porcentaje(nombre):
    i = _cual(nombre)
    return round(_probabilidades[i] * 100) if i >= 0 and _probabilidades else 0


def seguridad():
    return round(max(_probabilidades) * 100) if _probabilidades else 0


def valor(columna):
    columna = str(columna).strip()
    return _fila[COLUMNAS.index(columna)] if _fila and columna in COLUMNAS else 0


def minima(n):
    global _minima
    _minima = float(n)


def mostrar():
    if not _probabilidades:
        return
    p = _probabilidades
    titulo(_clase if _clase != "?" else {{t.pantalla_no_lo_se}})
    linea("")
    for i in sorted(range(len(p)), key=lambda i: -p[i])[:5]:
        linea("%s %d%%" % (CLASES[i], round(p[i] * 100)))


def enviar():
    # Para lector.html: la clase del modelo, aunque no llegue a la seguridad, y lo que se ha medido.
    global _envio
    if not _fila:
        return
    _envio = (_envio or time.ticks_us()) + 1
    p = _probabilidades
    print("EMML|%x|0|%s" % (_envio, ",".join(["clase"] + COLUMNAS)))
    print("EMML|%x|1|%s" % (_envio, ",".join([CLASES[p.index(max(p))]] + [numero(v) for v in _fila])))
