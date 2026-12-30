"""Kit de Arduino UNO R4 WiFi (experimental): programa completo que mide con los módulos del kit y decide.

Mide con el mismo código con el que se registraron las filas (`kits/recursos/arduino/medida.h`) y calcula con
el motor del exportador `arduino` (modelo.h, emml.h y emml_nucleo.h). Los valores llegan al modelo ya
redondeados, como en el CSV, y por eso la placa da la misma respuesta que la plataforma.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from entrenamodelosml import kits
from entrenamodelosml.exportadores.api import Base, ErrorExportacion, identificador
from entrenamodelosml.exportadores.integrados.arduino import exportador as arduino
from entrenamodelosml.kits import arduino as kit
from entrenamodelosml.microbit import etiqueta, etiquetas

SEGURIDAD = 60                  # % por debajo del cual la placa responde «no lo sé»


def comentario(texto: str) -> str:
    """En una sola línea. Una barra invertida al final uniría la siguiente."""
    return " ".join(texto.replace("\\", "/").split())


def constantes(clases: list[str]) -> list[str]:
    """Un nombre de C++ para cada clase: «Añil claro» → CLASE_ANIL_CLARO."""
    nombres = []
    for c in clases:
        n = base = "CLASE_" + identificador(c, "x").removeprefix("m_").upper()
        i = 2
        while n in nombres:
            n, i = f"{base}_{i}", i + 1
        nombres.append(n)
    return nombres


class Exportador(Base):
    def exportar(self, e):
        columnas = list(e.modelo["rasgos"].get("columnas") or [])
        sensores = kit.receta_de(columnas)
        if sensores is None:
            raise ErrorExportacion(e.t("error.columnas"))
        opciones = ["pantalla"] if e.opciones.get("pantalla", "si") == "si" else []
        clases = etiquetas(e.modelo["clases"])
        motor = arduino.Exportador({}, Path(arduino.__file__).parent)
        # Los nombres van en ASCII, como en la pantalla y en el CSV.
        g = motor.modelo_h(e, e.modelo | {"clases": clases}, "unor4wifi")
        c = e.modelo["cabeza"]
        ocupa = g.bytes
        if c["tipo"] == "bosque":       # el generador cuenta 10 bytes por pregunta; en esta placa son más
            hijos = [arduino._motor_py().tabla(a["izq"]) for a in c["arboles"]]
            ocupa += kit.bytes_estimados(len(hijos), sum(int((h >= 0).sum()) for h in hijos), 0) - \
                10 * sum(int((h >= 0).sum()) for h in hijos)
        if ocupa > kit.MAX_BYTES:
            raise ErrorExportacion(e.t("error.no_cabe", kb=round(ocupa / 1000), limite=kit.MAX_BYTES // 1000))

        base = kits.traductor(e.idioma)
        titulo = e.t("titulo", proyecto=" ".join(e.nombre.split()))
        nombres = constantes(clases)
        cables = [f"//   {puerto:4} {base(f'kits.modulo.{m}')}" for m, puerto in kit.conexiones(sensores, opciones)]
        bibliotecas = kit.bibliotecas(sensores, opciones)
        textos = {f"t.{c}": comentario(e.t(c)) for c in ("tu_parte", "ayuda_seguridad", "ayuda_empezar", "ayuda_medida",
                                                        "no_cambiar", "reconocer_h")}
        textos |= {"t.pantalla_no_lo_se": json.dumps(etiqueta(e.t("pantalla_no_lo_se"))),
                   "t.pantalla_falta": json.dumps(etiqueta(base("kits.pantalla_falta")))}
        valores = textos | {
            "titulo": comentario(titulo), "seguridad": str(SEGURIDAD), "enum": ", ".join(nombres), "columna": columnas[0],
            "conexiones": "\n".join([f"// {base('kits.guia_conexiones')}:", *cables]),
            "bibliotecas": f"// {base('kits.guia_bibliotecas')}: {', '.join(bibliotecas) or '-'}",
            # Si escucha, no pita: podría oírse a sí misma.
            "casos": "\n".join(f"    case {n}:\n      led({'true' if i else 'false'});\n{'      pitar(1);' + chr(10) if i and 'bandas' not in sensores else ''}      break;"
                               for i, n in enumerate(nombres))}

        def propio(nombre):
            return kits.rellenar(self.recurso(nombre).read_text(encoding="utf-8"), valores)

        carpeta = f"kit_{e.nombre_archivo}"
        guia = kit.guia(sensores, opciones, e.modelo["clases"], carpeta, e.idioma, base, titulo,
                        [e.t(f"paso_{p}", carpeta=carpeta) for p in ("montar", "bibliotecas", "subir", "usar", "cambiar", "comprobar")])
        archivos = {
            f"{carpeta}/{carpeta}.ino": propio("programa.ino"), f"{carpeta}/reconocer.h": propio("reconocer.h"),
            f"{carpeta}/sensores.h": kit.codigo_sensores(sensores, opciones, clases, base),
            f"{carpeta}/modelo.h": g.texto(f"// {comentario(e.t('modelo_h'))}"),
            **{f"{carpeta}/{n}": motor.recurso(n).read_text(encoding="utf-8") for n in ("emml.h", "emml_nucleo.h")},
            **{f"{carpeta}/{n}": x for n, x in kit.medida(sensores).items()},
            f"{carpeta}/pantalla.h": kits.recurso("arduino/pantalla.h"),
            "conexiones.html": guia.replace("</main>", f"<section>{e.resumen_html()}</section>\n</main>"),
            "lector.html": kits.lector(e.idioma, base, modelo=True)}
        ruta = e.salida / f"arduino-kit-{e.nombre_archivo}.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for n, x in archivos.items():
                z.writestr(n, x)
        return ruta
