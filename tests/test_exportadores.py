"""Exportadores (fase 6): formato portable, motores en otros lenguajes y sección de Descargas.

Comprueba que lo descargado reconoce igual que el servidor: el motor de Python (motor.py), el de
JavaScript (si hay node) y el de C++ de las placas (compilado con g++, si lo hay). Las pruebas con
TensorFlow se saltan sin el extra «redes».
"""

import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import wave
import zipfile
from pathlib import Path

import numpy as np
import pytest
from test_cola import FRASES
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import exportadores
from entrenamodelosml.exportadores import CARPETA_INTEGRADOS, leer_manifiesto
from entrenamodelosml.exportadores.api import CARPETA_MOTOR, identificador
from entrenamodelosml.exportadores.integrados.arduino.exportador import (
    OPS_TFLITE,
    ops_tflite,
)
from entrenamodelosml.modelos import Modulo

CON_TF = importlib.util.find_spec("tensorflow") is not None and importlib.util.find_spec("ai_edge_litert") is not None
DESTINOS = ["turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4", "micropython", "python", "html"]

PRUEBA_CPP = r"""
#include <cstdio>
#include <cstring>
#include <vector>
#include "emml.h"
int main(int argc, char** argv) {
  static float prob[EMML_CLASES];
#if EMML_TIPO_TEXTO
  static char linea[2048];
  while (fgets(linea, sizeof(linea), stdin)) {
    linea[strcspn(linea, "\n")] = 0;
    emml::clasificarTexto(linea, prob);
#else
  for (int a = 1; a < argc; a++) {
    std::vector<unsigned char> d(1 << 20);
    FILE* f = fopen(argv[a], "rb");
    size_t n = fread(d.data(), 1, d.size(), f);
    fclose(f);
    if (n != 32000) return 2;
    emml::clasificarAudio((const int16_t*)d.data(), prob);
#endif
    for (int c = 0; c < EMML_CLASES; c++) printf("%s%.9g", c ? " " : "", prob[c]);
    printf("\n");
  }
  return 0;
}
"""


def _motor_py():
    spec = importlib.util.spec_from_file_location("motor_prueba", CARPETA_MOTOR / "motor.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def texto(app, docente):
    p = _proyecto(docente, "texto", "Mis Frases")
    base = f"/api/proyectos/{p['id']}"
    for nombre, frases in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": frases})
    nb = _entrenar(app, docente, base, "texto_naive_bayes")
    rl = _entrenar(app, docente, base, "texto_regresion")
    return p, base, nb, rl


def _descargar(cliente, base, mid, destino, opciones=None, idioma="es"):
    r = cliente.get(f"{base}/modelos/{mid}/descargar/{destino}",
                    params={"opciones": json.dumps(opciones or {}), "idioma": idioma})
    assert r.status_code == 200, r.text
    return r


def _portable(app, base, mid):
    """El modelo portable que se usó en la última descarga (caché en la carpeta del modelo)."""
    pid = int(base.rsplit("/", 1)[1])
    from entrenamodelosml.cola import carpeta_modelo
    return json.loads((carpeta_modelo(app.state.config, pid, mid) / "portable.json").read_text(encoding="utf-8"))


def _probabilidades_servidor(cliente, base, mid, frases):
    r = cliente.post(f"{base}/probar", data={"modelos": str(mid), "texto": "\n".join(frases)}).json()
    return np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])


FRASES_PRUEBA = ["hola buenos días", "adiós, hasta mañana", "¿Qué tal estás?", "nos vemos luego", "HOLA a todos"]


# --- Manifiestos y textos ----------------------------------------------------------------

def test_exportadores_integrados_validos_y_traducidos():
    vistos = set()
    for carpeta in sorted(CARPETA_INTEGRADOS.iterdir()):
        if not (carpeta / "manifest.toml").exists():
            continue
        m = leer_manifiesto(carpeta)
        vistos.update(m["destinos"])
        es, en = m["textos"]["es"], m["textos"]["en"]
        assert set(es) == set(en), (carpeta.name, set(es) ^ set(en))
    assert vistos == set(DESTINOS)
    por = exportadores.por_destino(Path("/nada"))
    assert {d: m["id"] for d, (m, _) in por.items()} == {
        "turbowarp": "turbowarp", "appinventor": "appinventor", "esp32s3": "arduino", "esp32p4": "arduino",
        "unor4": "arduino", "micropython": "micropython", "python": "python", "html": "html"}


