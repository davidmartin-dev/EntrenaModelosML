"""Módulos experimentales (2.0, fase 5): se instalan desde un .zip y van marcados.

«Entiende frases» necesita el modelo de frases (433 MB). La prueba lo busca en la carpeta de la
variable EMML_FRASES_PESOS (con tokenizer.json y model.safetensors) y, si no está, se salta.
"""

import io
import json
import os
import re
import runpy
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
    archivos = runpy.run_path(str(RAIZ / "empaquetar.py"))["archivos"](nombre)
    with zipfile.ZipFile(b, "w") as z:
        for ruta, f in archivos.items():
            z.write(f, ruta)
    return b.getvalue()


def test_manifiestos_experimentales_validos():
    from entrenamodelosml import exportadores
    from entrenamodelosml import modulos as mods

    m = mods.leer_manifiesto(RAIZ / "texto_frases")
    assert m["experimental"] and set(m["textos"]["es"]) == set(m["textos"]["en"])
    assert not mods.leer_manifiesto(CARPETA_INTEGRADOS.parent.parent / "modulos" / "integrados" / "texto_regresion")["experimental"]
    for nombre in ("espdl", "espnn"):
        e = exportadores.leer_manifiesto(RAIZ / nombre)
        assert e["experimental"] and bool(e["dependencias"]) == (nombre == "espdl")
        assert len(e["destinos"]) == 3
    assert mods.leer_manifiesto(RAIZ / "audio_sonidos")["experimental"]


@pytest.mark.parametrize("nombre", ["audio_palabras", "audio_sonidos", "comun_idf", "cyberpi_mblock", "espdl", "espnn", "kit_arduino", "kit_microbit",
                                    "microbit_makecode", "microbit_palabras", "numeros_kit_arduino", "numeros_kit_microbit", "numeros_microbit"])
def test_textos_completos_en_los_nueve_idiomas(nombre):
    """Mismas claves y mismas variables ({clases}, {pines}…) en todos los idiomas."""
    textos = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in (RAIZ / nombre / "locales").glob("*.json")}
    assert set(textos) == {"es", "en", "gl", "ca", "eu", "de", "fr", "it", "pt"}
    for idioma, t in textos.items():
        assert set(t) == set(textos["es"]), idioma
        for clave, texto in t.items():
            assert set(re.findall(r"\{\w+\}", texto)) == set(re.findall(r"\{\w+\}", textos["es"][clave])), (idioma, clave)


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

def _hay_paquetes_espdl() -> bool:
    from entrenamodelosml import exportadores
    from entrenamodelosml.modulos import dependencias_que_faltan

    return not dependencias_que_faltan(exportadores.leer_manifiesto(RAIZ / "espdl"))


def test_espdl_se_instala_marcado_y_pide_pytorch(app, admin, monkeypatch):
    """Sin PyTorch el exportador se instala, sale marcado y sin destinos hasta instalar sus paquetes."""
    import importlib.util

    from entrenamodelosml import exportadores, paquetes

    r = _subir(admin, _zip("espdl"))
    assert r.status_code == 201, r.text
    x = next(e for e in admin.get("/api/admin/exportadores").json()["exportadores"] if e["id"] == "espdl")
    assert x["experimental"] and x["destinos"] == ["esp32s3_espdl", "esp32s31_espdl", "esp32p4_espdl"]
    cfg = app.state.config
    hay_todo = _hay_paquetes_espdl()
    assert ("esp32s3_espdl" in exportadores.por_destino(cfg.datos)) == hay_todo
    if importlib.util.find_spec("torch") is None:
        assert "torch" in x["faltan"]
    d = admin.get("/api/admin/exportadores/espdl/dependencias").json()
    assert d["opciones"] == ["--extra-index-url", "https://download.pytorch.org/whl/cpu"]
    # esp-ppq va dentro del módulo: pip instalaría con él un onnx sin compilar para Python 3.14.
    assert d["espacio_mb"] == 1500 and "torch" in d["paquetes"] and not any("ppq" in p for p in d["paquetes"])
    assert list((exportadores.carpeta_instalados(cfg.datos) / "espdl" / "paquetes").glob("esp_ppq-*.whl"))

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
                              "https://download.pytorch.org/whl/cpu", *d["paquetes"]]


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
    if not _hay_paquetes_espdl():
        pytest.skip("sin PyTorch, onnx… (dependencias del exportador ESP-DL)")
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
                  "main/red.h", "main/red.cpp", "main/prueba.h", "main/modelo/modelo.espdl", "enviar.py", "LEEME.md", "modelo.onnx"):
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
    import onnx
    for n in onnx.load(carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "modelo.onnx").graph.node:
        if n.op_type == "Conv":                                    # sin «dilations», ESP-DL reinicia la placa
            assert "dilations" in {a.name for a in n.attribute}
    # La segunda descarga no vuelve a cuantizar.
    antes = (carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "modelo.espdl").stat().st_mtime_ns
    (tmp_path / "s2").mkdir()
    exportar(tmp_path / "s2")
    assert (carpeta_modelo / "espdl" / f"{objetivo}_{bits}" / "modelo.espdl").stat().st_mtime_ns == antes


