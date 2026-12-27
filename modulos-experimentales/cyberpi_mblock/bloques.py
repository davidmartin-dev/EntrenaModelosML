"""La extensión de bloques de mBlock, el texto con el modelo y el proyecto de ejemplo.

La extensión es la misma para todos los modelos: el modelo va como texto dentro del bloque «usar el modelo».
Así basta con instalarla una vez. mBlock muestra ese texto entero, por eso se guarda lo más corto posible.
"""

from __future__ import annotations

import ast
import base64
import io
import json
import re
import tokenize
import zipfile
from pathlib import Path

import numpy as np

from entrenamodelosml import cyberpi

ID = "emml_modelo"
NOMBRE = "EntrenaModelos"
IDIOMAS = "zh de es fr id ja ja-jph ko pl uk zh-hant nl it hr ru pt fi tr tk en".split()
PLATAFORMAS = ["mblockpc", "mblockweb"]
# Bloque, tipo, código y argumentos (nombre, tipo y valor de partida). Los textos están en locales/ («bloque.…»).
BLOQUES = (
    ("usar", "command", "emml_usar({TEXTO})", (("TEXTO", "string", ""),)),
    ("medir", "command", "emml_decidir()", ()),
    ("mostrar", "command", "emml_mostrar()", ()),
    ("clase", "string", "emml_clase()", ()),
    ("es", "boolean", "emml_es({CLASE})", (("CLASE", "string", "?"),)),
    ("empieza", "boolean", "emml_empieza({CLASE})", (("CLASE", "string", "?"),)),
    ("seguridad", "number", "emml_seguridad()", ()),
    ("porcentaje", "number", "emml_porcentaje({CLASE})", (("CLASE", "string", ""),)),
    ("valor", "number", "emml_valor({COLUMNA})", (("COLUMNA", "string", ""),)),
    ("minima", "command", "emml_minima({N})", (("N", "number", 60),)),
    ("enviar", "command", "emml_enviar()", ()),
)


# --- El modelo como texto ----------------------------------------------------------------

class Texto:
    """«EMML1» y, en base64, una línea de JSON con la estructura y las tablas en binario."""

    def __init__(self, receta: dict[str, int], etiquetas: list[str], nombres: list[str]):
        self.datos: dict = {"c": etiquetas}
        if [n.lower() for n in nombres] != [e.lower() for e in etiquetas]:
            self.datos["n"] = nombres
        self.datos["s"] = ",".join(f"{s}:{n}" if n > 1 else s for s, n in receta.items())
        self.tablas: list[tuple[str, int]] = []
        self.binario = b""

    def tabla(self, valores, decimales: bool = False) -> int:
        """Añade una tabla con el tipo más pequeño que le sirve y devuelve su número."""
        a = np.asarray(valores).ravel()
        tipo, formato = "f", "<f4"
        if not decimales:
            tipo, formato = next((t, f) for t, f in (("b", "i1"), ("B", "u1"), ("h", "<i2"), ("i", "<i4"))
                                 if not a.size or (np.iinfo(f).min <= a.min() and a.max() <= np.iinfo(f).max))
        self.binario += a.astype(formato).tobytes()
        self.tablas.append((tipo, int(a.size)))
        return len(self.tablas) - 1

    def __str__(self) -> str:
        cabecera = json.dumps(self.datos | {"t": self.tablas}, ensure_ascii=False, separators=(",", ":"))
        return "EMML1" + base64.b64encode(cabecera.encode() + b"\n" + self.binario).decode("ascii")


# --- El Python de la extensión -----------------------------------------------------------

