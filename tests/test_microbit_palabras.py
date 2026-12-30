"""«Palabras para micro:bit V2» y su exportador (2.1, experimentales)."""

import importlib.util
import io
import json
import re
import shutil
import subprocess
import wave
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from test_administracion import _subir
from test_experimentales import RAIZ, _zip
from test_microbit_makecode import _escucha, _fuentes
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import cola, exportadores
from entrenamodelosml import modulos as mods
from entrenamodelosml.modulos.api import Control, Datos, ErrorModulo

ALGORITMO, EXPORTADOR = RAIZ / "audio_palabras", RAIZ / "microbit_palabras"
CON_TF = importlib.util.find_spec("tensorflow") is not None


@pytest.fixture(scope="module")
def algoritmo():
    return mods.cargar_algoritmo(ALGORITMO, mods.leer_manifiesto(ALGORITMO))


@pytest.fixture(scope="module")
def m(algoritmo):
    """El código del módulo."""
    return type(algoritmo).entrenar.__globals__


def _habla(azar, tono=140.0, desde=0.25, hasta=0.75, ruido=0.002, segundos=1.0) -> np.ndarray:
    """Un sonido parecido a una palabra de tres sílabas, a 16 kHz."""
    t = np.arange(int(16000 * segundos)) / 16000
    fase = 2 * np.pi * np.cumsum(tono * (1 + 0.2 * np.sin(2 * np.pi * 1.7 * t))) / 16000
    x = sum(np.sin(k * fase) * np.exp(-((k * tono - 900 - 700 * np.sin(12 * t)) / 600) ** 2) for k in range(1, 25))
    x = x * ((t > desde) & (t < hasta)) * (np.sin(2 * np.pi * 6 * (t - desde)) > -0.6) * 0.1
    return x + azar.normal(0, ruido, len(t))


def _wav(x) -> bytes:
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return b.getvalue()


def _pesos(m, palabras=2, semilla=0) -> dict:
    """Una red con la forma del modelo y pesos al azar."""
    azar, c, b = np.random.default_rng(semilla), m["C"], m["B"]
    formas = {"peso0": (c, 5, b), "sesgo0": (c,), "pesod": (3, c, 7), "sesgod": (3, c), "pesop": (3, c, c),
              "sesgop": (3, c), "pesof": (palabras, 2 * c), "sesgof": (palabras,)}
    return {k: azar.normal(0, 0.12, f).astype(np.float32) for k, f in formas.items()}


def _guardar(m, algoritmo, carpeta, clases, palabras, resto):
    """Un modelo sin entrenar en `carpeta`, y su versión portable."""
    pesos = _pesos(m, len(palabras))
    np.savez(carpeta / "pesos.npz", **pesos)
    (carpeta / "modelo.json").write_text(json.dumps({"algoritmo": "palabras_microbit", "clases": clases,
                                                     "palabras": palabras, "resto": resto}), encoding="utf-8")
    return pesos, json.loads(json.dumps(algoritmo.portable(carpeta)))


def _exportar(modelo, carpeta, idioma="es"):
    man = exportadores.leer_manifiesto(EXPORTADOR)
    assert exportadores.admite(man, modelo)
    from entrenamodelosml.exportadores.api import Exportacion

    r = exportadores.cargar(EXPORTADOR, man).exportar(
        Exportacion(modelo=modelo, carpeta_modelo=carpeta, destino="microbit", nombre="Mis palabras", opciones={}, idioma=idioma,
                    t=exportadores.traductor(man, idioma), salida=carpeta))
    return _fuentes(r.read_bytes())


def test_la_clase_de_lo_demas_en_todos_los_idiomas(m, algoritmo):
    resto = m["clases_de_resto"]
    for f in sorted((ALGORITMO / "locales").glob("*.json")):
        texto = json.loads(f.read_text(encoding="utf-8"))["saber_mas"]
        # La segunda negrita de la segunda sección es el nombre que se propone para esa clase.
        nombre = re.search(r"^- .*\*\*(.+?)\*\*", texto.split("\n## ")[1], re.M)[1]
        assert resto(["abracadabra", nombre, "sésamo"]) == [1], (f.stem, nombre)
    assert resto(["Silencio", "Otras palabras"]) == [1] and resto(["música", "silencio"]) == [1]
    assert resto(["Ruido del aula", "Otras"]) == [0, 1] and resto(["fuego", "resplandor", "rescate"]) == []
    assert algoritmo.clases(["a", "Otras", "b"]) == ([0, 2], 1)
    for clases, error in ((["a", "b"], "Falta una clase"), (["a", "ruido", "otras"], "una sola clase"),
                          (["a", "b", "c", "d", "otras"], "3 palabras como mucho")):
        with pytest.raises(ErrorModulo, match=error):
            algoritmo.clases(clases)


