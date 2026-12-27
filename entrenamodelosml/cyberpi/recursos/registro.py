# EntrenaModelosML: registrar datos con CyberPi. Súbelo a la placa en modo «Subir».
# Botón A: pantalla siguiente. Botón B: grabar. Joystick de la placa, arriba o abajo: cambiar de clase.
# Las filas salen por el cable en cuanto se miden: conecta antes lector.html.
import event

{{medida}}

CLASES = {{clases}}
CABECERA = {{cabecera}}
FILAS = {{filas}}
enviadas = []      # se pierden al apagar o reiniciar la placa


{{pantalla}}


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