# --- Proyecto común de ESP-IDF y ESP-NN ----------------------------------------------------

def _red_de_sonido(rasgos: dict):
    """Red mínima (media y densa) sobre un espectro, para probar el proyecto sin entrenar."""
    from entrenamodelosml.modulos.comun import portable

    tramas, bandas = (99, 64) if rasgos["tipo"] == "yamnet" else (49, 40)
    densa = np.array([[1.5, -1.5]], np.float32)
    red = {"entrada": [tramas, bandas, 1], "nodos": [
        {"op": "media", "x": [0]},
        {"op": "densa", "x": [1], "w": portable.tabla(densa), "b": portable.tabla(np.zeros(2)), "act": "softmax"}]}
    return portable.modelo("audio", "prueba", ["Golpe", "Ruido de fondo"], rasgos, {"tipo": "ninguna"}, red=red,
                           tflite=portable.tflite_info("modelo_int8.tflite", rasgos))


def _rasgos_sonido(tipo: str) -> dict:
    from entrenamodelosml.modulos.comun import portable

    if tipo == "log_mel":
        return {"tipo": "log_mel", "ventana": 480, "salto": 320, "fft": 512, "bandas": 40, "fmin": 20, "fmax": 8000,
                "eps": 1e-6, "media": -5.0, "desviacion": 3.0}
    mel = np.zeros((257, 64), np.float32)                       # filtros triangulares: basta con la forma
    for b in range(64):
        mel[5 + 3 * b:12 + 3 * b, b] = [0.2, 0.5, 0.8, 1, 0.8, 0.5, 0.2]
    return {"tipo": "yamnet", "ventana": 400, "salto": 160, "fft": 512, "eps": 0.001, "parche": 99, "salto_parche": 48,
            "mel": portable.tabla(mel)}


def _exportar_espnn(tmp_path, monkeypatch, tipo, destino, opciones, idioma="es") -> tuple[Path, dict]:
    from entrenamodelosml import exportadores
    from entrenamodelosml.exportadores.api import Exportacion

    man = exportadores.leer_manifiesto(RAIZ / "espnn")
    exp = exportadores.cargar(RAIZ / "espnn", man)
    monkeypatch.setitem(type(exp).exportar.__globals__, "ops_tflite", lambda datos: [9, 25, 40])
    modelo = json.loads(json.dumps(_red_de_sonido(_rasgos_sonido(tipo))))
    carpeta = tmp_path / "modelo"
    carpeta.mkdir()
    (carpeta / "modelo_int8.tflite").write_bytes(bytes(range(64)))
    forma = modelo["red"]["entrada"]
    np.savez(carpeta / "calibracion.npz", rasgos=np.random.default_rng(0).normal(-1, 1, (3, *forma)).astype(np.float16))
    salida = tmp_path / "s"
    salida.mkdir()
    ruta = exp.exportar(Exportacion(
        modelo=modelo, carpeta_modelo=carpeta, destino=destino, nombre="Sonidos", idioma=idioma, salida=salida,
        opciones=exportadores.validar_opciones(man, destino, opciones, "audio"), t=exportadores.traductor(man, idioma)))
    with zipfile.ZipFile(ruta) as z:
        z.extractall(tmp_path / "p")
    return next((tmp_path / "p").iterdir()), modelo