def test_opciones_por_destino_y_tipo():
    m = leer_manifiesto(CARPETA_INTEGRADOS / "arduino")
    nombres = lambda d, tipo: {o["nombre"]: [v["valor"] for v in o["opciones"]]
                               for o in exportadores.textos_de(m, d, "es", tipo)["opciones"]}
    assert nombres("esp32s3", "imagen")["entrada"] == ["serie", "camara"]
    assert nombres("esp32p4", "audio")["entrada"] == ["serie", "microfono"]
    assert nombres("unor4", "texto")["entrada"] == ["serie"] and "placa_s3" not in nombres("unor4", "texto")
    assert exportadores.validar_opciones(m, "esp32s3", {"entrada": "camara"}, "imagen")["entrada"] == "camara"
    with pytest.raises(ValueError):
        exportadores.validar_opciones(m, "esp32s3", {"entrada": "camara"}, "texto")
    assert identificador("Mis Frutas Ñ") == "mis_frutas_n" and identificador("3 en raya") == "m_3_en_raya"


# --- Descargas ---------------------------------------------------------------------------

def test_lista_de_destinos(docente, texto):
    _, base, nb, _ = texto
    r = docente.get(f"{base}/modelos/{nb['id']}/descargas", params={"idioma": "en"}).json()
    assert r["disponible"] and [d["destino"] for d in r["destinos"]] == DESTINOS
    assert all(re.fullmatch(r"\d+\.\d+\.\d+", d["version"]) for d in r["destinos"])
    unor4 = next(d for d in r["destinos"] if d["destino"] == "unor4")
    assert unor4["nombre"] == "Arduino UNO R4" and unor4["tiene_instrucciones"]
    assert {o["nombre"] for o in unor4["opciones"]} == {"placa_r4", "entrada"}
    i = docente.get("/api/exportadores/arduino/instrucciones", params={"destino": "esp32s3", "idioma": "en"}).json()
    assert i["nombre"] == "ESP32-S3" and "Arduino IDE" in i["markdown"]


