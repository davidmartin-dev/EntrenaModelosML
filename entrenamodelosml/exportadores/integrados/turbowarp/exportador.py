"""Extensión de TurboWarp autocontenida y proyecto .sb3 de ejemplo que la usa."""

from __future__ import annotations

import base64
import hashlib
import json
import zipfile

from entrenamodelosml.exportadores.api import Base, identificador, motor

TEXTOS_BLOQUES = ["sin_sandbox", "clase_de_texto", "reconocer_texto", "texto_defecto", "camara", "reconocer_camara",
                  "reconocer_disfraz", "reconocer_escenario", "reconocer_imagen", "reconocer_sonido",
                  "escuchar_segundo", "escuchar_sin_parar", "clase", "confianza", "es_clase",
                  "cuando_clase", "encender", "apagar", "reconocer_lista", "clase_de_numeros",
                  "reconocer_numeros", "columnas", "sin_lista"]


def id_extension(nombre: str) -> str:
    """Los ids de extensión de Scratch solo admiten letras y cifras."""
    return "emml" + identificador(nombre).replace("_", "")[:30]


def _sangrar(codigo: str) -> str:
    return "\n".join(("  " + linea) if linea else linea for linea in codigo.splitlines())


class Exportador(Base):
    def exportar(self, e):
        t, m = e.t, e.modelo
        ext_id = id_extension(e.nombre)
        modelo = json.dumps({k: v for k, v in m.items() if k != "tflite"}, ensure_ascii=False, separators=(",", ":"))
        codigo = self.recurso("plantilla.js").read_text(encoding="utf-8")
        sustituciones = {
            "/*__AYUDA__*/": t("cabecera"),
            "/*__TEXTOS__*/": json.dumps({k: t(k) for k in TEXTOS_BLOQUES}, ensure_ascii=False),
            "/*__MOTOR__*/": _sangrar(motor("motor.js")),
            "/*__CAPTURA__*/": _sangrar(motor("captura.js")),
            "__NOMBRE_JSON__": json.dumps(e.nombre, ensure_ascii=False),
            "__NOMBRE__": e.nombre.replace("\n", " "),
            "__ID__": ext_id,
            "__MODELO__": modelo,
        }
        for marca, valor in sustituciones.items():
            codigo = codigo.replace(marca, valor)
        e.avance(1, 3, "empaquetando")
        nombre = e.nombre_archivo
        ruta = e.salida / f"{nombre}_turbowarp.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{nombre}_turbowarp/{nombre}.js", codigo)
            if e.opciones.get("ejemplo", True):
                z.writestr(f"{nombre}_turbowarp/{nombre}_ejemplo.sb3", proyecto_ejemplo(m, ext_id, codigo, t))
            z.writestr(f"{nombre}_turbowarp/LEEME.md", t("leeme", proyecto=e.nombre, archivo=f"{nombre}.js",
                                                         ejemplo=f"{nombre}_ejemplo.sb3") + "\n\n" + e.resumen() + "\n")
        e.avance(2, 3, "empaquetando")
        return ruta


# --- Proyecto de ejemplo (.sb3) ----------------------------------------------------------

FONDO = ('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">'
         '<rect width="480" height="360" fill="#e3f1ed"/></svg>')
OBJETO = ('<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">'
          '<circle cx="40" cy="40" r="36" fill="#2f7d6d"/><circle cx="28" cy="32" r="6" fill="#fff"/>'
          '<circle cx="52" cy="32" r="6" fill="#fff"/><path d="M24 50 Q40 64 56 50" stroke="#fff" stroke-width="5"'
          ' fill="none" stroke-linecap="round"/></svg>')


class _Bloques:
    """Ayuda para escribir los bloques de project.json."""

    def __init__(self, ext: str):
        self.ext = ext
        self.bloques: dict[str, dict] = {}
        self.n = 0

    def nuevo(self, opcode: str, inputs=None, fields=None, shadow=False, top=None, parent=None) -> str:
        self.n += 1
        id_ = f"b{self.n}"
        b = {"opcode": opcode, "next": None, "parent": parent, "inputs": inputs or {}, "fields": fields or {},
             "shadow": shadow, "topLevel": top is not None}
        if top is not None:
            b["x"], b["y"] = top
        self.bloques[id_] = b
        return id_

    def pila(self, ids: list[str]) -> None:
        for a, b in zip(ids, ids[1:]):
            self.bloques[a]["next"] = b
            self.bloques[b]["parent"] = a

    def dentro(self, contenedor: str, entrada: str, ids: list[str]) -> None:
        self.pila(ids)
        self.bloques[contenedor]["inputs"][entrada] = [2, ids[0]]
        self.bloques[ids[0]]["parent"] = contenedor

    def reportero(self, padre: str, entrada: str, reportero: str, defecto) -> None:
        """Pone un bloque reportero en una entrada de texto (con su sombra por si se quita)."""
        self.bloques[padre]["inputs"][entrada] = [3, reportero, [10, str(defecto)]]
        self.bloques[reportero]["parent"] = padre

    def texto(self, padre: str, entrada: str, valor) -> None:
        self.bloques[padre]["inputs"][entrada] = [1, [10, str(valor)]]

    def numero(self, padre: str, entrada: str, valor, tipo: int = 4) -> None:
        """Entrada numérica (4 = número, 5 = positivo, 6 = entero positivo, 8 = ángulo)."""
        self.bloques[padre]["inputs"][entrada] = [1, [tipo, str(valor)]]

    def menu(self, padre: str, entrada: str, menu: str, valor: str) -> None:
        sombra = self.nuevo(f"{self.ext}_menu_{menu}", fields={menu: [valor, None]}, shadow=True, parent=padre)
        self.bloques[padre]["inputs"][entrada] = [1, sombra]


