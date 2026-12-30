"""Kit de micro:bit V2: los módulos que se conectan a los pines, junto a los sensores de la propia placa.

La receta son los sensores elegidos. De ella salen los pines, las columnas, la hoja de conexiones y el programa.
Los sensores de la placa se miden como siempre (`microbit/recursos/medida.ts`); los del kit, en
`recursos/microbit/kit.ts`. El programa se entrega como proyecto de MakeCode y habla con `lector.html`.
"""

from __future__ import annotations

import io
import json
import zipfile
from dataclasses import dataclass

from . import FILAS_POR_GRABACION, html, lector, recurso, rellenar
from .. import microbit as placa
from ..microbit import ErrorReceta, etiqueta, etiquetas

# Los que quedan libres con la pantalla y los botones en uso. Se reparten por orden.
ANALOGICOS = ("P0", "P1", "P2")
DIGITALES = ("P16", "P15", "P14", "P13", "P8")
MEMORIA = 110_000          # bytes del registro de datos de MakeCode, por lo bajo


@dataclass(frozen=True)
class Sensor:
    id: str
    medidas: tuple[str, ...]              # columnas, sin el nombre del sensor
    cables: tuple[str, ...] = ("S",)      # lo que pone en el módulo junto a cada cable de señal
    tipo: str = "analogico"

    @property
    def columnas(self) -> tuple[str, ...]:
        return tuple(f"{self.id}_{m}" for m in self.medidas)


CUENTAS = ("media", "var", "min", "max")
LENTO, RAPIDO, SI_NO = ("media", "var"), ("media", "var", "max"), ("si", "cambios")

SENSORES = (
    Sensor("joystick", tuple(f"{e}_{c}" for e in "yx" for c in CUENTAS), ("Y", "X")),
    Sensor("tierra", LENTO),
    Sensor("ldr", LENTO),
    Sensor("ntc", LENTO),
    Sensor("vibracion", RAPIDO),
    Sensor("apriete", RAPIDO),
    Sensor("luzambiente", LENTO),
    Sensor("ultravioleta", LENTO),
    Sensor("agua", LENTO),
    Sensor("vapor", LENTO),
    Sensor("mando", LENTO),
    Sensor("eco", ("media", "min", "max", "cambio"), ("TRIGGER", "ECHO"), "eco"),
    *(Sensor(x, SI_NO, tipo="digital") for x in (
        "reed", "barrera", "tactil", "hall", "siguelineas", "obstaculo", "presencia", "final")),
)
POR_ID = {s.id: s for s in SENSORES}
DE_LA_PLACA = tuple(s for s in placa.SENSORES if not s.solo_radio)      # los botones sirven para grabar


def leer_receta(texto: str) -> tuple[list[str], list[str]]:
    """«luz,ldr,tierra» → (["luz"], ["tierra", "ldr"]): sensores de la placa y del kit, siempre en el mismo orden."""
    pedidos = {x for x in texto.split(",") if x}
    propios = [s.id for s in DE_LA_PLACA if s.id in pedidos]
    kit = [s.id for s in SENSORES if s.id in pedidos]
    if not pedidos or len(propios) + len(kit) != len(pedidos):
        raise ErrorReceta("microbit_sensores")
    pines(kit)
    return propios, kit


def pines(kit: list[str]) -> dict[str, tuple[str, ...]]:
    """El pin de cada cable de señal. Sale solo de qué sensores hay: el programa y la hoja no se contradicen."""
    libres = {"analogico": list(ANALOGICOS), "digital": list(DIGITALES)}
    reparto = {}
    for x in sorted(kit, key=[s.id for s in SENSORES].index):
        s = POR_ID[x]
        grupo = libres["analogico" if s.tipo == "analogico" else "digital"]
        if len(grupo) < len(s.cables):
            raise ErrorReceta("kits_pines")
        reparto[x] = tuple(grupo.pop(0) for _ in s.cables)
    return reparto


def columnas(propios: list[str], kit: list[str]) -> list[str]:
    return [*(placa.columnas(propios) if propios else ()), *(c for x in kit for c in POR_ID[x].columnas)]


def receta_de(nombres) -> list[str] | None:
    """Los sensores cuyas columnas son exactamente `nombres`, o None si no salen de este kit."""
    elegidos = [s.id for s in (*DE_LA_PLACA, *SENSORES) if s.columnas[0] in (nombres or ())]
    if not elegidos:
        return None
    try:
        return elegidos if columnas(*leer_receta(",".join(elegidos))) == list(nombres) else None
    except ErrorReceta:
        return None


def filas_que_caben(n_columnas: int) -> int:
    """Más o menos: el registro guarda texto, y lo que ocupa una fila depende de los números."""
    return MEMORIA // (12 + 5 * n_columnas) // 100 * 100


# --- Programa ----------------------------------------------------------------------------

