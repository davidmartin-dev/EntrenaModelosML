# --- Medida: EntrenaModelosML usa estas mismas cuentas con el modelo. No las cambies. ---
import math, time
import {{modulos}}

# Nombre, resumen, si es rápida y formas de leerla (objeto, función, argumentos).
SENALES = (
{{senales}}
)
_funciones = [None] * len(SENALES)


def _funcion(forma):
    objeto, nombre, datos = forma
    dueno = globals()[objeto] if objeto in ("cyberpi", "mbot2") else getattr(mbuild, objeto)
    f = getattr(dueno, nombre)
    return lambda: float(f(*datos))


def preparar(k):
    # Busca cómo leer la señal k y devuelve su valor. Un sensor que falta da 0, igual que uno que mide 0:
    # con 0 se prueban las demás formas. None si ninguna funciona.
    sirve = valor = None
    for forma in SENALES[k][3]:
        try:
            f = _funcion(forma)
            v = f()
        except Exception:
            continue
        if sirve is None or v:
            sirve, valor = f, v
        if v:
            break
    _funciones[k] = sirve
    return valor


def _resumir(modo, v):
    media = sum(v) / len(v)
    if modo == "media":
        return [media]
    if modo == "max":
        return [max(v)]
    if modo == "ultimo":
        return [v[-1]]
    if modo == "media_max":
        return [media, max(v)]
    var = sum(abs(a - media) for a in v) / len(v)
    return [media, var] if modo == "media_var" else [media, var, min(v), max(v)]


def medir():
    # Un segundo de lecturas: una fila con dos decimales como mucho.
    rapidas = [k for k in range(len(SENALES)) if SENALES[k][2]]
    lentas = [k for k in range(len(SENALES)) if not SENALES[k][2]]
    v = [[] for _ in SENALES]
    t0 = time.ticks_ms()
    i = 0
    while i < len(lentas) or (i < 50 and time.ticks_diff(time.ticks_ms(), t0) < 1000):
        for k in rapidas:
            if SENALES[k][3]:
                v[k].append(_funciones[k]())
            else:
                v[k].append(math.sqrt(v[k - 3][-1] ** 2 + v[k - 2][-1] ** 2 + v[k - 1][-1] ** 2))
        if lentas:
            k = lentas[i % len(lentas)]
            v[k].append(_funciones[k]())
        i += 1
        time.sleep(max(1, i * 20 - time.ticks_diff(time.ticks_ms(), t0)) / 1000)
    return [round(x, 2) for k in range(len(SENALES)) for x in _resumir(SENALES[k][1], v[k])]
# --- Fin de la medida ---