@pytest.mark.parametrize("destino,opciones,idioma", [
    ("esp32s3_espnn", {"entrada": "microfono", "placa_s3": "xiao_esp32s3"}, "es"),
    ("esp32s31_espnn", {"entrada": "microfono"}, "eu"),
    ("esp32p4_espnn", {"entrada": "serie", "revision_p4": "v1"}, "en"),
])
def test_espnn_genera_el_proyecto(tmp_path, monkeypatch, destino, opciones, idioma):
    p, _ = _exportar_espnn(tmp_path, monkeypatch, "yamnet", destino, opciones, idioma)
    for f in p.rglob("*"):
        if f.is_file() and f.suffix != ".tflite":
            assert "{{" not in f.read_text(encoding="utf-8"), f
    cabecera = (p / "main/modelo.h").read_text(encoding="utf-8")
    componentes = (p / "main/idf_component.yml").read_text(encoding="utf-8")
    assert "esp-tflite-micro" in componentes and "esp-dsp" in componentes and "esp-dl" not in componentes
    assert "#define EMML_ENTRADA 6336" in cabecera and "r.AddFullyConnected();" in cabecera
    assert "#define EMML_PRUEBA 1" in cabecera and (p / "main/prueba.h").exists()
    micro = opciones["entrada"] == "microfono"
    assert (p / "main/microfono.h").exists() == micro
    if micro:
        assert "#define EMML_CLASE_FONDO 1 " in cabecera                    # «Ruido de fondo»
    objetivo = destino.split("_")[0]
    ajustes = (p / f"sdkconfig.defaults.{objetivo}").read_text(encoding="utf-8")
    assert ("MAIN_TASK_AFFINITY_CPU1=y" in ajustes) == (objetivo == "esp32s31")
    assert ("SELECTS_REV_LESS_V3=y" in ajustes) == (objetivo == "esp32p4")
    leeme = (p / "LEEME.md").read_text(encoding="utf-8")
    assert f"idf.py set-target {objetivo}" in leeme and ("6.1" in leeme) == (objetivo == "esp32s31")
    compile((p / "enviar.py").read_text(encoding="utf-8"), "enviar.py", "exec")


def test_autocomprobacion_con_imagenes_en_otra_escala(tmp_path):
    """MobileNet 96: el .tflite recibe píxeles de 0 a 255 y la red de la plataforma, de -1 a 1."""
    from types import SimpleNamespace

    from entrenamodelosml import exportadores
    from entrenamodelosml.exportadores.motor import motor
    from entrenamodelosml.modulos.comun import portable

    exp = exportadores.cargar(RAIZ / "espnn", exportadores.leer_manifiesto(RAIZ / "espnn"))
    preparar = type(exp).exportar.__globals__["_comun"]().Proyecto._prueba_h
    red = {"entrada": [4, 4, 1], "nodos": [
        {"op": "media", "x": [0]},
        {"op": "densa", "x": [1], "w": portable.tabla(np.array([[2.0, -2.0]], np.float32)),
         "b": portable.tabla(np.zeros(2)), "act": "softmax"}]}
    m = json.loads(json.dumps(portable.modelo("imagen", "prueba", ["a", "b"], portable.rasgos_imagen(4, True, 1 / 127.5, -1.0),
                                              {"tipo": "ninguna"}, red=red)))
    pixeles = np.random.default_rng(1).integers(150, 255, (1, 4, 4, 1)).astype(np.uint8)
    np.savez(tmp_path / "calibracion.npz", pixeles=pixeles)
    yo = SimpleNamespace(e=SimpleNamespace(carpeta_modelo=tmp_path), m=m, audio=False, t=lambda c: c)
    esperado = np.asarray(motor.Red(m["red"])(pixeles[0].astype(np.float32) / 127.5 - 1)).ravel()
    for rasgos in (portable.rasgos_imagen(4, True, 1, 0), m["rasgos"]):
        texto = preparar(yo, rasgos)
        prob = [float(v.rstrip("f")) for v in re.search(r"PROB\[\w+\] = \{(.*?)\}", texto)[1].split(", ")]
        assert np.abs(np.array(prob) - esperado).max() < 0.01


