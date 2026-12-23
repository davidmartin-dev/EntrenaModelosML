# --- Cuentas comunes (EntrenaModelosML, licencia MIT) ---------------------------------------
# Las mismas que el motor de la plataforma (motor.py), en Python puro para MicroPython.

def _tabla(b64, tipo="f"):
    return array(tipo, a2b_base64(b64))


def _softmax(z):
    m = max(z)
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


def _densa(x, w, b, n_salida, act):
    y = list(b) if b is not None else [0.0] * n_salida
    for e in range(len(x)):
        v = x[e]
        if v == 0.0:
            continue
        base = e * n_salida
        for k in range(n_salida):
            y[k] += v * w[base + k]
    return _activar(y, act)


def _activar(y, act):
    if act == "relu":
        y = [v if v > 0 else 0.0 for v in y]
    elif act == "softmax":
        y = _softmax(y)
    elif act == "sigmoide":
        y = [1 / (1 + math.exp(-v)) for v in y]
    elif act == "tanh":
        y = [math.tanh(v) for v in y]
    elif act == "relu6":
        y = [min(max(v, 0.0), 6.0) for v in y]
    return y
