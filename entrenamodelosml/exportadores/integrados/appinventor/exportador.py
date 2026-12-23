"""App Inventor: extensión .aix (genérica, una por idioma), el modelo (.json) y una app .aia de ejemplo.

La .aix se compila con java/construir_aix.py y se guarda en recursos/aix/: el servidor no
necesita las herramientas de App Inventor. La app de ejemplo se escribe aquí, con versiones de
formato de App Inventor de 2024 (YaVersion 226), que las versiones nuevas actualizan al abrirla.
"""

from __future__ import annotations

import io
import json
import zipfile
import zlib
from xml.sax.saxutils import escape

from entrenamodelosml.exportadores.api import Base, ErrorExportacion

YA_VERSION = "226"
LENGUAJE_BLOQUES = "36"
VERSIONES = {"Form": "31", "Button": "7", "Label": "5", "TextBox": "13", "Camera": "3", "Image": "6",
             "ImagePicker": "5", "HorizontalArrangement": "4"}
COMPONENTE = "EntrenaModelosML"
PAQUETE = "es.entrenamodelosml"


class Exportador(Base):
    def _aix(self, idioma: str) -> tuple[bytes, dict]:
        """La .aix del idioma (o la del castellano) y los nombres de sus bloques."""
        for i in (idioma, idioma.split("-")[0], "es"):
            ruta = self.recurso(f"aix/entrenamodelosml-{i}.aix")
            if ruta.exists():
                textos = json.loads((self.carpeta / "locales" / f"{i}.json").read_text(encoding="utf-8"))
                return ruta.read_bytes(), {k[4:]: v for k, v in textos.items() if k.startswith("aix.")}
        raise ErrorExportacion("falta la extensión .aix compilada")

    def exportar(self, e):
        t, m, nombre = e.t, e.modelo, e.nombre_archivo
        aix, bloques = self._aix(e.idioma)
        modelo = json.dumps({k: v for k, v in m.items() if k != "tflite"}, ensure_ascii=False, separators=(",", ":"))
        archivo_modelo = f"{nombre}.json"
        e.avance(1, 3, "empaquetando")
        aia = app_ejemplo(m["tipo"], nombre, e.nombre, archivo_modelo, modelo, aix, bloques, t,
                          columnas=m["rasgos"].get("columnas") or [])
        ruta = e.salida / f"{nombre}_appinventor.zip"
        carpeta = f"{nombre}_appinventor"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"{carpeta}/entrenamodelosml.aix", aix)
            z.writestr(f"{carpeta}/{archivo_modelo}", modelo)
            z.writestr(f"{carpeta}/{nombre}_ejemplo.aia", aia)
            z.writestr(f"{carpeta}/LEEME.md", t("leeme", proyecto=e.nombre, aix="entrenamodelosml.aix",
                                                 modelo=archivo_modelo, aia=f"{nombre}_ejemplo.aia") + "\n\n" + e.resumen() + "\n")
        e.avance(2, 3, "empaquetando")
        return ruta


# --- App de ejemplo (.aia) ---------------------------------------------------------------

def _componente(nombre: str, tipo: str, **props) -> dict:
    c = {"$Name": nombre, "$Type": tipo, "$Version": VERSIONES.get(tipo, "2"), "Uuid": str(zlib.crc32(nombre.encode()) % 10**9)}
    c.update({k: str(v) for k, v in props.items()})
    return c