PROGRAMA_PC = r"""
#include <cstdio>
#include <complex>
#include <vector>
#include "espectro.h"
#include "detector.h"
#include "prueba.h"
void fftIniciar() {}
void fftCompleja(float *z) {          // DFT directa: en la placa la hace ESP-DSP
  std::vector<std::complex<double>> s(EMML_FFT / 2 + 1);
  for (int k = 0; k <= EMML_FFT / 2; k++)
    for (int n = 0; n < EMML_FFT; n++) s[k] += double(z[2 * n]) * std::polar(1.0, -2 * M_PI * ((long)k * n % EMML_FFT) / EMML_FFT);
  for (int k = 0; k <= EMML_FFT / 2; k++) { z[2 * k] = s[k].real(); z[2 * k + 1] = s[k].imag(); }
}
int main(int argc, char **argv) {
  static int16_t pcm[24000];
  static float x[EMML_ENTRADA], y[EMML_ENTRADA];
  FILE *f = fopen(argv[1], "rb");
  if (fread(pcm, 2, 24000, f) != 24000) return 1;
  espectroSonido(pcm, 16000, x);
  static EspectroContinuo c;
  for (int i = 0; i < EMML_VENTANA + (EMML_TRAMAS - 1) * EMML_SALTO + 5 * EMML_SALTO; i++) c.anadir(pcm[i]);
  c.copiar(y);
  FILE *g = fopen(argv[2], "wb");
  fwrite(x, 4, EMML_ENTRADA, g);
  fwrite(y, 4, EMML_ENTRADA, g);
  fclose(g);
  Detector d;                                       // golpe, golpe, golpe, dudas, silencio...; el fondo no avisa
  const float P[][2] = {{0.1f, 0.9f}, {0.9f, 0.1f}, {0.2f, 0.8f}, {0.9f, 0.1f}, {0.95f, 0.05f}, {0.5f, 0.5f}, {0.3f, 0.7f},
                        {0.9f, 0.1f}, {0.2f, 0.8f}, {0.2f, 0.8f}, {0, 0}, {0.1f, 0.9f}, {0.1f, 0.9f}, {0.1f, 0.9f}};
  int ms = 0;
  for (auto &p : P) {
    const Evento e = d.nuevo(p[0] + p[1] == 0 ? nullptr : p, ms);
    if (e.tipo != Evento::NADA) printf("%s %d %d %.2f %d\n", e.tipo == Evento::INICIO ? "INICIO" : "FIN", ms, e.clase, e.prob, e.duracionMs);
    ms += 250;
  }
  return EMML_PRUEBA_PROB[0] + EMML_PRUEBA_PROB[1] > 0.99f ? 0 : 2;
}
"""


