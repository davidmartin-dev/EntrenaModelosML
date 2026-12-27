# {{titulo}}
# {{subir}}
import event

# ======== {{tu_parte}} ========
SEGURIDAD = {{seguridad}}      # {{ayuda_seguridad}}


def al_empezar(clase):
    # {{ayuda_empezar}}
{{acciones}}
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    # {{ayuda_medida}}
    pass


# ======== {{no_cambiar}} ========
{{medida}}

# --- {{seccion_modelo}} ---
{{modelo}}


# --- {{seccion_programa}} ---
COLUMNAS = {{columnas}}
{{pantalla}}


def arrancar():
    # Hasta que todos los sensores se puedan leer.
    while True:
        fallan = [SENALES[k][0] for k in range(len(SENALES)) if SENALES[k][3] and preparar(k) is None]
        if not fallan:
            return
        titulo({{t.pantalla_falla}})
        for x in fallan[:6]:
            linea(x)
        time.sleep(1)


def mostrar(clase, p):
    titulo(clase if clase != "?" else {{t.pantalla_no_lo_se}})
    linea("")
    for i in sorted(range(len(p)), key=lambda i: -p[i])[:5]:
        linea("%s %d%%" % (CLASES[i], round(p[i] * 100)))
    linea("")
    linea({{t.pantalla_sensores}})


def programa():
    if CAMARA:
        mbuild.smart_camera.set_mode("color", 1)
    arrancar()
    anterior = None
    bloque = time.ticks_us()
    while True:
        fila = medir()
        p = probabilidades(fila)
        mejor = p.index(max(p))
        seguridad = round(p[mejor] * 100)
        clase = CLASES[mejor] if seguridad >= SEGURIDAD else "?"
        mostrar(clase, p)
        # Para lector.html: la clase del modelo, aunque no llegue a la seguridad, y lo que se ha medido.
        # Cada fila lleva su cabecera, y así el lector se puede conectar en cualquier momento.
        bloque += 1
        print("EMML|%x|0|%s" % (bloque, ",".join(("clase",) + COLUMNAS)))
        print("EMML|%x|1|%s" % (bloque, ",".join([CLASES[mejor]] + [numero(v) for v in fila])))
        if clase != anterior:
            anterior = clase
            al_empezar(clase)
        en_cada_medida(clase, seguridad, dict(zip(COLUMNAS, fila)))
        if cyberpi.controller.is_press("a"):
            pulsada("a")
            revisar()
            arrancar()


@event.start
def on_start():
    while True:
        try:
            programa()
        except Exception as error:
            titulo("ERROR")
            linea(repr(error))
            print("ERROR", repr(error))
            time.sleep(5)