def test_datos_que_acompanan_al_modulo(m):
    banco = m["banco"]()
    assert banco["entreno"].shape[1:] == banco["prueba"].shape[1:] == (42, m["B"])
    assert len(banco["entreno"]) > 10_000 and len(banco["prueba"]) >= 5000
    # Cada grabación, con su máximo en 0 y sin bajar de lo que se guarda.
    assert np.allclose(banco["prueba"].max((1, 2)), 0) and banco["prueba"].min() >= -10
    # MAX_BYTES de un módulo que se sube son 50 MB sin comprimir.
    assert sum(f.stat().st_size for f in ALGORITMO.rglob("*") if f.is_file()) < 10e6


def test_encuentra_y_centra_la_palabra(m, algoritmo, tmp_path):
    azar = np.random.default_rng(0)
    ejemplos = []
    for i in range(12):
        # Las dos últimas: una sin voz y otra con la palabra cortada por el final.
        desde = 0.1 + 0.03 * i if i < 10 else 0.8
        x = _habla(azar, 130 + 5 * i, desde, desde + 0.5) if i != 10 else azar.normal(0, 0.0003, 16000)
        (tmp_path / f"{i}.wav").write_bytes(_wav(x))
        ejemplos.append((tmp_path / f"{i}.wav", 0))
    (tmp_path / "o.wav").write_bytes(_wav(azar.normal(0, 0.05, 16000)))
    datos = Datos("audio", ["sésamo", "otras"], [*ejemplos, (tmp_path / "o.wav", 1)])
    X, y, sitios, usables, notas = algoritmo.preparar(datos, [0])
    assert usables.tolist() == [True] * 10 + [False, False, True]
    for desde, hasta in sitios[:10]:
        assert abs((desde + hasta) / 2 - m["LARGO"] / 2) < 50 and 0.35 < (hasta - desde) / m["FS"] < 0.6
    assert {n["clave"]: n["datos"].get("clases") for n in notas} == {"pocas": "sésamo (10)", "cortadas": "sésamo (2)"}
    with pytest.raises(ErrorModulo, match="al menos 5 grabaciones"):
        algoritmo.preparar(Datos("audio", datos.clases, ejemplos[:3]), [0])


def test_avisa_como_la_placa(m):
    z = np.zeros((1, 40))
    z[0, [3, 8, 9, 12, 13, 25, 26, 27]] = 1       # una suelta no cuenta; tras avisar, un segundo de descanso
    assert m["avisos_por_fila"](z, 0.5).tolist() == [2]
    assert m["por_parejas"](z[:, :, None]).tolist() == [[1.0]] and m["por_parejas"](z[:, :8, None]).tolist() == [[0.0]]


@pytest.mark.skipif(not CON_TF, reason="necesita TensorFlow")
def test_la_red_plegada_da_lo_mismo(m):
    from entrenamodelosml.modulos.comun import entreno

    tf = entreno.tf()
    red = m["crear_red"](tf, 2)
    x = m["normalizar"](m["banco"]()["prueba"][:50, 1:41])
    assert np.allclose(m["responder"](m["plegar"](red), x), red(x, training=False).numpy(), atol=1e-3)


