# EntrenaModelosML: registrar datos con CyberPi. Súbelo a la placa en modo «Subir».
# Botón A: pantalla siguiente. Botón B: grabar. Joystick de la placa, arriba o abajo: cambiar de clase.
# Las filas salen por el cable en cuanto se miden: conecta antes lector.html.
import event

{{medida}}

CLASES = {{clases}}
CABECERA = {{cabecera}}
FILAS = {{filas}}
CAMARA = {{camara}}
enviadas = []      # se pierden al apagar o reiniciar la placa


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


def enviar(n):
    print("EMML|%s|%d|%s" % (bloque, n, enviadas[n]))


def grabar(clase):
    enviar(0)
    for k in range(FILAS):
        titulo("%s %d/%d" % ({{t.grabando}}, k + 1, FILAS))
        linea(CLASES[clase])
        linea({{t.parar}})
        fila = medir()
        enviadas.append(CLASES[clase] + "," + ",".join(numero(v) for v in fila))
        enviar(len(enviadas) - 1)
        if esperar(60, "b"):
            break
    print("EMML|%s|FIN|%d" % (bloque, len(enviadas) - 1))


def reenviar():
    titulo({{t.enviando}})
    for n in range(len(enviadas)):
        enviar(n)
        time.sleep(0.02)
    print("EMML|%s|FIN|%d" % (bloque, len(enviadas) - 1))


def programa():
    global bloque
    if CAMARA:
        mbuild.smart_camera.set_mode("color", 1)
    clase = 0
    fallan = revisar()
    # Identifica esta sesión: si la placa se reinicia, el lector no mezcla unas filas con otras.
    bloque = "%x" % time.ticks_us()
    enviadas.append(CABECERA)
    while True:
        if fallan:
            titulo({{t.falla}})
            for x in fallan[:6]:
                linea(x)
            linea({{t.volver}})
            tecla("a")
            fallan = revisar()
            continue
        titulo({{t.grabar}})
        linea("%d: %s" % (clase + 1, CLASES[clase]))
        linea("%s %d" % ({{t.filas}}, sum(1 for x in enviadas[1:] if x.startswith(CLASES[clase] + ","))))
        linea({{t.boton_b}})
        linea({{t.joystick}})
        linea({{t.reenviar}})
        linea({{t.volver}})
        k = tecla(("a", "b", "up", "down", "right"))
        if k == "a":
            fallan = revisar()
        elif k == "up":
            clase = (clase - 1) % len(CLASES)
        elif k == "down":
            clase = (clase + 1) % len(CLASES)
        elif k == "right":
            reenviar()
        else:
            grabar(clase)


@event.start
def on_start():
    try:
        programa()
    except Exception as error:
        linea("ERROR " + repr(error))
        print("ERROR", repr(error))