def con_prefijo(codigo: str, prefijo: str = "emml_") -> str:
    """Quita los comentarios y pone el prefijo a los nombres globales, para no chocar con las variables del alumnado."""
    nombres = set()
    for n in ast.parse(codigo).body:
        if isinstance(n, ast.FunctionDef):
            nombres.add(n.name)
        elif isinstance(n, ast.Assign):
            nombres |= {x.id for x in n.targets if isinstance(x, ast.Name)}
    lineas = codigo.splitlines(keepends=True)
    anterior, cambios = "", []
    for x in tokenize.generate_tokens(io.StringIO(codigo).readline):
        if x.type == tokenize.COMMENT:
            cambios.append((x.start, x.end, ""))
        elif x.type == tokenize.NAME and x.string in nombres and anterior != ".":
            cambios.append((x.start, x.end, prefijo + x.string))
        anterior = x.string
    for (fila, a), (_, b), texto in reversed(cambios):
        lineas[fila - 1] = lineas[fila - 1][:a] + texto + lineas[fila - 1][b:]
    return "\n".join(x.rstrip() for x in "".join(lineas).splitlines() if x.strip()) + "\n"


def codigo(recurso: Path, t) -> str:
    """Todo lo que usan los bloques: la medida de `cyberpi`, con todos los sensores, y las cuentas del modelo."""
    medida = cyberpi.codigo_medida({"luz_placa": 1})
    medida = medida[medida.index("def _funcion("):].rstrip()
    sensores = "\n".join(
        f"    {(s.id, s.grupo not in ('placa', 'mbot2'), tuple((x.nombre, x.resumen, x.rapida, x.formas) for x in s.senales))!r},"
        for s in cyberpi.SENSORES)
    valores = {"resumenes": repr(tuple(cyberpi.RESUMENES.items())), "sensores": sensores, "medida": medida}
    texto = re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores.get(m.group(1)) or json.dumps(
        cyberpi.etiqueta_pantalla(t(m.group(1)[2:]))), recurso.read_text(encoding="utf-8"))
    return con_prefijo(texto)


# --- La extensión (.mext) ----------------------------------------------------------------

JS = """(function (global, factory) {
  if (typeof define === "function" && define.amd) { define(["exports"], factory); }
  else if (typeof exports !== "undefined") { factory(exports); }
  else { var mod = { exports: {} }; factory(mod.exports); global.unknown = mod.exports; }
})(this, function (_exports) {
  "use strict";
  Object.defineProperty(_exports, "__esModule", { value: true });
  var INFO = %s;
  function Extension() {}
  Extension.prototype.getInfo = function () {
    // Solo modo Subir: en vivo los bloques no hacen nada.
    INFO.categories.forEach(function (c) {
      c.blocks.forEach(function (b) { b.handler = { onRun: function () { return ""; } }; });
    });
    return INFO;
  };
  Extension.prototype.getHandler = function () {
    return { onLoad: function () {}, onUnload: function () {}, onConnect: function () {}, onDisconnect: function () {},
      onStopAll: function () {}, beforeChangeUploadMode: function () { return true; },
      beforeChangeDebugMode: function () { return true; }, afterChangeUploadMode: function () { return true; },
      afterChangeDebugMode: function () { return true; } };
  };
  _exports.default = Extension;
});
"""
# Lo que pide el creador de extensiones (ext.mblock.cc) para importar. Sin data.bak, no deja.
PLANTILLA = """# generated by mBlock5 for <product>
# codes make you happy

### import #$$
### lib #$$
###
# initialize variables
###{
  (this.$ALL_VARIABLES.length === 0) ? undefined : this.$ALL_VARIABLES.map(n => n + ' = 0').join('\\\\n')
}#$$
###{
  (this.$ALL_LISTVARIABLES.length === 0) ? undefined : this.$ALL_LISTVARIABLES.map(n => n + ' = []').join('\\\\n');
}#$$
#$$

### code #$$
###
while True:
  # every tick
  ### loop #$$
#$$"""
GENERADOR = """({
  lang: 'python',
  template: `<%=template%>`,
  splitor: {
    frame: { left: '###', right: '#$$' },
    expression: { left: '{', right: '}' }
  },
  reducers: [{
    name: 'import',
    reduce: (codes) => {
      let codes1 = [];
      for (let code of codes) {
        let codeStr = '';
        if (typeof code === 'string') { codeStr = code; }
        else if (typeof code === 'function') { codeStr = code(); }
        if (codes1.indexOf(codeStr) === -1) { codes1.push(codeStr); }
      }
      if (codes1.length == 0) { return undefined; }
      return 'import ' + codes1.join(', ');
    }
  }]
})"""
CAMPOS = {"string": "@[String](string)", "number": "@[Number](number)"}