class _Xml:
    def __init__(self):
        self.y = 20

    @staticmethod
    def evento(tipo, instancia, evento, cuerpo, generico=False, x=20, y=20, comentario=None):
        nota = f'<comment pinned="false" h="80" w="260">{escape(comentario)}</comment>' if comentario else ""
        return (f'<block type="component_event" x="{x}" y="{y}"><mutation component_type="{tipo}" '
                f'is_generic="{str(generico).lower()}" instance_name="{instancia}" event_name="{evento}"></mutation>'
                f'<field name="COMPONENT_SELECTOR">{instancia}</field>{nota}'
                f'<statement name="DO">{cuerpo}</statement></block>')

    @staticmethod
    def metodo(tipo, instancia, metodo, *argumentos, siguiente=""):
        args = "".join(f'<value name="ARG{i}">{a}</value>' for i, a in enumerate(argumentos))
        sig = f"<next>{siguiente}</next>" if siguiente else ""
        return (f'<block type="component_method"><mutation component_type="{tipo}" method_name="{metodo}" '
                f'is_generic="false" instance_name="{instancia}"></mutation>'
                f'<field name="COMPONENT_SELECTOR">{instancia}</field>{args}{sig}</block>')

    @staticmethod
    def poner(tipo, instancia, propiedad, valor, siguiente=""):
        sig = f"<next>{siguiente}</next>" if siguiente else ""
        return (f'<block type="component_set_get"><mutation component_type="{tipo}" set_or_get="set" '
                f'property_name="{propiedad}" is_generic="false" instance_name="{instancia}"></mutation>'
                f'<field name="COMPONENT_SELECTOR">{instancia}</field><field name="PROP">{propiedad}</field>'
                f'<value name="VALUE">{valor}</value>{sig}</block>')

    @staticmethod
    def leer(tipo, instancia, propiedad):
        return (f'<block type="component_set_get"><mutation component_type="{tipo}" set_or_get="get" '
                f'property_name="{propiedad}" is_generic="false" instance_name="{instancia}"></mutation>'
                f'<field name="COMPONENT_SELECTOR">{instancia}</field><field name="PROP">{propiedad}</field></block>')

    @staticmethod
    def parametro(nombre):
        return (f'<block type="lexical_variable_get"><mutation><eventparam name="{nombre}"></eventparam></mutation>'
                f'<field name="VAR">{nombre}</field></block>')

    @staticmethod
    def texto(valor):
        return f'<block type="text"><field name="TEXT">{escape(valor)}</field></block>'

    @staticmethod
    def partir(texto, separador):
        return (f'<block type="text_split"><mutation mode="SPLIT"></mutation><field name="OP">SPLIT</field>'
                f'<value name="TEXT">{texto}</value><value name="AT">{_Xml.texto(separador)}</value></block>')

    @staticmethod
    def unir(*partes):
        valores = "".join(f'<value name="ADD{i}">{p}</value>' for i, p in enumerate(partes))
        return f'<block type="text_join"><mutation items="{len(partes)}"></mutation>{valores}</block>'


