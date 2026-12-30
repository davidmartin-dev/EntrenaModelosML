"""Kit de micro:bit V2 (2.1, experimental): reparto de pines, programa de MakeCode que mide y guarda, lector y hoja de conexiones."""

import io
import itertools
import json
import lzma
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from entrenamodelosml import cyberpi, kits, medios
from entrenamodelosml import microbit as placa
from entrenamodelosml.kits import arduino, microbit
from entrenamodelosml.textos import leer_textos
from test_pruebas import _proyecto

AQUI = Path(__file__).resolve().parent
T = kits.traductor("es")
CLASES = ["Seca", "Añil", "Húmeda"]
IDS = [s.id for s in microbit.SENSORES]
NODE = shutil.which("node")
CON_TIPOS = NODE and subprocess.run([NODE, "-e", "process.exit(require('module').stripTypeScriptTypes ? 0 : 1)"]).returncode == 0


@pytest.fixture
def base(app, docente):
    p = _proyecto(docente, "numeros", "Aula 1")
    return f"/api/proyectos/{p['id']}"


def test_columnas_y_recetas():
    del_kit = [c for s in microbit.SENSORES for c in s.columnas]
    otras = {c for m in (placa, cyberpi) for s in m.SENSORES for c in s.columnas} | {n for s in arduino.SENSORES for n in s.nombres}
    assert len(del_kit) == len(set(del_kit)) and not otras & set(del_kit)
    for n in (1, 2, 3):
        for kit in itertools.combinations(IDS, n):
            for propios in ([], ["acelerometro", "luz"]):
                try:
                    receta = microbit.leer_receta(",".join([*reversed(kit), *propios]))
                except microbit.ErrorReceta as e:
                    assert e.motivo == "kits_pines"
                    continue
                assert receta == (propios, list(kit))
                usados = [p for x in microbit.pines(receta[1]).values() for p in x]
                assert len(usados) == len(set(usados))
                assert microbit.receta_de(microbit.columnas(*receta)) == [*propios, *kit]
    assert microbit.receta_de(["x"]) is None and microbit.receta_de(None) is None
    assert microbit.receta_de(["ldr_media"]) is None


@pytest.mark.parametrize("mal, motivo", [("", "microbit_sensores"), ("gps", "microbit_sensores"), ("ldr,gps", "microbit_sensores"),
                                         ("botones", "microbit_sensores"), ("tierra,ldr,ntc,agua", "kits_pines"), ("joystick,tierra,ldr", "kits_pines"),
                                         ("eco,reed,barrera,tactil,hall", "kits_pines")])
def test_recetas_no_validas(mal, motivo):
    with pytest.raises(microbit.ErrorReceta) as e:
        microbit.leer_receta(mal)
    assert e.value.motivo == motivo


def test_cada_cable_en_su_pin():
    # Los mismos pines que en la prueba de la fase 1: joystick en P0 y P1, ultrasonidos en P16 y P15.
    kit = microbit.leer_receta("joystick,tierra,eco,reed")[1]
    assert microbit.conexiones(kit) == [("P0", "joystick", "Y"), ("P1", "joystick", "X"), ("P2", "tierra", "S"), ("P14", "reed", "S"),
                                        ("P15", "eco", "ECHO"), ("P16", "eco", "TRIGGER")]


def test_el_programa_validado_de_la_placa_no_cambia():
    propios = [s.id for s in placa.SENSORES]
    assert "kit" not in placa.codigo_medida(propios)
    con_kit = placa.codigo_medida(["luz"], kit=True).splitlines()
    assert [x for x in con_kit if "kitML" not in x] == placa.codigo_medida(["luz"]).splitlines()
    assert sum("kitML" in x for x in con_kit) == 3


# --- El programa, en una placa simulada -------------------------------------------------------

def ejecutar(carpeta: Path, receta: str, guion: list, clases=CLASES, **entorno):
    if not CON_TIPOS:
        pytest.skip("hace falta Node 22.13 o posterior")
    (carpeta / "p.json").write_text(json.dumps(microbit.proyecto(*microbit.leer_receta(receta), clases, "x", T)), encoding="utf-8")
    (carpeta / "g.json").write_text(json.dumps(guion), encoding="utf-8")
    r = subprocess.run([NODE, "--no-warnings", str(AQUI / "placa_microbit/placa.mjs"), *(str(carpeta / x) for x in ("p.json", "flash.json", "g.json"))],
                       capture_output=True, text=True, encoding="utf-8", timeout=30, env={**os.environ, **entorno})
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-800:] + r.stderr[-800:]
    lineas = r.stdout.splitlines()
    return [x.split("|") for x in lineas if x.startswith("EMML|")], [x[9:] for x in lineas if x.startswith("PANTALLA")]


