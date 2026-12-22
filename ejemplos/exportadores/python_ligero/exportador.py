"""Exportador de ejemplo: el modelo portable, el motor de numpy y un programa mínimo.

Ver docs/tecnica/crear-exportador.md. Lo esencial:
- `e.modelo` es el modelo en el formato común (docs/exportadores.md), sin el .tflite.
- `motor("motor.py")` da el motor de Python que viene con la plataforma.
- `e.t("clave", variable=valor)` traduce con locales/ al idioma de quien descarga.
- `e.avance(hechos, total, fase)` mueve la barra de progreso de la descarga.
"""

from __future__ import annotations

import json
import zipfile

from entrenamodelosml.exportadores.api import Base, ErrorExportacion, motor

USAR = '''"""{cabecera}"""
import sys

from motor import Modelo

modelo = Modelo("modelo.json")
clase, confianza, _ = modelo.predecir(sys.argv[1])
print(f"{resultado}: {{clase}} ({{confianza:.0%}})")
'''


class Exportador(Base):
    def exportar(self, e):
        if not e.modelo.get("clases"):
            raise ErrorExportacion("el modelo no tiene clases")
        archivos = {
            "modelo.json": json.dumps({k: v for k, v in e.modelo.items() if k != "tflite"}, ensure_ascii=False),
            "motor.py": motor("motor.py"),
            "LEEME.md": e.t("leeme", proyecto=e.nombre) + "\n\n" + e.resumen() + "\n",
        }
        if e.opciones.get("ejemplo", True):
            archivos["usar.py"] = USAR.format(cabecera=e.t("usar.cabecera", proyecto=e.nombre),
                                              resultado=e.t("usar.resultado"))
        ruta = e.salida / f"{e.nombre_archivo}_python.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for i, (nombre, contenido) in enumerate(archivos.items(), 1):
                z.writestr(f"{e.nombre_archivo}/{nombre}", contenido)
                e.avance(i, len(archivos), "empaquetando")
        return ruta
