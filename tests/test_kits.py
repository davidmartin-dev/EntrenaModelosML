"""Kits escolares (2.1, experimental): programa de Arduino que mide y guarda, lector y hoja de conexiones."""

import io
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from entrenamodelosml import cyberpi, kits, medios, microbit
from entrenamodelosml.kits import arduino
from entrenamodelosml.textos import leer_textos
from test_pruebas import _proyecto

AQUI = Path(__file__).resolve().parent
T = kits.traductor("es")
TODO = "acelerometro,sonido,luz,ambiente,presion,bandas,mandos,pantalla"
CLASES = ["Quieto", "Añil", "Agitar"]


@pytest.fixture
def base(app, docente):
    p = _proyecto(docente, "numeros", "Aula 1")
    return f"/api/proyectos/{p['id']}"


def test_columnas_distintas_de_las_de_otras_placas():
    del_kit = [n for s in arduino.SENSORES for n in s.nombres]
    otras = {c for m in (microbit, cyberpi) for s in m.SENSORES for c in s.columnas}
    assert len(del_kit) == len(set(del_kit)) and not otras & set(del_kit)
    for n in range(1, 2 ** len(arduino.SENSORES)):
        receta = [s.id for i, s in enumerate(arduino.SENSORES) if n >> i & 1]
        assert arduino.leer_receta(",".join(reversed(receta))) == (receta, [])
        assert arduino.receta_de(arduino.columnas(receta)) == receta
        assert 1 <= len(arduino._vistas(receta)) <= 5
    assert arduino.receta_de(["x"]) is None and arduino.receta_de(None) is None


@pytest.mark.parametrize("mal", ["", "gps", "mandos", "luz,gps"])
def test_recetas_no_validas(mal):
    with pytest.raises(arduino.ErrorReceta):
        arduino.leer_receta(mal)


def test_cada_cosa_en_su_puerto():
    lista = arduino.conexiones(*arduino.leer_receta(TODO))
    ocupados = [p for _, p in lista if p != "I2C"]
    assert len(lista) == 10 and len(set(ocupados)) == len(ocupados)
    medida, programa = kits.recurso("arduino/medida.h"), kits.recurso("arduino/programa.ino")
    assert "PIN_LUZ = A0, PIN_SONIDO = A2, PIN_AMBIENTE = 4" in medida
    assert "KIT_POTE = A1, KIT_PULSADOR = 2, KIT_LED = 3, KIT_ZUMBADOR = 5" in programa
    assert dict(lista) == {"luz": "A0", "potenciometro": "A1", "sonido": "A2", "pulsador": "D2", "led": "D3", "ambiente": "D4",
                           "zumbador": "D5", "acelerometro": "I2C", "presion": "I2C", "pantalla": "I2C"}


# --- El programa, en una placa simulada -------------------------------------------------------

