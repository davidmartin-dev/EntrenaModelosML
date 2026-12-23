"""Página web única: el modelo, el motor de JavaScript y la interfaz en un solo .html."""

from __future__ import annotations

import html
import json
import re

from entrenamodelosml.exportadores.api import Base, motor

# Textos que usa el JavaScript de la página (el resto se sustituye en el HTML).
TEXTOS_JS = ["sin_resultado", "camara_error", "microfono_error", "archivo_error", "escuchando", "cargando",
             "foto", "en_vivo", "parar", "grabar", "escuchar", "camara_encender", "camara_apagar",
             "fila_error", "fila_columnas", "filas_malas"]


def _script(codigo: str) -> str:
    """Código para un <script>: «</script» no puede aparecer dentro."""
    return re.sub(r"</(script)", r"<\\/\1", codigo, flags=re.IGNORECASE)


class Exportador(Base):
    def exportar(self, e):
        t, m = e.t, e.modelo
        variables = {"proyecto": e.nombre, "clases": ", ".join(m["clases"])}
        pagina = self.recurso("pagina.html").read_text(encoding="utf-8")
        modelo = json.dumps({k: v for k, v in m.items() if k != "tflite"}, ensure_ascii=False, separators=(",", ":"))
        textos = {k: t(k) for k in TEXTOS_JS}
        e.avance(1, 3, "empaquetando")
        sustituciones = {
            "/*__MOTOR__*/": _script(motor("motor.js")),
            "/*__CAPTURA__*/": _script(motor("captura.js")),
            "/*__TEXTOS__*/": _script(json.dumps(textos, ensure_ascii=False)),
            "/*__TIPO__*/": json.dumps(m["tipo"]),
            "__MODELO__": _script(modelo),
            "<!--__RESUMEN__-->": e.resumen_html(),
        }
        # Primero los textos traducidos (escapados para HTML) y después el código.
        pagina = re.sub(r"\{\{([\w.]+)\}\}", lambda x: html.escape(t(x.group(1), **variables)), pagina)
        pagina = pagina.replace("{{=idioma}}", html.escape(e.idioma))
        for marca, valor in sustituciones.items():
            pagina = pagina.replace(marca, valor)
        e.avance(2, 3, "empaquetando")
        ruta = e.salida / f"{e.nombre_archivo}.html"
        ruta.write_text(pagina, encoding="utf-8")
        return ruta
