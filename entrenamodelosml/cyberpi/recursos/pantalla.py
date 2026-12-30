CAMARA = {{camara}}


def linea(texto):
    cyberpi.console.println(texto)


def titulo(texto):
    cyberpi.console.clear()
    cyberpi.console.set_font(12)
    linea(texto)


def pulsada(tecla):
    if not cyberpi.controller.is_press(tecla):
        return False
    while cyberpi.controller.is_press(tecla):
        time.sleep(0.03)
    return True


def esperar(ms, teclas):
    # Espera ese tiempo como mucho. Devuelve la tecla que se pulse o None.
    t = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t) < ms:
        for k in teclas:
            if pulsada(k):
                return k
        time.sleep(0.03)
    return None


def tecla(teclas):
    while True:
        k = esperar(1000, teclas)
        if k:
            return k


def numero(v):
    return "%d" % v if v == int(v) else "%.2f" % v


def revisar():
    # Valores en directo, de 6 en 6. Un sensor sin conectar marca 0. Devuelve los que fallan.
    lista = [k for k in range(len(SENALES)) if SENALES[k][3]]
    paginas = (len(lista) + 5) // 6
    fallan = []
    for p in range(paginas):
        while True:
            titulo("%s %d/%d" % ({{t.sensores}}, p + 1, paginas))
            for k in lista[p * 6:p * 6 + 6]:
                v = preparar(k)
                if v is None and SENALES[k][0] not in fallan:
                    fallan.append(SENALES[k][0])
                elif v is not None and SENALES[k][0] in fallan:
                    fallan.remove(SENALES[k][0])
                linea("%s %s" % (SENALES[k][0], {{t.falla}} if v is None else numero(v)))
            linea({{t.seguir}})
            if CAMARA:
                linea({{t.aprender}})
            k = esperar(400, "ab")
            if k == "a":
                break
            if k == "b" and CAMARA:
                titulo({{t.aprendiendo}})
                mbuild.smart_camera.learn(1, 3, 1)
    return fallan