def bloque(lineas):
    """Identificador del último bloque, sus líneas por número y las filas que dice la placa que hay."""
    ids = [x[1] for x in lineas if x[1].isdigit() and x[2] == "0"]
    ultimo = [x for x in lineas if ids and x[1] == ids[-1]]
    return ids[-1], {int(x[2]): x[3] for x in ultimo if x[2] != "FIN"}, [int(x[3]) for x in ultimo if x[2] == "FIN"][-1]


def estado(lineas):
    return dict(x.split("=") for x in lineas[-1][2].split(";"))


def leer_csv(filas):
    csv = medios.separar_por_clase("\n".join(filas[i] for i in range(len(filas))) + "\n")
    assert not csv.rechazadas
    return csv


TODO = "acelerometro,luz,joystick,vibracion,eco,reed,hall"


def test_registro_en_una_placa_simulada(tmp_path):
    guion = [[2500, "boton", "B"], [3000, "boton", "A"], [8300, "digital", ["P14", 1]], [16000, "orden", "C2"], [17000, "orden", "G"],
             [22500, "orden", "P"], [26000, "fin", 0]]
    lineas, pantalla = ejecutar(tmp_path, TODO, guion)
    quien, filas, fin = bloque(lineas)
    assert sorted(filas) == list(range(fin + 1)) and 13 <= fin <= 15
    csv = leer_csv(filas)
    assert csv.cabecera == microbit.columnas(*microbit.leer_receta(TODO)) and csv.cabecera[0] == "media_x"
    assert len(csv.por_clase["Anil"]) == 10 and set(csv.por_clase) == {"Anil", "Humeda"}
    todas = [dict(zip(csv.cabecera, map(int, x.texto.split(",")))) for x in csv.por_clase["Anil"]]
    f = todas[0]
    assert (f["media_x"], f["luz"], f["joystick_y_media"], f["joystick_x_media"], f["vibracion_media"], f["vibracion_max"]) == (10, 90, 100, 200, 300, 300)
    assert (f["eco_media"], f["eco_min"], f["eco_max"], f["eco_cambio"], f["reed_si"], f["reed_cambios"]) == (50, 50, 50, 0, 0, 0)
    assert [x["reed_cambios"] for x in todas].count(1) == 1 and todas[-1]["reed_si"] == 100 and todas[-1]["hall_si"] == 0
    assert pantalla[0] == "1" and "Yes" in pantalla and estado(lineas)["placa"] == "mb" and estado(lineas)["graba"] == "0"
    # Tras apagarla, siguen ahí y con el mismo identificador. Se envían al pedirlas.
    otra, _ = ejecutar(tmp_path, TODO, [[2000, "orden", "?"], [5000, "fin", 0]])
    assert bloque(otra) == (quien, filas, fin)
    # A+B dos veces borra; desde el ordenador, B. La primera fila siguiente da otro identificador.
    limpia, pantalla = ejecutar(tmp_path, TODO, [[2000, "boton", "AB"], [3000, "boton", "AB"], [6000, "eje", {"X": 11}], [7000, "orden", "G"], [20000, "fin", 0]])
    nuevo, filas2, fin2 = bloque(limpia)
    assert "?" in pantalla and "No" in pantalla and nuevo != quien and fin2 == 10 and len(filas2) == 11
    vacia, _ = ejecutar(tmp_path, TODO, [[2000, "orden", "B"], [5000, "fin", 0]])
    assert bloque(vacia)[2] == 0 and estado(vacia)["filas"] == "0"


def test_medidas_iguales_tras_borrar(tmp_path):
    # Con las mismas medidas, la primera fila sería la misma y el lector creería que ya la tiene: esa se salta.
    lineas, _ = ejecutar(tmp_path, "ldr", [[2000, "orden", "G"], [16000, "orden", "B"], [19000, "orden", "G"], [40000, "analogico", ["P0", 101]], [55000, "fin", 0]])
    ids = {x[1] for x in lineas if x[1].isdigit() and x[2] == "1"}
    assert len(ids) == 2 and bloque(lineas)[2] == 10


def test_ordenes_partidas_y_ultrasonidos(tmp_path):
    guion = [[1100 + i * 200, "eco", 100 - 10 * i] for i in range(5)] + [[2300, "eco", 0], [3500, "trozo", "C"], [3600, "trozo", "1\nG"], [3700, "trozo", "\n"], [18000, "fin", 0]]
    lineas, _ = ejecutar(tmp_path, "eco", guion)
    vivos = [list(map(int, x[2].split(","))) for x in lineas if x[1] == "V"]
    assert vivos[0] == [50, 50, 50, 0] and any(v[3] < -10 for v in vivos) and vivos[-1] == [400, 400, 400, 0]
    assert bloque(lineas)[1][1] == "Anil,400,400,400,0"