@pytest.mark.skipif(shutil.which("g++") is None, reason="hace falta g++")
def test_las_cuentas_en_cpp(m, algoritmo, tmp_path):
    """El C++ del proyecto da lo mismo que las cuentas del servidor y que las de la palabra «música»."""
    pesos, modelo = _guardar(m, algoritmo, tmp_path, ["sésamo", "otras", "música"], [0, 2], 1)
    f = _exportar(modelo, tmp_path)
    for x in f:
        if x.startswith("palabras"):
            (tmp_path / x).write_text(f[x], encoding="utf-8")
    (tmp_path / "prueba.cpp").write_text("""
#include "palabras.h"
#include "palabrastablas.h"
#include "palabrasred.h"
#include <cstdio>
namespace palabrasML { void ceder() {} }
int main() {
    static int16_t anillo[PAL_ANILLO];
    unsigned escritas = 0, leidas = 0;
    int tramas = 0, v;
    float p[PAL_K];
    while (scanf("%d", &v) == 1) {
        anillo[escritas++ & (PAL_ANILLO - 1)] = v;
        if (escritas - leidas < PAL_N) continue;
        palabrasML::trama(anillo, leidas);
        leidas += PAL_H;
        if (++tramas % 4 || !palabrasML::lista()) continue;
        palabrasML::evaluar(p);
        for (int k = 0; k < PAL_K; k++) printf("%.7f ", p[k]);
    }
}""", encoding="utf-8")
    subprocess.run(["g++", "-O1", f"-I{tmp_path}", str(tmp_path / "prueba.cpp"), str(tmp_path / "palabras.cpp"),
                    "-o", str(tmp_path / "prueba")], check=True, timeout=60)
    x = (np.concatenate([_habla(np.random.default_rng(i), 120 + 40 * i) for i in range(3)])[:33000] * 32767).astype(int)
    r = subprocess.run([str(tmp_path / "prueba")], input=" ".join(map(str, x)), capture_output=True, text=True, timeout=30, check=True)
    cpp = np.array(r.stdout.split(), float).reshape(-1, 2)
    d = {"N": m["N"], "H": m["H"], "B": m["B"], "T": m["T"], "C": m["C"], "SUELO": m["SUELO"]}
    tablas = re.findall(r"(\w+)\[\d+\] = \{(.*?)\};", f["palabrastablas.h"], re.S)
    d.update({k: np.array([float(v.strip().rstrip("f")) for v in t.split(",") if v.strip()]) for k, t in tablas})
    for k in range(2):
        uno = {**d, **{n.upper(): v.ravel() for n, v in pesos.items()}, "PESOF": pesos["pesof"][k], "SESGOF": pesos["sesgof"][k]}
        assert np.allclose(cpp[:, k], _escucha(uno, x), atol=1e-3)
    # El servidor calcula las bandas de una vez, con las mismas tablas.
    filtro = np.zeros((m["B"], 256))
    i = 0
    for b, (desde, hasta) in enumerate(zip(d["FILTRO_DESDE"].astype(int), d["FILTRO_HASTA"].astype(int))):
        filtro[b, desde:hasta] = d["FILTRO"][i:i + hasta - desde]
        i += hasta - desde
    assert np.allclose(filtro, m["filtros"]()[:, :256], atol=1e-4)
    servidor = m["sigmoide"](m["escuchar"](pesos, m["bandas"]((x[None] / 32768).astype(np.float32))))[0]
    # Las tramas del servidor van desde el principio y las de la placa acaban en múltiplos de 4: son las mismas.
    assert len(servidor) == len(cpp) and np.allclose(cpp, servidor, atol=0.02) and cpp.std() > 0


@pytest.mark.parametrize("idioma", ["es", "eu"])
def test_el_proyecto_de_makecode(m, algoritmo, tmp_path, idioma):
    _, modelo = _guardar(m, algoritmo, tmp_path, ['Sí, "luz" 100%', "Otras", "猫"], [0, 2], 1)
    f = _exportar(modelo, tmp_path, idioma)
    config = json.loads(f["pxt.json"])
    assert config["files"] == [x for x in f if x != "pxt.json"] and config["files"][-1] == "main.ts"
    assert config["disablesVariants"] == ["mbdal"] and "microphone" in config["dependencies"]
    assert not any("{{" in x for x in f.values()) and "#define PAL_K 2\n" in f["palabrasred.h"]
    assert re.findall(r'^    //% block="([^"]*)"\n    (\w+)', f["palabras.ts"], re.M) == [("Sí, 'luz' 100", "SiLuz100"), ("猫", "Palabra2")]
    # Los bloques y el JavaScript son el mismo programa.
    en_bloques = [x.text for x in ET.fromstring(f["main.blocks"]).iter() if x.get("name") == "palabra"]
    assert en_bloques == re.findall(r"alOir\((PalabraML\.\w+)", f["main.ts"]) == ["PalabraML.SiLuz100", "PalabraML.Palabra2"]
    assert "CC-BY 4.0" in f["README.md"] and "- **2**: 猫" in f["README.md"]


