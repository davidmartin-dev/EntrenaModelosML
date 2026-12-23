"""Módulos experimentales (2.0, fase 5): se instalan desde un .zip y van marcados.

«Entiende frases» necesita el modelo de frases (433 MB). La prueba lo busca en la carpeta de la
variable EMML_FRASES_PESOS (con tokenizer.json y model.safetensors) y, si no está, se salta.
"""

import io
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pytest
from test_administracion import _subir
from test_exportadores import _descargar, _motor_py, _portable
from test_numeros_exportadores import java  # noqa: F401  (fixture)
from test_pruebas import _entrenar

from entrenamodelosml import cola
from entrenamodelosml.exportadores import CARPETA_INTEGRADOS
from entrenamodelosml.exportadores.api import CARPETA_MOTOR

RAIZ = Path(__file__).parent.parent / "modulos-experimentales"
PESOS = Path(os.environ.get("EMML_FRASES_PESOS", "/nada"))
FRASES = {
    "saludos": "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola\nbuenas noches\nhello\nbon dia",
    "despedidas": "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao adiós\nhasta pronto\ngoodbye\nadéu",
}
PRUEBA = ["hola amigos", "hasta la vista", "¡Buenos días, profe!", "ADIÓS, ÑANDÚ", "see you later", "bona tarda",
          "e-mail: ana@cole.es", ""]


def _zip(nombre: str) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for f in sorted((RAIZ / nombre).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, f"{nombre}/{f.relative_to(RAIZ / nombre).as_posix()}")
    return b.getvalue()


def test_manifiestos_experimentales_validos():
    from entrenamodelosml import exportadores
    from entrenamodelosml import modulos as mods

    m = mods.leer_manifiesto(RAIZ / "texto_frases")
    assert m["experimental"] and set(m["textos"]["es"]) == set(m["textos"]["en"])
    assert not mods.leer_manifiesto(CARPETA_INTEGRADOS.parent.parent / "modulos" / "integrados" / "texto_regresion")["experimental"]
    if (RAIZ / "espdl").exists():
        e = exportadores.leer_manifiesto(RAIZ / "espdl")
        assert e["experimental"] and e["dependencias"]


@pytest.fixture
def frases(app, admin, docente, monkeypatch):
    if not (PESOS / "model.safetensors").exists():
        pytest.skip("sin el modelo de frases (EMML_FRASES_PESOS)")
    destino = Path(app.state.config.datos) / "pesos" / "frases_multilingue"
    destino.mkdir(parents=True)
    for f in ("tokenizer.json", "model.safetensors"):
        (destino / f).symlink_to(PESOS / f)
    monkeypatch.setenv("ENTRENAMODELOSML_DATOS", str(app.state.config.datos))
    r = _subir(admin, _zip("texto_frases"))
    assert r.status_code == 201, r.text
    assert cola.procesar_pendientes(app.state.config) == 1      # la prueba del módulo
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "texto_frases")
    assert m["experimental"] and m["habilitado"] and m["prueba"] == "correcto", m["prueba_mensaje"]
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Mis Frases", "clave": "clave1234", "tipo": "texto"}).json()
    base = f"/api/proyectos/{p['id']}"
    for nombre, texto in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": texto})
    return base, _entrenar(app, docente, base, "texto_frases", {"validacion": "0", "dimensiones": "64", "regularizacion": 0.1})


