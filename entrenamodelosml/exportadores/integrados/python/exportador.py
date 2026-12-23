"""Librería de Python 3: carpeta importable con el modelo, el motor de numpy y ejemplos."""

from __future__ import annotations

import json
import zipfile

from entrenamodelosml.exportadores.api import Base, motor


class Exportador(Base):
    def exportar(self, e):
        t, nombre, tipo = e.t, e.nombre_archivo, e.modelo["tipo"]
        clases = e.modelo["clases"]
        ruta = e.salida / f"{nombre}_python.zip"
        variables = {"nombre": nombre, "proyecto": e.nombre, "clases": ", ".join(clases),
                     "columnas": ", ".join(e.modelo["rasgos"].get("columnas") or [])}
        archivos = {
            f"{nombre}/__init__.py": self._plantilla("init.py", t, variables),
            f"{nombre}/motor.py": motor("motor.py"),
            f"{nombre}/modelo.json": json.dumps({k: v for k, v in e.modelo.items() if k != "tflite"},
                                                ensure_ascii=False),
            "ejemplo.py": self._plantilla(f"ejemplo_{tipo}.py", t, variables),
            "requirements.txt": "numpy>=1.24\n" + ("pillow>=9\n" if tipo == "imagen" else ""),
            "LEEME.md": t("leeme", **variables) + "\n\n" + t(f"leeme_{tipo}", **variables) + "\n\n" + e.resumen() + "\n",
        }
        if tipo == "imagen":
            archivos["camara.py"] = self._plantilla("camara.py", t, variables)
        if tipo == "audio":
            archivos["microfono.py"] = self._plantilla("microfono.py", t, variables)
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            for i, (n, contenido) in enumerate(archivos.items()):
                z.writestr(f"{nombre}_python/{n}", contenido)
                e.avance(i + 1, len(archivos), "empaquetando")
        return ruta

    def _plantilla(self, archivo: str, t, variables: dict) -> str:
        """Plantilla de recursos/ con «{{clave}}» sustituido por el texto traducido y «{{=var}}» por la variable."""
        import re

        s = self.recurso(archivo).read_text(encoding="utf-8")
        s = re.sub(r"\{\{=(\w+)\}\}", lambda m: str(variables[m.group(1)]), s)
        return re.sub(r"\{\{([\w.]+)\}\}", lambda m: t(m.group(1), **variables), s)
