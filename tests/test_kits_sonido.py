"""Sonido por tonos en los kits (ADR 0032): las cuentas de la placa, comparadas con NumPy, y el programa de Arduino."""

import io
import re
import shutil
import subprocess
import zipfile

import numpy as np
import pytest

from entrenamodelosml import kits
from entrenamodelosml.kits import arduino, microbit
from test_kit_arduino import _ejecutar, _importar, _placa, base  # noqa: F401
from test_kit_microbit_modelo import _ejecutar as ejecutar_mb, _exportar as exportar_mb, _fuentes, _modelo as modelo_mb
from test_kits import bloque, compilar, ejecutar
from test_pruebas import _entrenar

T = kits.traductor("es")
PRUEBA = """
#include <cstdio>
#include "tonos.h"
int main() {
  int16_t m[TONOS_N];
  float v[tonosML::VALORES];
  for (int vez = 0; vez < 2; vez++) {              // el segundo no arrastra nada del primero
    tonosML::empezarSegundo();
    if (vez) while (fread(m, 2, TONOS_N, stdin) == TONOS_N) tonosML::sumarTrama(m);
    tonosML::resumirSegundo(v);
    for (float x : v) printf("%.6f ", x);
    puts("");
  }
}
"""


def con_numpy(tramas, bordes):
    n = tramas.shape[1]
    ventana = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)
    p = np.abs(np.fft.rfft((tramas - tramas.mean(1, keepdims=True)) * ventana)) ** 2 / n
    b = np.stack([p[:, i:j].sum(1) for i, j in zip(bordes, bordes[1:])], 1)
    nivel = 10 * np.log10(b.sum(1) + 1)
    return [*(100 * b.sum(0) / b.sum()), nivel.mean(), nivel.max(), np.abs(nivel - nivel.mean()).mean(), 100 * (nivel > nivel.max() - 10).mean()]


@pytest.mark.skipif(not shutil.which("g++"), reason="hace falta g++")
@pytest.mark.parametrize("n, fs, bordes", [(64, 8000, [1, 3, 6, 11, 18, 26, 33]), (128, 11111, [2, 5, 9, 16, 25, 37, 65])])
def test_las_cuentas_salen_como_en_numpy(tmp_path, n, fs, bordes):
    (tmp_path / "p.cpp").write_text(PRUEBA, encoding="utf-8")
    (tmp_path / "tonos.h").write_text(kits.recurso("comun/tonos.h"), encoding="utf-8")
    subprocess.run(["g++", "-std=gnu++17", "-Wall", "-Wextra", "-Werror", f"-DTONOS_N={n}", "p.cpp", "-o", "p"], cwd=tmp_path, check=True)
    azar = np.random.default_rng(1)
    t = np.arange(80 * n).reshape(80, n) / fs
    mandan = []
    for hz in (250, 550, 1000, 1800, 2700, 3700):
        x = np.round(3000 * np.sin(2 * np.pi * hz * t) * np.linspace(0.01, 1, 80)[:, None] + azar.normal(0, 20, t.shape)).astype("<i2")
        r = subprocess.run([tmp_path / "p"], input=x.tobytes(), capture_output=True, check=True).stdout.decode().splitlines()
        assert set(map(float, r[0].split())) == {0}                  # sin sonido no divide entre cero
        v = np.array(list(map(float, r[1].split())))
        assert np.abs(v - con_numpy(x.astype(float), bordes)).max() < 0.01
        mandan.append(int(v[:6].argmax()))
        assert v[mandan[-1]] > 70 and len(v) == len(arduino.TONOS) == len(microbit.TONOS)
    assert mandan == [0, 1, 2, 3, 4, 5]