def extension(lib: str, version: str, idioma: str, textos_de, iconos: Path) -> bytes:
    """El .mext. `textos_de(idioma)` da la función de textos de ese idioma; lo que no hay, en inglés."""
    propios = {"de", "es", "fr", "it", "pt", "en"}

    def textos(i: str) -> dict[str, str]:
        t = textos_de(i)
        return {ID: NOMBRE, "extensionName": NOMBRE, "extensionDescription": t("bloque.descripcion"),
                "modelo": t("bloque.grupo"), **{op: t(f"bloque.{op}") for op, *_ in BLOQUES}}

    traducciones = {i: textos(i if i in propios else "en") for i in IDIOMAS}
    elegidos = textos(idioma)
    bloques, datos_bloques = [], []
    fechas = {"create_time": 1766700000, "modify_time": 1766700000, "uid": 0}
    eid, cid = "99000101", "99000102"        # el creador pone los suyos al importar
    for k, (op, tipo, python, args) in enumerate(BLOQUES):
        # El código va solo en «usar el modelo», que hace falta siempre: no se sabe si mBlock lo repetiría.
        importa, propio = (["cyberpi"], lib) if op == "usar" else ([], "")
        secciones = {"sections": {"import": importa, "lib": propio}} if propio else {}
        bloques.append({"opcode": op, "blockType": tipo, "checkboxInFlyout": False, "hidden": False, "gap": 12,
                        "arguments": {a: {"type": c, "defaultValue": v} for a, c, v in args}, "branchCount": 0,
                        "platform": PLATAFORMAS, "codes": {"python": {"code": python, **secciones}}})
        campos = {a: CAMPOS[c] for a, c, _ in args}
        datos = {"eid": eid, "cid": cid, "name": re.sub(r"\[(\w+)\]", lambda m, c=campos: c[m.group(1)], elegidos[op]),
                 "opcode": op, "blockType": tipo, "checkboxInFlyout": False, "gap": 12, "disableOnline": False,
                 "disableOffline": False, "generatorCode": False, "blockState": "incomplete", "id": str(99000110 + k),
                 "sort": k, "platform": PLATAFORMAS, "hidden": False,
                 "handler": {"onRun": "(args, app, device, block) => {\n  // solo modo Subir\n}"},
                 "codes": {"python": {"import": importa or "", "lib": propio, "code": python, "loop": ""}}, **fechas}
        if args:
            datos["args"] = [{"type": c, "name": a, "val": v} | ({"checkNumber": False} if c == "string" else {})
                             for a, c, v in args]
        datos_bloques.append(datos)
    info = {"id": ID, "targets": [{"name": "cyberpi", "options": {"upload": {}}}], "codeTypes": ["python"],
            "version": version, "platform": PLATAFORMAS,
            "categories": [{"name": "modelo", "colors": ["#0F766E", "#0B5F59", "#084C47"], "menuIconURI": "",
                            "blockIcon": None, "blocks": bloques, "menus": {}}],
            "generators": [], "translationMap": traducciones, "snippets": [], "generatorStartBlocks": [], "feature": [],
            "mustLoginBlocks": [], "disabledOffline": [], "disabledOnline": []}
    manifiesto = {"id": ID, "iconURL": f"{ID}/imgs/icono.png", "coverURL": f"{ID}/imgs/portada.png",
                  "name": {i: NOMBRE for i in IDIOMAS},
                  "description": {i: x["extensionDescription"] for i, x in traducciones.items()}, "targets": ["cyberpi"],
                  "main": f"{ID}/index.js", "codeTypes": ["python"], "device": False, "sortId": 999, "version": version,
                  "extApiVersion": [], "platform": PLATAFORMAS, "homepage": "", "feature": []}
    datos_ext = {"device": False, "identify": ID, "version": version, "name": NOMBRE,
                 "description": elegidos["extensionDescription"], "homepage": "", "cover": {"name": "", "url": ""},
                 "platform": PLATAFORMAS, "targets": ["cyberpi"], "id": eid, "sort": 999, "codeTypes": ["python"],
                 "generator": {"python": {"template": PLANTILLA, "generator": GENERADOR, "snippets": ""}}}
    datos_cat = [{"eid": eid, "identify": "modelo", "name": elegidos["modelo"], "menuIconURI": "", "blockIcon": "",
                  "colors": "#0f766e", "id": cid, "sort": 999, **fechas}]
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_STORED) as z:      # como los de Makeblock: sin comprimir y con carpetas
        def json_en(ruta, dato):
            z.writestr(ruta, json.dumps(dato, ensure_ascii=False, indent=4))

        z.writestr("index.js", JS.replace("%s", json.dumps(info, ensure_ascii=False, indent=1)))
        json_en("manifest.json", manifiesto)
        z.writestr("data.bak/", "")
        json_en("data.bak/ext.json", datos_ext)
        json_en("data.bak/categroy.json", datos_cat)            # así lo escribe Makeblock
        json_en("data.bak/block.json", datos_bloques)
        json_en("data.bak/translate.json", [])
        json_en("data.bak/facepanel.json", [])
        z.writestr("imgs/", "")
        for nombre in ("icono.png", "portada.png"):
            z.writestr(f"imgs/{nombre}", (iconos / nombre).read_bytes())
        z.writestr("i18n/", "")
        for i in IDIOMAS:
            json_en(f"i18n/{i}.json", traducciones[i])
    return b.getvalue()