def app_ejemplo(tipo: str, nombre: str, proyecto: str, archivo_modelo: str, modelo: str, aix: bytes,
                b: dict, t, columnas=()) -> bytes:
    """Proyecto .aia: pantalla con la entrada según el tipo, el resultado y los bloques que los unen."""
    app = nombre[:1].upper() + nombre[1:]
    X = _Xml
    visibles = [_componente("Instrucciones", "Label", Text=t(f"app_instrucciones_{tipo}", columnas=", ".join(columnas)),
                            Width="-2", HasMargins="True")]
    bloques = []
    if tipo == "texto":
        visibles += [_componente("Frase", "TextBox", Hint=t("app_pista"), Width="-2", MultiLine="True"),
                     _componente("BotonReconocer", "Button", Text=t("app_reconocer"), Width="-2")]
        bloques.append(X.evento("Button", "BotonReconocer", "Click",
                                X.metodo(COMPONENTE, f"{COMPONENTE}1", b["ReconocerTexto"],
                                         X.leer("TextBox", "Frase", "Text"))))
    elif tipo == "numeros":
        visibles += [_componente("Fila", "TextBox", Hint=t("app_pista_numeros", n=len(columnas)), Width="-2"),
                     _componente("BotonReconocer", "Button", Text=t("app_reconocer"), Width="-2")]
        bloques.append(X.evento("Button", "BotonReconocer", "Click",
                                X.metodo(COMPONENTE, f"{COMPONENTE}1", b["ReconocerNumeros"],
                                         X.partir(X.leer("TextBox", "Fila", "Text"), ","))))
    elif tipo == "imagen":
        botones = _componente("Botones", "HorizontalArrangement", Width="-2", AlignHorizontal="3")
        botones["$Components"] = [_componente("BotonFoto", "Button", Text=t("app_foto")),
                                  _componente("BotonGaleria", "ImagePicker", Text=t("app_galeria"))]
        visibles += [botones, _componente("Foto", "Image", Width="-2", Height="-1050", ScalePictureToFit="True")]
        reconocer = X.metodo(COMPONENTE, f"{COMPONENTE}1", b["ReconocerImagen"], X.parametro("image"))
        bloques += [
            X.evento("Button", "BotonFoto", "Click", X.metodo("Camera", "Camara", "TakePicture")),
            X.evento("Camera", "Camara", "AfterPicture",
                     X.poner("Image", "Foto", "Picture", X.parametro("image"), siguiente=reconocer), y=120),
            X.evento("ImagePicker", "BotonGaleria", "AfterPicking",
                     X.poner("Image", "Foto", "Picture", X.leer("ImagePicker", "BotonGaleria", "Selection"),
                             siguiente=X.metodo(COMPONENTE, f"{COMPONENTE}1", b["ReconocerImagen"],
                                                X.leer("ImagePicker", "BotonGaleria", "Selection"))), y=240),
        ]
    else:
        visibles.append(_componente("BotonEscuchar", "Button", Text=t("app_escuchar"), Width="-2"))
        bloques.append(X.evento("Button", "BotonEscuchar", "Click",
                                X.poner("Label", "Resultado", "Text", X.texto(t("app_escuchando")),
                                        siguiente=X.metodo(COMPONENTE, f"{COMPONENTE}1", b["EscucharUnSegundo"]))))
    visibles.append(_componente("Resultado", "Label", Text=t("app_resultado"), FontSize="24", FontBold="True",
                                Width="-2", TextAlignment="1", HasMargins="True"))
    no_visibles = [_componente(f"{COMPONENTE}1", COMPONENTE, **{b["ArchivoModelo"]: archivo_modelo})]
    no_visibles[0]["$Version"] = "2"
    if tipo == "imagen":
        no_visibles.append(_componente("Camara", "Camera"))
    bloques += [
        X.evento(COMPONENTE, f"{COMPONENTE}1", b["Reconocido"],
                 X.poner("Label", "Resultado", "Text",
                         X.unir(X.parametro(b["clase"]), X.texto(" ("), X.parametro(b["confianza"]), X.texto(" %)"))),
                 x=420, y=20, comentario=t("app_comentario")),
        X.evento(COMPONENTE, f"{COMPONENTE}1", b["Error"],
                 X.poner("Label", "Resultado", "Text", X.parametro(b["mensaje"])), x=420, y=180),
    ]
    formulario = {"authURL": ["ai2.appinventor.mit.edu"], "YaVersion": YA_VERSION, "Source": "Form",
                  "Properties": {"$Name": "Screen1", "$Type": "Form", "$Version": VERSIONES["Form"], "AppName": app,
                                 "Title": t("app_titulo", proyecto=proyecto), "AlignHorizontal": "3",
                                 "Scrollable": "True", "Sizing": "Responsive", "Uuid": "0",
                                 "$Components": visibles + no_visibles}}
    scm = "#|\n$JSON\n" + json.dumps(formulario, ensure_ascii=False) + "\n|#"
    bky = (f'<xml xmlns="http://www.w3.org/1999/xhtml">{"".join(bloques)}'
           f'<yacodeblocks ya-version="{YA_VERSION}" language-version="{LENGUAJE_BLOQUES}"></yacodeblocks></xml>')
    propiedades = "\n".join([
        f"main=appinventor.ai_emml.{app}.Screen1", f"name={app}", "assets=../assets", "source=../src",
        "build=../build", "versioncode=1", "versionname=1.0", "useslocation=False", f"aname={app}",
        "sizing=Responsive", "showlistsasjson=True", "tutorialurl=", "subsetjson=", "actionbar=True",
        "theme=AppTheme.Light.DarkActionBar", "color.primary=&FF2F7D6D", "color.primary.dark=&FF225C50",
        "color.accent=&FFFF9800", "defaultfilescope=App"]) + "\n"
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("youngandroidproject/project.properties", propiedades)
        z.writestr(f"src/appinventor/ai_emml/{app}/Screen1.scm", scm)
        z.writestr(f"src/appinventor/ai_emml/{app}/Screen1.bky", bky)
        z.writestr(f"assets/{archivo_modelo}", modelo)
        with zipfile.ZipFile(io.BytesIO(aix)) as ext:
            for info in ext.infolist():
                if not info.is_dir():
                    z.writestr(f"assets/external_comps/{info.filename}", ext.read(info))
    return salida.getvalue()
