"""Fichas de los kits (docs/actividades/kit-*): sus programas funcionan en la placa simulada, con sus clases, en los dos idiomas."""

import re
import subprocess

import pytest
import test_kit_arduino as r4
import test_kit_microbit_modelo as mb
from test_experimentales import RAIZ

from entrenamodelosml import microbit
from entrenamodelosml.kits import arduino as kit_r4
from entrenamodelosml.kits import microbit as kit_mb

DOCS = RAIZ.parent / "docs"
IDIOMAS = {"es": "actividades", "en": "en/activities"}
ARDUINO = {1: ["acelerometro"], 2: ["luz", "bandas"], 3: ["acelerometro", "bandas"], 4: ["bandas"]}
MICROBIT = {1: "tierra,ldr", 2: "acelerometro,ldr,vibracion", 3: "eco", 4: "joystick", 5: "tonos"}


def _ficha(idioma, carpeta, numero):
    md = next((DOCS / IDIOMAS[idioma] / carpeta).glob(f"{numero}-*.md")).read_text(encoding="utf-8")
    clases = re.findall(r"^\| \*\*(.+?)\*\* \|", md, re.M)
    indice = (DOCS / IDIOMAS[idioma] / carpeta / "README.md").read_text(encoding="utf-8")
    fila = next(x for x in indice.splitlines() if x.startswith(f"| [{numero}. ")).split(" | ")[2]
    assert set(re.split(r", | a | to ", fila)) <= set(clases)
    return clases, re.search(r"```\w+\n(.*?)```", md, re.S).group(1)


@pytest.mark.parametrize("idioma", IDIOMAS)
@pytest.mark.parametrize("numero", ARDUINO)
def test_arduino(tmp_path, monkeypatch, idioma, numero):
    clases, propio = _ficha(idioma, "kit-arduino", numero)
    columnas = kit_r4.columnas(ARDUINO[numero])
    monkeypatch.setattr(r4, "COLUMNAS", columnas)
    m = r4._modelo(4, 4, len(clases))[3]
    m["clases"] = clases
    z = r4._exportar(columnas, m, tmp_path)
    placa = r4._placa(z, tmp_path / "z")          # comprueba antes el programa sin cambios
    ino = next((tmp_path / "z").glob("*/*.ino"))
    codigo = ino.read_text(encoding="utf-8")
    a, b = codigo.index("void alEmpezar"), codigo.index("// =====", codigo.index("void enCadaMedida"))
    ino.write_text(codigo[:a] + propio + "\n" + codigo[b:], encoding="utf-8")
    usadas = set(re.findall(r"CLASE_\w+", propio))
    assert usadas and usadas <= set(re.findall(r"CLASE_\w+", codigo[:a]))
    r = subprocess.run(["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused", "-Wno-format-truncation", f"-I{r4.AQUI / 'placa_r4'}", f"-I{ino.parent}",
                        f'-DPROGRAMA="{ino}"', str(r4.AQUI / "placa_r4/main.cpp"), "-o", str(placa)], capture_output=True, text=True)
    assert r.returncode == 0 and "warning" not in r.stderr, r.stderr[-2000:]
    assert any(x.startswith("EMML|P|") for x in r4._ejecutar(placa, 12000, "fin="))


@pytest.mark.parametrize("idioma", IDIOMAS)
@pytest.mark.parametrize("numero", MICROBIT)
def test_microbit(tmp_path, idioma, numero):
    clases, propio = _ficha(idioma, "kit-microbit", numero)
    f = mb._fuentes(mb._exportar(mb._modelo(MICROBIT[numero], 1, clases=clases)[3], tmp_path))
    ids = set(re.findall(r"^    (\w+),?$", f["bloques.ts"].split("enum MedidaML")[0], re.M)) - {"NoLoSe"}
    usadas = set(re.findall(r"ClaseML\.(\w+)", propio))
    assert usadas <= ids and len(ids) == len(clases) and (usadas == ids or numero == 5)
    for espacio, fuente in (("miModelo", "bloques.ts"), ("salidasML", "salidas.ts")):
        assert set(re.findall(rf"{espacio}\.(\w+)", propio)) <= set(re.findall(r"export function (\w+)", f[fuente]))
    for grupo, fuente in (("MedidaML", "bloques.ts"), ("ColorML", "salidas.ts"), ("LuzML", "salidas.ts")):
        miembros = re.search(rf"enum {grupo} \{{(.*?)\n\}}", f[fuente], re.S)
        assert {x for x in re.findall(rf"{grupo}\.(\w+)", propio)} <= set(re.findall(r"^    (\w+)", miembros.group(1), re.M))
    f["main.ts"] = propio
    assert any(x.startswith("EMML|P|") for x in mb._ejecutar(tmp_path, f, [[8000, "fin", 0]]))
    # Y una vez cada cosa que la ficha hace al empezar una clase.
    f["main.ts"] = "const pruebas: (() => void)[] = []\n" + re.sub(r"miModelo\.alEmpezar\(ClaseML\.\w+, ", "pruebas.push(", propio) + \
        "miModelo.claseReconocida()\nfor (const p of pruebas) p()\n"
    lineas = mb._ejecutar(tmp_path, f, [[60000, "fin", 0]])
    assert sum(x.startswith(("PANTALLA", "PIN", "TIRA")) for x in lineas) >= len(usadas)


def test_las_etiquetas_caben_en_las_placas():
    for idioma in IDIOMAS:
        for carpeta, fichas in (("kit-arduino", ARDUINO), ("kit-microbit", MICROBIT)):
            for n in fichas:
                clases = _ficha(idioma, carpeta, n)[0]
                assert len(set(microbit.etiquetas(clases))) == len(clases)
    assert kit_mb.receta_de(kit_mb.columnas(*kit_mb.leer_receta(MICROBIT[2]))) == ["acelerometro", "ldr", "vibracion"]