def codigo_kit(kit: list[str]) -> str:
    """`kit.ts`: lee cada módulo en su pin y resume el segundo en las columnas de `SENSORES`."""
    donde, preparar, leer, resumen = pines(kit), [], [], []
    analogicos = digitales = 0
    for x in kit:
        s = POR_ID[x]
        if s.tipo == "analogico":
            for i, pin in enumerate(donde[x]):
                propias = s.medidas[i * len(s.medidas) // len(s.cables):(i + 1) * len(s.medidas) // len(s.cables)]
                leer.append(f"g.analogicas[{analogicos}].push(pins.analogReadPin(AnalogPin.{pin}))")
                resumen.append(f"r = cuentas(g.analogicas[{analogicos}])    // {x}")
                resumen += [f"fila.push(r[{CUENTAS.index(m.split('_')[-1])}])" for m in propias]
                analogicos += 1
        elif s.tipo == "eco":
            leer += ["if (i % 5 == 0) {", "    const cm = distancia()", "    if (cm > 0) g.ecos.push(cm)", "}"]
            resumen.append("for (let a of resumenEcos(g.ecos)) fila.push(a)")
        else:
            pin = f"DigitalPin.{donde[x][0]}"
            preparar.append(f"pins.setPull({pin}, PinPullMode.PullNone)")
            leer.append(f"g.digital({digitales}, pins.digitalReadPin({pin}))")
            # Son 50 lecturas: por dos, el tanto por ciento.
            resumen += [f"fila.push(g.unos[{digitales}] * 2)    // {x}", f"fila.push(g.cambios[{digitales}])"]
            digitales += 1
    trigger, echo = donde.get("eco", ("P16", "P15"))

    def sangrar(lineas):
        return "\n".join("        " + n for n in lineas)
    codigo = rellenar(recurso("microbit/kit.ts"), {
        "n_analogicos": str(analogicos), "n_digitales": str(digitales), "trigger": trigger, "echo": echo,
        "preparar": sangrar(preparar), "leer": sangrar(leer), "resumen": sangrar(resumen)})
    return codigo


def proyecto(propios: list[str], kit: list[str], clases: list[str], nombre: str, t) -> dict[str, str]:
    """Archivos del proyecto de MakeCode que registra datos. `t(clave)` da los textos en el idioma elegido."""
    if not clases:
        raise ErrorReceta("microbit_sin_clases")
    nombres = columnas(propios, kit)

    def bloque(clave):
        return " ".join(t(clave).replace('"', "'").replace("$", "").split())
    valores = {"categoria": bloque("kits.mb_categoria"), "bloque": bloque("kits.mb_bloque"),
               "columnas": json.dumps(["clase", *nombres]), "clases": json.dumps(etiquetas(clases)),
               "filas": str(FILAS_POR_GRABACION), "caben": str(filas_que_caben(len(nombres)))}
    conectar = "\n".join(f"- {pin}: {t(f'kits.modulo.{m}')}, {cable}" for pin, m, cable in conexiones(kit))
    leeme = "\n\n".join(x for x in (f"# {nombre}", t("kits.mb_leeme"), conectar, ", ".join(nombres)) if x)
    # main.ts va el último: MakeCode ejecuta los archivos por orden.
    fuentes = {"main.blocks": placa._recurso("main.blocks"), "README.md": leeme + "\n", "kit.ts": codigo_kit(kit),
               "medida.ts": placa.codigo_medida(propios, kit=True),
               "programa.ts": rellenar(recurso("microbit/programa.ts"), valores), "main.ts": "programaML.empezar()\n"}
    config = {"name": nombre, "description": "", "dependencies": {"core": "*", "microphone": "*", "datalogger": "*"},
              "files": list(fuentes), "targetVersions": {"target": placa.VERSION_MAKECODE}, "preferredEditor": "blocksprj"}
    return {**fuentes, "pxt.json": json.dumps(config, indent=4, ensure_ascii=False) + "\n"}


# --- Hoja de conexiones --------------------------------------------------------------------

def conexiones(kit: list[str]) -> list[tuple[str, str, str]]:
    """(pin, módulo, cable del módulo), en el orden de los pines."""
    lista = [(pin, x, cable) for x, suyos in pines(kit).items() for pin, cable in zip(suyos, POR_ID[x].cables)]
    return sorted(lista, key=lambda c: int(c[0][1:]))


def guia(propios: list[str], kit: list[str], clases: list[str], idioma: str, t) -> str:
    """Hoja para imprimir: qué va en cada pin, la corriente, las clases y los pasos."""
    n = str(filas_que_caben(len(columnas(propios, kit))))

    def fila(pin, modulo, cable):
        return f"<tr><td>{pin}</td><td>{html(t(f'kits.modulo.{modulo}'))}: {cable}</td></tr>"

    def lista(claves):
        return "".join(f"<li>{html(t(f'kits.mb_{c}').replace('{n}', n))}</li>" for c in claves)
    return rellenar(recurso("arduino/guia.html"), {
        "idioma": idioma, "titulo": html(t("kits.mb_titulo")), "conexiones": html(t("kits.guia_conexiones")),
        "puerto": html(t("kits.mb_pin")), "modulo": html(t("kits.guia_modulo")), "aviso": html(t("kits.mb_aviso")),
        "filas": "".join(fila(*c) for c in conexiones(kit)) or "<tr><td>–</td><td>–</td></tr>",
        "bibliotecas": html(t("kits.mb_antes")), "lista_bibliotecas": lista(("antes_vcc", "antes_pilas", "antes_mirar")),
        "clases": html(t("kits.guia_clases")), "lista_clases": "".join(f"<li>{html(c)}</li>" for c in etiquetas(clases)),
        "pasos_titulo": html(t("kits.guia_pasos")),
        "pasos": lista(("paso_montar", "paso_subir", "paso_lector", "paso_grabar", "paso_lejos", "paso_guardar"))})


def paquete(propios: list[str], kit: list[str], clases: list[str], nombre: str, idioma: str, t) -> bytes:
    """El .zip con el proyecto de MakeCode, el lector y la hoja de conexiones."""
    archivo = "_".join(etiqueta(nombre.replace(".", " ")).split()) or "kit"
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{archivo}.mkcd", placa.empaquetar(proyecto(propios, kit, clases, nombre, t), nombre))
        z.writestr("lector.html", lector(idioma, t, placa="mb"))
        z.writestr("conexiones.html", guia(propios, kit, clases, idioma, t))
    return b.getvalue()