def test_textos_de_los_bloques():
    for f in (EXPORTADOR / "locales").glob("*.json"):
        for clave, texto in json.loads(f.read_text(encoding="utf-8")).items():
            if clave.startswith("bloque.") or clave == "categoria":
                assert not re.search(r'["\\|%$*`\[\]]', texto), (f.stem, clave)
            if clave.startswith("ayuda.") or clave == "enum":
                assert "*/" not in texto, (f.stem, clave)


def test_convive_con_el_exportador_de_numeros(app, admin):
    for nombre in ("microbit_makecode", "microbit_palabras"):
        assert _subir(admin, _zip(nombre)).status_code == 201
    datos = app.state.config.datos
    for tipo, id_ in (("numeros", "microbit_makecode"), ("audio", "microbit_palabras")):
        assert exportadores.por_destino(datos, tipo=tipo)["microbit"][0]["id"] == id_
        fila = next(x for x in admin.get("/api/admin/exportadores").json()["exportadores"] if x["id"] == id_)
        assert fila["atiende"] == ["microbit"]
    assert "microbit" not in exportadores.por_destino(datos, tipo="imagen")


@pytest.mark.skipif(not CON_TF, reason="necesita TensorFlow")
def test_instalar_entrenar_probar_y_descargar(app, admin, docente, monkeypatch):
    # Con el otro exportador de micro:bit también instalado: los dos atienden el mismo destino.
    for nombre in ("microbit_makecode", "audio_palabras", "microbit_palabras"):
        r = _subir(admin, _zip(nombre))
        assert r.status_code == 201, r.text
    assert cola.procesar_pendientes(app.state.config) == 1
    fila = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "audio_palabras")
    assert fila["experimental"] and fila["habilitado"] and fila["prueba"] == "correcto", fila["prueba_mensaje"]
    base = f"/api/proyectos/{_proyecto(docente, 'audio', 'Palabras')['id']}"
    azar = np.random.default_rng(3)
    # Una grabación larga con la palabra 12 veces, cortada por palabras; y ruido en la otra clase.
    larga = np.concatenate([_habla(azar, 125 + 4 * i, 0.4, 0.9, segundos=1.4) for i in range(12)])
    for clase, x, corte in (("sésamo", larga, "true"), ("Otras palabras", azar.normal(0, 0.05, 16000 * 10), "false")):
        c = docente.post(f"{base}/clases", json={"nombre": clase}).json()
        r = docente.post(f"{base}/clases/{c['id']}/ejemplos", files=[("archivos", ("g.wav", _wav(x)))],
                         data={"por_palabras": corte}).json()
        assert r["anadidas"] == (12 if corte == "true" else 10)
    modelo = _entrenar(app, docente, base, "audio_palabras", {"duracion": "rapido", "validacion": "20"})
    assert modelo["metricas"]["exactitud"] >= 0.7
    textos = [a["texto"] for a in modelo["metricas"]["avisos_modulo"]]
    assert re.search(r"161 minutos de otras palabras en castellano: \d+\.", textos[0]) and any("sésamo (12)" in x for x in textos)
    assert docente.get(f"{base}/modelos/{modelo['id']}/graficos").json()["tipos"] == ["sonidos", "esquema"]
    dibujo = docente.get(f"{base}/modelos/{modelo['id']}/graficos/esquema.svg").text
    assert "sésamo" in dibujo and "pesos:" in dibujo
    nueva = _wav(_habla(azar, 150, 0.4, 0.9))
    r = docente.post(f"{base}/probar", data={"modelos": str(modelo["id"])}, files=[("archivos", ("n.wav", nueva))]).json()
    p = r["resultados"][0]["predicciones"][0]["probabilidades"]
    assert abs(sum(p) - 1) < 1e-6 and p[0] > 0.5
    destinos = docente.get(f"{base}/modelos/{modelo['id']}/descargas").json()["destinos"]
    assert [d["destino"] for d in destinos] == ["microbit"]
    r = docente.get(f"{base}/modelos/{modelo['id']}/descargar/microbit?idioma=en")
    assert r.status_code == 200 and "on hearing $palabra" in _fuentes(r.content)["palabras.ts"]


def test_cancelar(algoritmo, tmp_path):
    from entrenamodelosml.modulos.api import Cancelado

    datos = algoritmo.datos_de_prueba("audio", tmp_path / "d")
    with pytest.raises(Cancelado):
        algoritmo.entrenar(datos, {"duracion": "rapido", "validacion": "0"}, Control(lambda p, s: "cancelar", False),
                           tmp_path, tmp_path)