def test_entiende_frases_marcado_y_con_los_mismos_porcentajes(app, docente, frases, tmp_path, java):  # noqa: F811
    base, m = frases
    algoritmos = docente.get(f"{base}/algoritmos").json()["algoritmos"]
    a = next(x for x in algoritmos if x["id"] == "texto_frases")
    assert a["experimental"] and algoritmos[-1]["id"] == "texto_frases"     # los experimentales, al final
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(PRUEBA[:-1])}).json()
    ref = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    assert ref.argmax(1).tolist()[:3] == [0, 1, 0], ref
    # Descargas: solo TurboWarp, App Inventor, Python y HTML, y la tarjeta no lleva marca (el exportador no es experimental).
    destinos = docente.get(f"{base}/modelos/{m['id']}/descargas").json()["destinos"]
    assert [d["destino"] for d in destinos] == ["turbowarp", "appinventor", "python", "html"]
    for destino in ("turbowarp", "appinventor", "python", "html"):
        r = _descargar(docente, base, m["id"], destino)
        assert r.status_code == 200 and len(r.content) < 12_000_000, (destino, len(r.content))
    portable = _portable(app, base, m["id"])
    assert portable["rasgos"]["tipo"] == "frases" and portable["rasgos"]["dimension"] == 64
    (tmp_path / "m.json").write_text(json.dumps(portable))
    motor = _motor_py().Modelo(portable)
    py = np.array([motor.probabilidades(f) for f in PRUEBA[:-1]])
    assert np.abs(py - ref).max() < 1e-5
    if shutil.which("node"):
        programa = (f"const E=require({json.dumps(str(CARPETA_MOTOR / 'motor.js'))});"
                    "const m=new E.Modelo(require('./m.json'));"
                    f"console.log(JSON.stringify({json.dumps(PRUEBA[:-1])}.map(f=>m.probabilidades(f))))")
        s = subprocess.run(["node", "-e", programa], cwd=tmp_path, capture_output=True, text=True)
        assert s.returncode == 0, s.stderr
        assert np.abs(np.array(json.loads(s.stdout)) - ref).max() < 1e-5
    if java:
        s = subprocess.run([*java, str(tmp_path / "m.json")], input="\n".join(PRUEBA[:-1]) + "\n", capture_output=True, text=True)
        assert s.returncode == 0, s.stderr
        jv = np.array([[float(v) for v in linea.split()] for linea in s.stdout.splitlines()])
        assert np.abs(jv - ref).max() < 1e-5


# --- ESP-DL ------------------------------------------------------------------------------

def test_espdl_se_instala_marcado_y_pide_pytorch(app, admin, monkeypatch):
    """Sin PyTorch el exportador se instala, sale marcado y sin destinos hasta instalar sus paquetes."""
    import importlib.util

    from entrenamodelosml import exportadores, paquetes

    r = _subir(admin, _zip("espdl"))
    assert r.status_code == 201, r.text
    x = next(e for e in admin.get("/api/admin/exportadores").json()["exportadores"] if e["id"] == "espdl")
    assert x["experimental"] and x["destinos"] == ["esp32s3_espdl", "esp32p4_espdl"]
    cfg = app.state.config
    hay_torch = importlib.util.find_spec("torch") is not None and importlib.util.find_spec("esp_ppq") is not None
    assert ("esp32s3_espdl" in exportadores.por_destino(cfg.datos)) == hay_torch
    if not hay_torch:
        assert "torch" in x["faltan"]
    d = admin.get("/api/admin/exportadores/espdl/dependencias").json()
    assert d["opciones"] == ["--extra-index-url", "https://download.pytorch.org/whl/cpu", "--ignore-requires-python"]
    assert d["espacio_mb"] == 1500 and "esp-ppq" in d["paquetes"]

    ordenes = []

    class Hecho:
        returncode, stdout, stderr = 0, "ok", ""

    monkeypatch.setattr(paquetes.subprocess, "run", lambda orden, **k: ordenes.append(orden) or Hecho())
    cfg.modulos_instalar_dependencias = True
    assert admin.post("/api/admin/exportadores/espdl/dependencias").status_code == 202
    for _ in range(100):
        if ordenes and paquetes.estado_pip("exportador:espdl")["estado"] != "instalando":
            break
        import time
        time.sleep(0.05)
    assert ordenes[0][3:] == ["install", "--disable-pip-version-check", "--no-input", "--extra-index-url",
                              "https://download.pytorch.org/whl/cpu", "--ignore-requires-python",
                              "torch", "torchvision", "esp-ppq", "onnx", "onnxruntime"]