def test_registro_lleno_y_de_otros_sensores(tmp_path):
    lineas, pantalla = ejecutar(tmp_path, "ldr", [[2000, "orden", "G"], [16000, "orden", "G"], [40000, "fin", 0]], CAPACIDAD="150")
    _, filas, fin = bloque(lineas)
    e = estado(lineas)
    assert 5 <= fin < 20 and len(filas) == fin + 1 and e["filas"] == e["caben"] == str(fin) and "Skull" in pantalla and e["graba"] == "0"
    # Un programa con otros sensores avisa y no toca lo guardado hasta que se graba.
    antes = (tmp_path / "flash.json").read_text()
    lineas, _ = ejecutar(tmp_path, "tierra", [[4000, "fin", 0]])
    assert estado(lineas)["ajena"] == "1" and (tmp_path / "flash.json").read_text() == antes and bloque(lineas)[2] == 0
    lineas, _ = ejecutar(tmp_path, "tierra", [[3000, "orden", "G"], [18000, "fin", 0]])
    assert estado(lineas)["ajena"] == "0" and bloque(lineas)[2] == 10


def test_muchas_filas_y_una_estropeada(tmp_path):
    receta = "acelerometro,ldr"
    ejecutar(tmp_path, receta, [[3000 + n * 13000, "orden", "G"] for n in range(6)] + [[90000, "fin", 0]])
    flash = json.loads((tmp_path / "flash.json").read_text())
    flash["filas"][7] = flash["filas"][7][:20]
    (tmp_path / "flash.json").write_text(json.dumps(flash))
    _, filas, fin = bloque(ejecutar(tmp_path, receta, [[4000, "fin", 0]])[0])
    assert fin == 60 and filas[7] == "" and all(filas[i] == flash["filas"][i] for i in range(61) if i != 7)


@pytest.mark.parametrize("receta", IDS + [s.id for s in microbit.DE_LA_PLACA])
def test_cada_sensor_por_separado(tmp_path, receta):
    lineas, _ = ejecutar(tmp_path, receta, [[3500, "fin", 0]])
    vivos = [x[2] for x in lineas if x[1] == "V"]
    assert vivos and all(len(v.split(",")) == len(microbit.columnas(*microbit.leer_receta(receta))) and "NaN" not in v for v in vivos)


# --- Descarga -----------------------------------------------------------------------------------

def test_descarga(docente, base):
    info = docente.get(f"{base}/kits/microbit").json()
    assert [x["id"] for x in info["kit"]] == IDS and info["elegidos"] is None and "botones" not in [x["id"] for x in info["placa"]]
    ruta = f"{base}/kits/microbit/programa?sensores=tierra,luz,eco&idioma=en"
    assert docente.get(ruta).json()["detail"]["error"] == "error.microbit_sin_clases"
    for c in ("Quieto", "Sí"):
        docente.post(f"{base}/clases", json={"nombre": c})
    r = docente.get(ruta)
    assert r.status_code == 200 and r.headers["content-disposition"].endswith('Aula_1.zip"')
    z = zipfile.ZipFile(io.BytesIO(r.content))
    mkcd = next(x for x in z.namelist() if x.endswith(".mkcd"))
    assert set(z.namelist()) == {mkcd, "lector.html", "conexiones.html"}
    f = json.loads(json.loads(lzma.decompress(z.read(mkcd)))["source"])
    config = json.loads(f["pxt.json"])
    assert config["files"] == [x for x in f if x != "pxt.json"] and config["files"][-1] == "main.ts" and "datalogger" in config["dependencies"]
    assert not any("{{" in x for x in f.values()) and '["Quieto", "Si"]' in f["programa.ts"]
    guia = z.read("conexiones.html").decode()
    assert 'lang="en"' in guia and "TRIGGER" in guia and "3V3" in guia and "{" not in guia.split("</style>")[1]
    lector = z.read("lector.html").decode()
    assert 'lang="en"' in lector and "MakeCode" in lector and "Serial Monitor" not in lector
    for mal, motivo in (("", "microbit_sensores"), ("luz,gps", "microbit_sensores"), ("tierra,ldr,ntc,agua", "kits_pines")):
        r = docente.get(f"{base}/kits/microbit/programa?sensores={mal}")
        assert r.status_code == 422 and r.json()["detail"]["error"] == f"error.{motivo}"
    # Con filas ya registradas, se proponen los mismos sensores.
    docente.post(f"{base}/importar", files={"archivo": ("c.csv", b"clase,luz,ldr_media,ldr_var\nQuieto,1,5,2\n", "text/csv")})
    assert docente.get(f"{base}/kits/microbit").json()["elegidos"] == ["luz", "ldr"]


def test_textos_en_todos_los_idiomas():
    for idioma in leer_textos(kits.RECURSOS.parent):
        t = kits.traductor(idioma)
        assert "kits." not in microbit.guia(["luz"], IDS[:1] + ["eco"], ["Uno"], idioma, t)
        pagina = kits.lector(idioma, t, placa="mb")
        assert "{{" not in pagina and "kits.lector_" not in pagina
        f = microbit.proyecto([], ["reed"], ["Uno"], "x", t)
        assert re.search(r'block="[^"]+" blockId=emml_empezar', f["programa.ts"]) and "kits." not in "".join(f.values())