def compilar(carpeta: Path, receta=TODO, clases=CLASES):
    if not shutil.which("g++"):
        pytest.skip("hace falta g++")
    carpeta.mkdir(exist_ok=True)
    for n, x in arduino.programa(*arduino.leer_receta(receta), clases, T).items():
        (carpeta / n).write_text(x, encoding="utf-8")
        assert not re.search(r"\{\{[a-z]", x), n
    r = subprocess.run(["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused-function", "-Wno-format-truncation", f"-I{AQUI / 'placa_r4'}", f"-I{carpeta}",
                        f'-DPROGRAMA="{carpeta / "programa.ino"}"', str(AQUI / "placa_r4/main.cpp"), "-o", str(carpeta / "placa")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "warning" not in r.stderr, r.stderr[-3000:]
    return carpeta / "placa"


def ejecutar(placa: Path, memoria: Path, *guion):
    r = subprocess.run([str(placa), *map(str, guion)], capture_output=True, text=True, timeout=30,
                       env={**os.environ, "FLASH": str(memoria)})
    assert "ERROR" not in r.stdout and r.returncode == 0, r.stdout[-800:]
    lineas = [x.rstrip("\r") for x in r.stdout.splitlines()]
    return [x.split("|") for x in lineas if x.startswith("EMML|")], [x for x in lineas if x.startswith("OLED")]


def bloque(lineas):
    """Las líneas del último envío, por su número, y cuántas filas dice la placa que hay."""
    ids = [x[1] for x in lineas if re.fullmatch("[0-9A-F]+", x[1]) and x[2] == "0"]
    ultimo = [x for x in lineas if ids and x[1] == ids[-1]]
    return ids[-1:], {int(x[2]): x[3] for x in ultimo if x[2] != "FIN"}, [int(x[3]) for x in ultimo if x[2] == "FIN"][-1:]


def test_registro_en_una_placa_simulada(tmp_path):
    placa, memoria = compilar(tmp_path / "p"), tmp_path / "flash"
    # Con el pulsador, 10 filas de la clase que marca el potenciómetro; desde el ordenador, otra clase y parar a medias.
    lineas, pantalla = ejecutar(placa, memoria, 0, "pote=4000", 3000, "boton=1", 3500, "boton=0", 17000, "orden=C1", 17500, "orden=G",
                                22400, "orden=P", 26000, "fin=")
    quien, filas, fin = bloque(lineas)
    assert fin == [len(filas) - 1] and sorted(filas) == list(range(len(filas))) and 13 <= len(filas) - 1 <= 15
    csv = medios.separar_por_clase("\n".join(filas[i] for i in range(len(filas))) + "\n")
    assert csv.cabecera == arduino.columnas(list(arduino.POR_ID)) and not csv.rechazadas
    assert len(csv.por_clase["Agitar"]) == 10 and set(csv.por_clase) == {"Agitar", "Anil"}
    f = dict(zip(csv.cabecera, map(float, csv.por_clase["Agitar"][0].texto.split(","))))
    assert (f["eje_x_media"], f["eje_x_var"], f["eje_x_min"], f["eje_x_max"], f["eje_z_media"]) == (0, 1, -1, 1, 9.81)
    assert (f["eje_total_media"], f["brillo_media"], f["ambiente_temp"], f["ambiente_humedad"], f["presion_aire"]) == (9.86, 100, 21.4, 45, 934.6)
    assert f["ruido_max"] == 500 and 0 < f["ruido_media"] < 500
    assert any("GRABANDO" in x for x in pantalla) and "Agitar" in pantalla[0]
    # Tras apagarla, siguen ahí y con el mismo identificador. Se envían al pedirlas.
    otra, _ = ejecutar(placa, memoria, 0, "pote=4000", 3000, "orden=?", 5000, "fin=")
    assert bloque(otra) == (quien, filas, fin)
    # Borrar da un identificador nuevo y deja sitio.
    limpia, _ = ejecutar(placa, memoria, 3000, "orden=B", 5000, "orden=G", 20000, "fin=")
    nuevo, filas2, fin2 = bloque(limpia)
    assert nuevo != quien and len(filas2) == 11 and fin2 == [10]


def test_memoria_llena_y_de_otro_programa(tmp_path):
    placa, memoria = compilar(tmp_path / "p"), tmp_path / "flash"
    caben = arduino.filas_que_caben(list(arduino.POR_ID))
    guion = [x for n in range(20) for x in (3000 + n * 14000, "orden=G")]
    lineas, pantalla = ejecutar(placa, memoria, *guion, 300000, "fin=")
    _, filas, fin = bloque(lineas)
    assert fin == [caben] and len(filas) == caben + 1 and "LLENA" in pantalla[-1]
    estado = dict(x.split("=") for x in lineas[-1][2].split(";"))
    assert estado["filas"] == estado["caben"] == str(caben) and estado["graba"] == "0"
    # Con otras clases, lo guardado es de otro programa: avisa y no lo toca hasta que se graba.
    otro = compilar(tmp_path / "q", clases=["Uno", "Dos"])
    antes = memoria.read_bytes()
    lineas, pantalla = ejecutar(otro, memoria, 4000, "fin=")
    assert ";ajena=1" in lineas[-1][2] and "Borrara" in pantalla[-1] and memoria.read_bytes() == antes and bloque(lineas)[0] == []
    lineas, _ = ejecutar(otro, memoria, 3000, "orden=G", 18000, "fin=")
    assert bloque(lineas)[2] == [10] and ";ajena=0" in lineas[-1][2]


def test_corte_de_corriente_a_mitad_de_una_fila(tmp_path):
    placa, memoria = compilar(tmp_path / "p"), tmp_path / "flash"
    ejecutar(placa, memoria, 3000, "orden=G", 18000, "fin=")
    m = bytearray(memoria.read_bytes())
    largo = 2 + 2 * len(arduino.columnas(list(arduino.POR_ID)))
    m[arduino.PORTADA + 9 * largo + 5:arduino.PORTADA + 10 * largo] = b"\xff" * (largo - 5)
    memoria.write_bytes(m)
    _, filas, fin = bloque(ejecutar(placa, memoria, 3000, "orden=G", 18000, "fin=")[0])
    assert fin == [20] and filas[10] == "" and all(filas[i] for i in range(1, 21) if i != 10)


def test_un_sensor_que_no_contesta_no_deja_grabar(tmp_path):
    placa = compilar(tmp_path / "p")
    for sensor, nombre in (("acel", "acelerometro"), ("presion", "presion"), ("ambiente", "ambiente")):
        lineas, pantalla = ejecutar(placa, tmp_path / sensor, 0, f"{sensor}=0", 3000, "orden=G", 9000, "fin=")
        assert bloque(lineas)[0] == [] and lineas[-1][2].endswith(f"falta={nombre}") and f"FALTA {nombre}" in pantalla[-1]
    # Si se suelta mientras graba, se queda con las filas buenas; al volver a conectarlo, se puede seguir.
    lineas, _ = ejecutar(placa, tmp_path / "flash", 3000, "orden=G", 8000, "acel=0", 15000, "acel=1", 17000, "orden=G", 33000, "fin=")
    assert 12 <= bloque(lineas)[2][0] <= 15 and lineas[-1][2].endswith("falta=")


def test_memoria_estropeada(tmp_path):
    lineas, pantalla = ejecutar(compilar(tmp_path / "p"), tmp_path / "flash", 0, "rota=1", 3000, "orden=G", 9000, "fin=")
    assert lineas[-1][2].endswith("falta=memoria") and "FALLA LA MEMORIA" in pantalla[-1]


@pytest.mark.parametrize("receta", ["luz", "acelerometro", "sonido,ambiente", "presion,luz,mandos"])
def test_otras_recetas(tmp_path, receta):
    lineas, pantalla = ejecutar(compilar(tmp_path / "p", receta, ["Uno", "Dos"]), tmp_path / "flash", 0, "pote=100", 3000, "orden=C1",
                                3500, "orden=G", 18000, "fin=")
    _, filas, fin = bloque(lineas)
    assert fin == [10] and not pantalla
    csv = medios.separar_por_clase("\n".join(filas[i] for i in range(11)) + "\n")
    assert csv.cabecera == arduino.columnas(arduino.leer_receta(receta)[0]) and len(csv.por_clase["Dos"]) == 10


# --- Descarga -----------------------------------------------------------------------------------

def test_descarga(docente, base):
    info = docente.get(f"{base}/kits/arduino").json()
    assert [x["id"] for x in info["sensores"]] == list(arduino.POR_ID) and info["elegidos"] is None
    ruta = f"{base}/kits/arduino/programa?sensores=luz,acelerometro,mandos&idioma=en"
    assert docente.get(ruta).json()["detail"]["error"] == "error.microbit_sin_clases"
    for c in ("Quieto", "Sí"):
        docente.post(f"{base}/clases", json={"nombre": c})
    r = docente.get(ruta)
    assert r.status_code == 200 and 'filename="Arduino_kit_Aula_1.zip"' in r.headers["content-disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.content))
    assert set(z.namelist()) == {"lector.html", "conexiones.html", *(f"datos_kit_arduino/{n}" for n in (
        "datos_kit_arduino.ino", "sensores.h", "medida.h", "memoria.h", "pantalla.h"))}
    sensores = z.read("datos_kit_arduino/sensores.h").decode()
    assert 'CLASES[N_CLASES] = {"Quieto", "Si"}' in sensores and "CON_LUZ 1" in sensores and "CON_SONIDO 0" in sensores
    guia = z.read("conexiones.html").decode()
    assert 'lang="en"' in guia and "Adafruit LIS3DH" in guia and "SSD1306" not in guia and "{" not in guia.split("</style>")[1]
    assert 'lang="en"' in z.read("lector.html").decode()
    for mal in ("", "luz,gps"):
        assert docente.get(f"{base}/kits/arduino/programa?sensores={mal}").status_code == 422
    # Con filas ya registradas, se proponen los mismos sensores.
    docente.post(f"{base}/importar", files={"archivo": ("c.csv", b"clase,brillo_media,brillo_var\nQuieto,1.5,2\n", "text/csv")})
    assert docente.get(f"{base}/kits/arduino").json()["elegidos"] == ["luz"]


def test_textos_en_todos_los_idiomas():
    textos = leer_textos(kits.RECURSOS.parent)
    assert len(textos) == 9 and all(set(x) == set(textos["es"]) for x in textos.values())
    for idioma in textos:
        t = kits.traductor(idioma)
        pagina = kits.lector(idioma, t)
        assert "{{" not in pagina and "kits.lector_" not in pagina
        for clave in textos["es"]:
            if clave.startswith("kits.pantalla_"):            # la pantalla tiene 21 letras por línea
                largo = {"kits.pantalla_clase": 6, "kits.pantalla_falta": 8, "kits.pantalla_grabando": 18}.get(clave, 21)
                assert 0 < len(arduino.etiqueta(t(clave))) <= largo, (idioma, clave)
        assert "kits." not in arduino.guia(["luz"], ["mandos"], ["Uno"], "x", idioma, t)


def test_cada_sensor_que_falta_tiene_su_aviso():
    nombres = re.findall(r'return "(\w+)";', kits.recurso("arduino/medida.h"))
    es = json.loads((kits.RECURSOS.parent / "locales/es.json").read_text(encoding="utf-8"))
    assert len(nombres) == 3 and all(f"kits.lector_falta_{n}" in es for n in nombres)