@pytest.mark.parametrize("destino", DESTINOS)
def test_descargar_cada_destino(app, docente, texto, destino, tmp_path):
    _, base, nb, _ = texto
    r = _descargar(docente, base, nb["id"], destino, {})
    nombre = identificador("Mis Frases")
    if destino == "html":
        pagina = r.text
        assert pagina.startswith("<!DOCTYPE html>") and "EntrenaModelosML" in pagina and "saludos" in pagina
        return
    z = zipfile.ZipFile(io.BytesIO(r.content))
    archivos = set(z.namelist())
    raiz = f"{nombre}_{destino}/"
    esperados = {
        "turbowarp": [f"{nombre}.js", f"{nombre}_ejemplo.sb3", "LEEME.md"],
        "appinventor": ["entrenamodelosml.aix", f"{nombre}.json", f"{nombre}_ejemplo.aia", "LEEME.md"],
        "python": [f"{nombre}/__init__.py", f"{nombre}/motor.py", f"{nombre}/modelo.json", "ejemplo.py"],
        "micropython": [f"{nombre}.py", "main.py", "LEEME.md"],
        "esp32s3": [f"{nombre}/{nombre}.ino", f"{nombre}/modelo.h", f"{nombre}/emml.h", "enviar.py", "LEEME.md"],
    }
    esperados["esp32p4"] = esperados["unor4"] = esperados["esp32s3"]
    for a in esperados[destino]:
        assert raiz + a in archivos, (a, archivos)
    assert not list((app.state.config.datos / "tmp").iterdir())   # sin restos temporales
    # El LEEME lleva el resumen técnico: tipo, algoritmo, clases y ejemplos de cada una.
    leeme = z.read(raiz + "LEEME.md").decode()
    assert "## Resumen técnico del modelo" in leeme and "Textos" in leeme
    assert "Algoritmo de aprendizaje**: Naive Bayes" in leeme or "`texto_naive_bayes`" in leeme
    assert "| saludos | 6 |" in leeme and "| despedidas | 6 |" in leeme and "| **Total** | **12** |" in leeme  # sin validación
    if destino in ("esp32s3", "esp32p4", "unor4"):
        # Qué instalar y cómo configurar la placa para compilar en el ordenador del alumnado.
        assert "## Compilar y cargar en tu ordenador" in leeme and "arduino-cli compile --fqbn" in leeme
        assert "| Placa | " in leeme and "Chirale_TensorFlowLite" not in leeme  # texto clásico: sin librerías
        esperado = {"esp32s3": "Partition Scheme | Huge APP", "esp32p4": "Chip Variant",
                    "unor4": "Arduino UNO R4 Boards"}[destino]
        assert esperado in leeme, leeme
    if destino == "python":
        z.extractall(tmp_path)
        codigo = f"import {nombre} as m; print(m.predecir('hola buenos días')[0])"
        salida = subprocess.run([sys.executable, "-c", codigo], cwd=tmp_path / raiz, capture_output=True, text=True)
        assert salida.stdout.strip() == "saludos", salida.stderr
    if destino == "turbowarp":
        sb3 = zipfile.ZipFile(io.BytesIO(z.read(raiz + f"{nombre}_ejemplo.sb3")))
        proyecto = json.loads(sb3.read("project.json"))
        assert proyecto["extensions"] == [f"emml{nombre.replace('_', '')}"]
        bloques = proyecto["targets"][1]["blocks"]
        repetir = next(b for b in bloques.values() if b["opcode"] == "control_repeat")
        assert repetir["inputs"]["TIMES"][1][1] == "10"
        girar = bloques[repetir["inputs"]["SUBSTACK"][1]]
        assert girar["opcode"] == "motion_turnright" and girar["inputs"]["DEGREES"][1][1] == "36"
        assert bloques[girar["next"]]["opcode"] == "control_wait"
    if destino == "html":
        pagina = z.read(raiz + f"{nombre}.html").decode() if (raiz + f"{nombre}.html") in z.namelist() else ""
        assert '<section class="resumen"' in pagina and "<td>6</td>" in pagina and "Textos" in pagina


def test_errores_al_descargar(app, nuevo_cliente, docente, texto):
    p, base, nb, rl = texto
    assert docente.get(f"{base}/modelos/{nb['id']}/descargar/marte").status_code == 404
    r = docente.get(f"{base}/modelos/{nb['id']}/descargar/esp32s3", params={"opciones": '{"entrada": "camara"}'})
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.datos_no_validos"
    assert docente.get(f"{base}/modelos/999/descargas").status_code == 404
    # El alumnado del proyecto también puede descargar.
    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": p["nombre"], "clave": "clave1234"}).status_code == 200
    assert alumno.get(f"{base}/modelos/{nb['id']}/descargar/python").status_code == 200
    # Sin el módulo instalado no se puede exportar.
    with app.state.fabrica() as s:
        s.get(Modulo, "texto_regresion").ruta = "/no/existe"
        s.commit()
    assert docente.get(f"{base}/modelos/{rl['id']}/descargas").json()["disponible"] is False
    r = docente.get(f"{base}/modelos/{rl['id']}/descargar/python")
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.descarga_modulo_no_disponible"


def test_textos_en_el_idioma_de_quien_descarga(docente, texto):
    _, base, nb, _ = texto
    for idioma, frase in (("es", "Escribe una frase"), ("en", "Type a sentence")):
        r = _descargar(docente, base, nb["id"], "unor4", {}, idioma)
        z = zipfile.ZipFile(io.BytesIO(r.content))
        ino = z.read("mis_frases_unor4/mis_frases/mis_frases.ino").decode()
        assert frase in ino


# --- Paridad de los motores ----------------------------------------------------------------

def test_motor_python_igual_que_el_servidor(app, docente, texto):
    _, base, nb, rl = texto
    motor = _motor_py()
    for m in (nb, rl):
        _descargar(docente, base, m["id"], "python")
        modelo = motor.Modelo(_portable(app, base, m["id"]))
        ref = _probabilidades_servidor(docente, base, m["id"], FRASES_PRUEBA)
        mio = np.array([modelo.probabilidades(f) for f in FRASES_PRUEBA])
        assert np.abs(mio - ref).max() < 1e-5