def _red_de_prueba(lado=16):
    """CNN mínima (conv, maxpool, media, densa) que separa imágenes rojizas de azuladas."""
    from entrenamodelosml.modulos.comun import portable

    rng = np.random.default_rng(1)
    w = rng.normal(0, 0.3, (3, 3, 3, 4)).astype(np.float32)
    w[:, :, 0, 0] += 0.5
    w[:, :, 2, 1] += 0.5
    densa = np.array([[2, -2], [-2, 2], [0.3, -0.3], [-0.3, 0.3]], np.float32)
    red = {"entrada": [lado, lado, 3], "nodos": [
        {"op": "conv", "x": [0], "w": portable.tabla(w), "b": portable.tabla(np.zeros(4)), "paso": [1, 1],
         "relleno": [1, 1, 1, 1], "act": "relu"},
        {"op": "maxpool", "x": [1], "tam": [2, 2], "paso": [2, 2], "relleno": [0, 0, 0, 0]},
        {"op": "media", "x": [2]},
        {"op": "densa", "x": [3], "w": portable.tabla(densa), "b": portable.tabla(np.zeros(2)), "act": "softmax"}]}
    modelo = portable.modelo("imagen", "imagen_cnn", ["rojo", "azul"],
                             portable.rasgos_imagen(lado, False, 1 / 255, 0.0), {"tipo": "ninguna"}, red=red)
    imagenes = rng.integers(0, 80, (24, lado, lado, 3)).astype(np.uint8)
    imagenes[:12, :, :, 0] += 150
    imagenes[12:, :, :, 2] += 150
    return modelo, imagenes


@pytest.mark.parametrize("destino,opciones", [("esp32s3_espdl", {"entrada": "camara"}), ("esp32p4_espdl", {"bits": "16"})])
def test_espdl_cuantiza_y_genera_el_proyecto(tmp_path, destino, opciones):
    import importlib.util

    if importlib.util.find_spec("torch") is None or importlib.util.find_spec("esp_ppq") is None:
        pytest.skip("sin PyTorch ni esp-ppq (dependencias del exportador ESP-DL)")
    from entrenamodelosml import exportadores
    from entrenamodelosml.exportadores.api import Exportacion

    man = exportadores.leer_manifiesto(RAIZ / "espdl")
    exp = exportadores.cargar(RAIZ / "espdl", man)
    modelo, imagenes = _red_de_prueba()
    carpeta_modelo = tmp_path / "modelo"
    carpeta_modelo.mkdir()
    (tmp_path / "s").mkdir()

    def exportar(salida):
        e = Exportacion(modelo=json.loads(json.dumps(modelo)), carpeta_modelo=carpeta_modelo, destino=destino,
                        nombre="Colores Ñ", opciones=exportadores.validar_opciones(man, destino, opciones, "imagen"),
                        idioma="es", t=exportadores.traductor(man, "es"), salida=salida)
        return exp.exportar(e)

    with pytest.raises(Exception, match="otra vez"):
        exportar(tmp_path / "s")                                   # sin calibracion.npz: volver a entrenar
    np.savez_compressed(carpeta_modelo / "calibracion.npz", pixeles=imagenes)
    ruta = exportar(tmp_path / "s")
    objetivo = destino.split("_")[0]
    bits = int(opciones.get("bits", 8))
    informe = json.loads((carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "informe.json").read_text())
    assert informe["diferencia_onnx"] < 1e-4 and informe["coinciden"] >= 0.9 and informe["bits"] == bits
    with zipfile.ZipFile(ruta) as z:
        nombres = set(z.namelist())
        raiz = f"colores_n_{destino}/"
        for f in ("CMakeLists.txt", "partitions.csv", "sdkconfig.defaults", f"sdkconfig.defaults.{objetivo}",
                  "main/CMakeLists.txt", "main/idf_component.yml", "main/app_main.cpp", "main/modelo.h",
                  "main/modelo/modelo.espdl", "enviar.py", "LEEME.md", "modelo.onnx"):
            assert raiz + f in nombres, f
        cabecera = z.read(raiz + "main/modelo.h").decode()
        componentes = z.read(raiz + "main/idf_component.yml").decode()
        leeme = z.read(raiz + "LEEME.md").decode()
        assert '"rojo", "azul"' in cabecera and "#define EMML_LADO 16" in cabecera and "#define EMML_CANALES 3" in cabecera
        assert ("esp32-camera" in componentes) == (opciones.get("entrada") == "camara")
        assert ("pin_xclk = 10" in cabecera) == (opciones.get("entrada") == "camara")
        assert f"idf.py set-target {objetivo}" in leeme and "{" not in leeme.split("##")[1]
        assert "{{" not in z.read(raiz + "main/app_main.cpp").decode()
        compile(z.read(raiz + "enviar.py").decode(), "enviar.py", "exec")
    # La segunda descarga no vuelve a cuantizar.
    antes = (carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "modelo.espdl").stat().st_mtime_ns
    (tmp_path / "s2").mkdir()
    exportar(tmp_path / "s2")
    assert (carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "modelo.espdl").stat().st_mtime_ns == antes