def test_tonos_en_la_arduino_simulada(tmp_path):
    placa = compilar(tmp_path / "p")
    lineas, _ = ejecutar(placa, tmp_path / "flash", 0, "tono=1000", 4500, "tono=3000", 9500, "tono=250", 14000, "fin=")
    nombres = arduino.columnas(list(arduino.POR_ID))
    vivos = [dict(zip(nombres, map(float, x[2].split(",")))) for x in lineas if x[1] == "V"]
    fuerte = [max(arduino.TONOS[:6], key=lambda b: v[f"bandas_{b}"]) for v in vivos]
    assert [fuerte[1], fuerte[6], fuerte[-1]] == ["medios", "agudos", "muy_graves"] and vivos[1]["bandas_sonando"] == 100
    assert all(99.5 < sum(v[f"bandas_{b}"] for b in arduino.TONOS[:6]) < 100.5 for v in vivos)


def test_el_programa_solo_lleva_lo_que_usa():
    sin, con = (arduino.programa([x], [], ["A"], T) for x in ("sonido", "bandas"))
    assert "tonos.h" not in sin and "tonos.h" in con
    assert arduino.conexiones(["sonido", "bandas"], []) == arduino.conexiones(["sonido"], []) == arduino.conexiones(["bandas"], [])
    sin, con = (microbit.proyecto([], [x], ["A"], "x", T) for x in ("ldr", "tonos"))
    assert not set(microbit.FUENTES_TONOS) & set(sin) and "disablesVariants" not in sin["pxt.json"]
    assert set(microbit.FUENTES_TONOS) <= set(con) and '"mbdal"' in con["pxt.json"]
    assert microbit.pines(["tonos"]) == {"tonos": ()} and microbit.rango("tonos_fuerza") == (0, 100)


def test_de_registrar_a_reconocer(app, docente, base, tmp_path):  # noqa: F811
    """Todo el camino: la placa registra dos sonidos, el servidor entrena y la placa los reconoce igual que él."""
    clases = ["Grave", "Agudo"]
    placa = compilar(tmp_path / "r", "bandas,sonido", clases)
    guion = [(3000, "orden=G"), (16500, "orden=G"), (30000, "orden=C1"), (31000, "orden=G"), (46000, "orden=G")]
    # Un tono distinto cada medio segundo: las filas iguales se descartan al importar.
    guion += [(500 * i, f"tono={250 + 4 * i if i < 60 else 2000 + 12 * i}") for i in range(124)]
    lineas, _ = ejecutar(placa, tmp_path / "flash", *(x for par in sorted(guion) for x in par), 62000, "fin=")
    _, filas, fin = bloque(lineas)
    assert fin == [40]
    _importar(docente, base, "\n".join(filas[i] for i in range(41)))
    m = _entrenar(app, docente, base, "numeros_kit_arduino", {"modelo": "bosque"})
    z = zipfile.ZipFile(io.BytesIO(docente.get(f"{base}/modelos/{m['id']}/descargar/kit_arduino").content))
    ino = next(z.read(n).decode() for n in z.namelist() if n.endswith(".ino"))
    assert "led(true)" in ino and "pitar(1)" not in ino            # se oiría a sí misma
    lineas = _ejecutar(_placa(z, tmp_path / "m"), 0, "tono=350", 8000, "tono=2700", 16000, "fin=")
    vistas = [x.split("|")[3].split(",", 1) for x in lineas if re.match(r"EMML\|[0-9A-F]+\|1\|", x)]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(f for _, f in vistas)}).json()["resultados"]
    servidor = [clases[int(np.argmax(x["predicciones"][0]["probabilidades"]))] for x in r]
    assert [c for c, _ in vistas] == servidor and servidor[1:5] == ["Grave"] * 4 and servidor[-4:] == ["Agudo"] * 4


def test_el_modelo_de_micro_bit_mide_igual_que_el_registro(tmp_path):
    f = _fuentes(exportar_mb(modelo_mb("tonos,ldr", 3)[3], tmp_path))
    registro = microbit.proyecto(*microbit.leer_receta("tonos,ldr"), ["A"], "x", T)
    assert all(f[n] == registro[n] for n in (*microbit.FUENTES_TONOS, "kit.ts", "medida.ts")) and '"mbdal"' in f["pxt.json"]
    lineas = ejecutar_mb(tmp_path, f, [[4500, "fin", 0]])
    vivos = [x.split("|")[2].split(",") for x in lineas if x.startswith("EMML|V|")]
    assert vivos and all(len(v) == 12 for v in vivos)