@pytest.mark.skipif(shutil.which("node") is None, reason="sin node")
def test_motor_javascript_igual_que_el_servidor(app, docente, texto, tmp_path):
    _, base, nb, rl = texto
    for m in (nb, rl):
        _descargar(docente, base, m["id"], "python")
        (tmp_path / "m.json").write_text(json.dumps(_portable(app, base, m["id"])))
        programa = (f"const E=require({json.dumps(str(CARPETA_MOTOR / 'motor.js'))});"
                    "const m=new E.Modelo(require('./m.json'));"
                    f"console.log(JSON.stringify({json.dumps(FRASES_PRUEBA)}.map(f=>m.predecir(f).confianzas)))")
        r = subprocess.run(["node", "-e", programa], cwd=tmp_path, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        js = json.loads(r.stdout)
        clases = json.loads((tmp_path / "m.json").read_text())["clases"]
        js = np.array([[x[c] for c in clases] for x in js])
        assert np.abs(js - _probabilidades_servidor(docente, base, m["id"], FRASES_PRUEBA)).max() < 1e-5


def _compilar_nativo(zip_bytes, carpeta, tmp_path):
    z = zipfile.ZipFile(io.BytesIO(zip_bytes))
    z.extractall(tmp_path)
    sketch = tmp_path / carpeta
    (sketch / "prueba.cpp").write_text(PRUEBA_CPP)
    exe = sketch / "prueba"
    r = subprocess.run(["g++", "-O2", "-std=c++17", "-Wall", "-Werror", "-Wno-unused-function", "-Wno-unused-variable",
                        "-I", str(sketch), str(sketch / "prueba.cpp"), "-o", str(exe)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:3000]
    return exe


@pytest.mark.skipif(shutil.which("g++") is None, reason="sin g++")
def test_motor_cpp_de_texto_igual_que_el_servidor(app, docente, texto, tmp_path):
    _, base, nb, rl = texto
    for m, destino in ((nb, "unor4"), (rl, "esp32s3")):
        r = _descargar(docente, base, m["id"], destino)
        exe = _compilar_nativo(r.content, f"mis_frases_{destino}/mis_frases", tmp_path / destino)
        salida = subprocess.run([str(exe)], input="\n".join(FRASES_PRUEBA) + "\n", capture_output=True, text=True)
        cpp = np.array([[float(v) for v in linea.split()] for linea in salida.stdout.splitlines()])
        assert np.abs(cpp - _probabilidades_servidor(docente, base, m["id"], FRASES_PRUEBA)).max() < 1e-5


def _tono(f, segundos=6):
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f={f}:d={segundos}", "-ar", "16000",
                           "-ac", "1", "-f", "wav", "pipe:1"], capture_output=True, check=True).stdout


@pytest.mark.skipif(shutil.which("g++") is None or shutil.which("ffmpeg") is None, reason="sin g++ o ffmpeg")
@pytest.mark.parametrize("parametros", [{"validacion": "0"}, {"validacion": "0", "clasificador": "svm"}])
def test_motor_cpp_de_audio_igual_que_el_servidor(app, docente, tmp_path, parametros):
    p = _proyecto(docente, "audio", "Tonos")
    base = f"/api/proyectos/{p['id']}"
    for nombre, f in (("grave", 300), ("medio", 1000), ("agudo", 3000)):
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/ejemplos", files=[("archivos", (f"{nombre}.wav", _tono(f), "audio/wav"))])
    m = _entrenar(app, docente, base, "audio_mfcc", parametros)
    r = _descargar(docente, base, m["id"], "esp32p4")
    exe = _compilar_nativo(r.content, "tonos_esp32p4/tonos", tmp_path)
    archivos, wavs = [], []
    for i, f in enumerate((350, 900, 2800, 5000)):
        datos = _tono(f, 1)
        with wave.open(io.BytesIO(datos)) as w:
            muestras = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")[:16000]
        ruta = tmp_path / f"t{i}.raw"
        ruta.write_bytes(np.pad(muestras, (0, 16000 - len(muestras))).tobytes())
        archivos.append(str(ruta))
        wavs.append(("archivos", (f"t{i}.wav", datos, "audio/wav")))
    salida = subprocess.run([str(exe), *archivos], capture_output=True, text=True)
    cpp = np.array([[float(v) for v in linea.split()] for linea in salida.stdout.splitlines()])
    ref = docente.post(f"{base}/probar", data={"modelos": str(m["id"])}, files=wavs).json()
    ref = np.array([x["predicciones"][0]["probabilidades"] for x in ref["resultados"]])
    assert (cpp.argmax(1) == ref.argmax(1)).all()
    assert np.abs(cpp - ref).max() < 0.02