# --- Proyecto de ejemplo -----------------------------------------------------------------

def proyecto(texto: str, version: str) -> bytes:
    """Un .mblock con el programa montado: usar el modelo y, por siempre, medir, mostrar y enviar por el cable."""
    def bloque(op, siguiente=None, padre=None, **entradas):
        return {"opcode": op, "next": siguiente, "parent": padre, "inputs": entradas, "fields": {}, "shadow": False,
                "topLevel": padre is None, **({"x": 60, "y": 60} if padre is None else {})}

    bloques = {
        "emml_a": bloque("cyberpi.cyberpi_when_launch", "emml_b"),
        "emml_b": bloque(f"{ID}.usar", "emml_c", "emml_a", TEXTO=[1, [10, texto]]),
        "emml_c": bloque("control_forever", None, "emml_b", SUBSTACK=[2, "emml_d"]),
        "emml_d": bloque(f"{ID}.medir", "emml_e", "emml_c"),
        "emml_e": bloque(f"{ID}.mostrar", "emml_f", "emml_d"),
        "emml_f": bloque(f"{ID}.enviar", None, "emml_e"),
    }
    entrada = zipfile.ZipFile(io.BytesIO(cyberpi.proyecto("")))
    escena, estado = (json.loads(entrada.read(n)) for n in ("project.json", "mscratch.json"))
    placa = next(x for x in escena["targets"] if x.get("deviceId") == "cyberpi")
    placa.update(blocks=bloques, loadedExtIds=[ID], editorMode="block")
    escena["extensions"] = ["cyberpi-cyberpi", ID.split("_")[0]]        # así los nombra mBlock
    sprite = next(x for x in estado["spritesState"].values() if x["deviceId"] == "cyberpi")
    sprite["editorMode"] = "block"
    sprite.pop("codes")
    estado["extensions"][ID] = {"isScratch": False, "version": version}
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n in entrada.namelist():
            z.writestr(n, {"project.json": json.dumps(escena, ensure_ascii=False),
                           "mscratch.json": json.dumps(estado, ensure_ascii=False)}.get(n) or entrada.read(n))
    return b.getvalue()