@pytest.mark.parametrize("tipo", ["yamnet", "log_mel"])
def test_espectro_y_detector_de_la_placa(tmp_path, monkeypatch, tipo):
    """El C++ de la placa calcula el mismo espectro que la plataforma, también trama a trama, y el
    detector avisa una vez de cuándo empieza y acaba cada sonido."""
    gxx = shutil.which("g++")
    if not gxx:
        pytest.skip("sin compilador de C++")
    p, modelo = _exportar_espnn(tmp_path, monkeypatch, tipo, "esp32s3_espnn", {"entrada": "microfono"})
    (tmp_path / "pc.cpp").write_text(PROGRAMA_PC, encoding="utf-8")
    subprocess.run([gxx, "-std=c++17", "-O2", "-I", str(p / "main"), str(tmp_path / "pc.cpp"), "-o", str(tmp_path / "pc")],
                   check=True, capture_output=True, text=True)
    t = np.arange(24000) / 16000
    x = 0.4 * np.sin(2 * np.pi * (300 + 900 * t) * t) + 0.05 * np.random.default_rng(3).normal(size=24000)
    pcm = np.round(x * 20000).astype("<i2")
    (tmp_path / "x.raw").write_bytes(pcm.tobytes())
    r = subprocess.run([str(tmp_path / "pc"), str(tmp_path / "x.raw"), str(tmp_path / "y.raw")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    motor = _motor_py()
    rasgos = modelo["rasgos"]

    def espectro(audio):
        audio = audio.astype(np.float32) / 32768
        if tipo == "yamnet":
            return motor.parches_yamnet(audio, rasgos, motor.tabla(rasgos["mel"]))[0]
        return (motor.log_mel(audio, rasgos) - rasgos["media"]) / rasgos["desviacion"]

    y = np.fromfile(tmp_path / "y.raw", "<f4").reshape(2, *modelo["red"]["entrada"][:2])
    assert np.abs(y[0] - espectro(pcm[:16000])).max() < 2e-3
    # El último segundo, cinco tramas después. La última trama de YAMNet pasa 5 ms del segundo: la
    # plataforma la completa con ceros y el micrófono, con sonido.
    inicio = 5 * rasgos["salto"]
    assert np.abs(y[1] - espectro(pcm[inicio:inicio + 16000]))[:-1].max() < 2e-3
    assert r.stdout.split("\n")[:-1] == ["INICIO 1000 0 0.95 0", "FIN 2500 0 0.95 1750"]


def test_operaciones_de_un_tflite():
    """La lectura mínima del .tflite encuentra las operaciones (si hay TensorFlow para crearlo)."""
    tf = pytest.importorskip("tensorflow")
    from entrenamodelosml import exportadores

    man = exportadores.leer_manifiesto(RAIZ / "espnn")
    g = type(exportadores.cargar(RAIZ / "espnn", man)).exportar.__globals__

    @tf.function(input_signature=[tf.TensorSpec([1, 8], tf.float32)])
    def red(x):
        return tf.nn.softmax(tf.matmul(x, tf.ones([8, 3])))

    datos = tf.lite.TFLiteConverter.from_concrete_functions([red.get_concrete_function()]).convert()
    assert g["ops_tflite"](datos) == [9, 25]
    assert {9, 25} <= set(g["OPS"])


# --- Detector de sonidos para placas --------------------------------------------------------

def test_detector_de_sonidos_en_todos_los_motores(tmp_path):
    """Entrena con sonidos sintéticos; el modelo portable y la red de 8 bits dan lo mismo que el módulo."""
    pytest.importorskip("tf_keras")
    from entrenamodelosml import modulos, pesos
    from entrenamodelosml.modulos.api import Control, Datos

    if not pesos.ruta("yamnet").exists():
        pytest.skip("sin los pesos de YAMNet (entrenamodelosml descargar-pesos)")
    import wave

    rng = np.random.default_rng(0)
    t = np.arange(16000) / 16000
    ejemplos = []
    for i in range(16):
        x = (0.5 * np.sin(2 * np.pi * rng.uniform(700, 1100) * t) if i % 2 else
             rng.normal(size=16000) * 0.4 * np.exp(-t * rng.uniform(8, 20)))
        ruta = tmp_path / f"{i}.wav"
        with wave.open(str(ruta), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes((np.clip(x, -1, 1) * 32000).astype("<i2").tobytes())
        ejemplos.append((ruta, i % 2))
    man = modulos.leer_manifiesto(RAIZ / "audio_sonidos")
    mod = modulos.cargar_algoritmo(RAIZ / "audio_sonidos", man)
    salida = tmp_path / "m"
    salida.mkdir()
    parametros = {"tamano": "pequeno", "aumentacion": "0", "regularizacion": 10.0, "validacion": "0"}
    metricas = mod.entrenar(Datos("audio", ["golpe", "pitido"], ejemplos), parametros,
                            Control(lambda *a: "seguir", False), salida, salida)
    assert metricas["exactitud_int8"] == 1.0 and metricas["tflite_kb"] < 250
    rutas = [r for r, _ in ejemplos[:4]]
    ref = np.asarray(mod.predecir(salida, rutas))
    assert (ref.argmax(1) == [0, 1, 0, 1]).all()
    portable = json.loads(json.dumps(mod.portable(salida)))
    otro = _motor_py().Modelo(portable)
    assert np.abs(np.array([otro.probabilidades(str(r)) for r in rutas]) - ref).max() < 1e-3