# --- Con TensorFlow ------------------------------------------------------------------------

@pytest.mark.skipif(not CON_TF, reason="sin TensorFlow")
def test_red_de_audio_int8_para_placa(app, docente, tmp_path):
    p = _proyecto(docente, "audio", "Tonos red")
    base = f"/api/proyectos/{p['id']}"
    for nombre, f in (("grave", 300), ("agudo", 3000)):
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/ejemplos", files=[("archivos", (f"{nombre}.wav", _tono(f), "audio/wav"))])
    m = _entrenar(app, docente, base, "audio_cnn", {"validacion": "0", "epocas": 5})
    r = _descargar(docente, base, m["id"], "esp32s3", {"entrada": "microfono"})
    z = zipfile.ZipFile(io.BytesIO(r.content))
    modelo_h = z.read("tonos_red_esp32s3/tonos_red/modelo.h").decode()
    assert "#define EMML_TFLITE 1" in modelo_h and "r.AddConv2D();" in modelo_h
    assert "tonos_red_esp32s3/tonos_red/microfono.h" in z.namelist()
    leeme = z.read("tonos_red_esp32s3/LEEME.md").decode()
    assert "Chirale_TensorFlowLite" in leeme and "ESP_I2S" in leeme and "lib install Chirale_TensorFlowLite" in leeme
    from entrenamodelosml.cola import carpeta_modelo
    tflite = (carpeta_modelo(app.state.config, p["id"], m["id"]) / "modelo_int8.tflite").read_bytes()
    assert set(ops_tflite(tflite)) <= set(OPS_TFLITE)
    # El motor de Python reconoce los tonos igual que el servidor.
    portable = _portable(app, base, m["id"])
    modelo = _motor_py().Modelo(portable)
    ref = docente.post(f"{base}/probar", data={"modelos": str(m["id"])},
                       files=[("archivos", ("a.wav", _tono(3000, 1), "audio/wav"))]).json()
    ref = ref["resultados"][0]["predicciones"][0]["probabilidades"]
    with wave.open(io.BytesIO(_tono(3000, 1))) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    assert np.abs(np.array(modelo.probabilidades(x)) - ref).max() < 1e-4


def test_resumen_tecnico_con_validacion():
    from entrenamodelosml.exportadores.api import Exportacion
    modelo = {"tipo": "imagen", "algoritmo": "cnn_gris", "clases": ["gato", "perro"],
              "rasgos": {"tipo": "imagen", "lado": 96, "gris": True}}
    ficha = {"proyecto": "Mascotas", "modelo": "Modelo 1", "algoritmo": "Red propia", "algoritmo_id": "imagen_cnn",
             "algoritmo_version": "1.0.0", "exactitud": 0.875, "creado": "2026-12-21",
             "clases": [{"nombre": "gato", "ejemplos": 1200, "validacion": 240},
                        {"nombre": "perro", "ejemplos": 50, "validacion": 10}]}
    for idioma, esperado in (("es", ["Imágenes", "96 × 96 píxeles, en gris", "87,5 %", "| gato | 1 200 | 960 | 240 |",
                                     "| **Total** | **1 250** | **1 000** | **250** |"]),
                             ("en", ["Images", "in gray", "87.5 %", "| gato | 1,200 | 960 | 240 |"])):
        e = Exportacion(modelo=modelo, carpeta_modelo=Path("."), destino="python", nombre="Mascotas", opciones={},
                        idioma=idioma, t=lambda k, **v: k, salida=Path("."), ficha=ficha)
        texto = e.resumen()
        for x in esperado:
            assert x in texto, (idioma, x, texto)