def _guion_principal(b: _Bloques, tipo: str, t, n_columnas: int = 0) -> None:
    e = b.ext
    bandera = b.nuevo("event_whenflagclicked", top=(40, 40))
    pasos = [bandera]
    if tipo == "imagen":
        camara = b.nuevo(f"{e}_camara")
        b.menu(camara, "ESTADO", "estados", "on")
        pasos.append(camara)
    siempre = b.nuevo("control_forever")
    pasos.append(siempre)
    b.pila(pasos)
    if tipo in ("texto", "numeros"):
        preguntar = b.nuevo("sensing_askandwait")
        b.texto(preguntar, "QUESTION", t("ejemplo_pregunta_numeros", n=n_columnas) if tipo == "numeros"
                else t("ejemplo_pregunta"))
        decir = b.nuevo("looks_sayforsecs")
        clase = b.nuevo(f"{e}_claseDeNumeros" if tipo == "numeros" else f"{e}_claseDeTexto")
        respuesta = b.nuevo("sensing_answer")
        b.reportero(clase, "NUMEROS" if tipo == "numeros" else "TEXTO", respuesta, "")
        b.reportero(decir, "MESSAGE", clase, "")
        b.texto(decir, "SECS", 2)
        cuerpo = [preguntar, decir]
    else:
        reconocer = b.nuevo(f"{e}_reconocerCamara" if tipo == "imagen" else f"{e}_escucharSegundo")
        decir = b.nuevo("looks_say")
        b.reportero(decir, "MESSAGE", b.nuevo(f"{e}_clase"), "")
        cuerpo = [reconocer, decir]
    b.dentro(siempre, "SUBSTACK", cuerpo)


def _guion_evento(b: _Bloques, clase: str) -> None:
    e = b.ext
    cuando = b.nuevo(f"{e}_cuandoClase", top=(420, 40))
    b.menu(cuando, "CLASE", "clases", clase)
    # Una vuelta completa poco a poco (10 × 36°), para que se vea girar.
    repetir = b.nuevo("control_repeat")
    b.numero(repetir, "TIMES", 10, 6)
    girar = b.nuevo("motion_turnright")
    b.numero(girar, "DEGREES", 36)
    esperar = b.nuevo("control_wait")
    b.numero(esperar, "DURATION", 0.1, 5)
    b.dentro(repetir, "SUBSTACK", [girar, esperar])
    b.pila([cuando, repetir])


def _media(tabla: dict) -> list[float]:
    import base64 as b64
    import numpy as np
    return np.frombuffer(b64.b64decode(tabla["b64"]), dtype="<f4").tolist()


def proyecto_ejemplo(m: dict, ext_id: str, codigo: str, t) -> bytes:
    b = _Bloques(ext_id)
    columnas = m["rasgos"].get("columnas") or []
    _guion_principal(b, m["tipo"], t, len(columnas))
    _guion_evento(b, m["clases"][0])
    comentario = {"c1": {"blockId": None, "x": 40, "y": 320, "width": 420, "height": 160, "minimized": False,
                         "text": t(f"ejemplo_comentario_{m['tipo']}", clase=m["clases"][0],
                                   columnas=", ".join(columnas), lista=t("ejemplo_lista"))}}
    listas = {}
    if m["tipo"] == "numeros":
        # Una lista con una fila (la media de los ejemplos) para probar «reconocer la lista».
        media = m["rasgos"]["media"]
        valores = media if isinstance(media, list) else _media(media)
        listas = {"emmlLista1": [t("ejemplo_lista"), [float(f"{v:.4g}") for v in valores]]}

    def disfraz(nombre: str, svg: str, cx: int, cy: int) -> dict:
        md5 = hashlib.md5(svg.encode()).hexdigest()
        return {"name": nombre, "dataFormat": "svg", "assetId": md5, "md5ext": f"{md5}.svg",
                "rotationCenterX": cx, "rotationCenterY": cy}

    escenario = {"isStage": True, "name": "Stage", "variables": {}, "lists": {}, "broadcasts": {}, "blocks": {},
                 "comments": {}, "currentCostume": 0, "costumes": [disfraz(t("ejemplo_fondo"), FONDO, 240, 180)],
                 "sounds": [], "volume": 100, "layerOrder": 0, "tempo": 60, "videoTransparency": 50,
                 "videoState": "on" if m["tipo"] == "imagen" else "off", "textToSpeechLanguage": None}
    objeto = {"isStage": False, "name": t("ejemplo_objeto"), "variables": {}, "lists": listas, "broadcasts": {},
              "blocks": b.bloques, "comments": comentario, "currentCostume": 0,
              "costumes": [disfraz(t("ejemplo_objeto"), OBJETO, 40, 40)], "sounds": [], "volume": 100,
              "layerOrder": 1, "visible": True, "x": 0, "y": 0, "size": 100, "direction": 90, "draggable": False,
              "rotationStyle": "all around"}
    url = "data:application/javascript;base64," + base64.b64encode(codigo.encode("utf-8")).decode("ascii")
    proyecto = {"targets": [escenario, objeto], "monitors": [], "extensions": [ext_id],
                "extensionURLs": {ext_id: url},
                "meta": {"semver": "3.0.0", "vm": "0.2.0", "agent": "EntrenaModelosML"}}
    salida = __import__("io").BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps(proyecto, ensure_ascii=False))
        for svg in (FONDO, OBJETO):
            z.writestr(f"{hashlib.md5(svg.encode()).hexdigest()}.svg", svg)
    return salida.getvalue()


