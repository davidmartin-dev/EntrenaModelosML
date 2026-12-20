"""Entrena NB y RL con un conjunto de frases en castellano y compara las
probabilidades de sklearn, la referencia lineal, C++ y JavaScript.

Uso: python comparar.py
"""

from __future__ import annotations

import json
import random
import subprocess
import tempfile
from pathlib import Path

import numpy as np

import exportar as ex

AQUI = Path(__file__).parent

CLASES = ["contento", "triste", "enfadado"]
PLANTILLAS = {
    "contento": ["hoy estoy {m} feliz", "qué día tan {b}", "me encanta {c}", "estoy {m} contento con {c}",
                 "¡genial, {c} ha salido bien!", "me lo he pasado {b}", "qué alegría {c}"],
    "triste": ["hoy estoy {m} triste", "echo de menos {c}", "qué pena {c}", "me siento {m} solo",
               "no me ha salido bien {c}", "tengo ganas de llorar", "estoy {m} desanimado con {c}"],
    "enfadado": ["estoy {m} enfadado", "qué rabia {c}", "no aguanto {c}", "me molesta {m} {c}",
                 "¡déjame en paz!", "estoy harto de {c}", "me pone de mal humor {c}"],
}
RELLENO = {"m": ["muy", "bastante", "super", "algo", "tan"],
           "b": ["bueno", "estupendo", "fantástico", "chulo", "genial"],
           "c": ["el partido", "la excursión", "mi amigo", "el examen", "la música", "el recreo", "los deberes"]}

PRUEBAS = ["¡Qué día tan FANTÁSTICO!", "Echo de menos a mi perro", "no aguanto más los deberes",
           "ñandú pingüino acción", "palabras desconocidas totalmente", "", "estoy contento pero harto",
           "Me ENCANTA la música 🎵", "  muy   muy   triste  "]


def generar(n_por_clase: int, rng: random.Random):
    frases, etiquetas = [], []
    for c, nombre in enumerate(CLASES):
        for _ in range(n_por_clase):
            p = rng.choice(PLANTILLAS[nombre])
            frases.append(p.format(**{k: rng.choice(v) for k, v in RELLENO.items()}))
            etiquetas.append(c)
    return frases, etiquetas


def main():
    rng = random.Random(0)
    frases, etiquetas = generar(30, rng)
    tmp = Path(tempfile.mkdtemp())
    (tmp / "frases.txt").write_text("\n".join(PRUEBAS) + "\n", encoding="utf-8")
    for alg in ("naive_bayes", "regresion_logistica"):
        modelo = ex.entrenar(frases, etiquetas, alg)
        vec, m = modelo["_sklearn"]
        sk = m.predict_proba(vec.transform(PRUEBAS))
        if sk.shape[1] == 1:
            sk = np.hstack([1 - sk, sk])
        lin = np.array([ex.predecir(modelo, f) for f in PRUEBAS])

        carpeta = tmp / alg
        carpeta.mkdir()
        (carpeta / "modelo_texto.h").write_text(ex.a_cabecera_c(modelo, CLASES), encoding="utf-8")
        (carpeta / "modelo.json").write_text(ex.a_json(modelo, CLASES), encoding="utf-8")
        binario = carpeta / "prueba"
        subprocess.run(["g++", "-O2", "-std=c++17", f"-I{carpeta}", f"-I{AQUI}", "-o", str(binario),
                        str(AQUI / "prueba_cpp.cpp")], check=True)
        cpp = np.loadtxt(subprocess.run([str(binario)], input=(tmp / "frases.txt").read_bytes(),
                                        capture_output=True, check=True).stdout.decode().splitlines())
        js_code = ("const {clasificarTexto}=require(process.argv[1]);const fs=require('fs');"
                   "const M=JSON.parse(fs.readFileSync(process.argv[2]));"
                   "for(const f of fs.readFileSync(process.argv[3],'utf8').split('\\n').slice(0,-1))"
                   "console.log(clasificarTexto(M,f).join(' '));")
        js = np.loadtxt(subprocess.run(["node", "-e", js_code, str(AQUI / "clasificador_texto.js"),
                                        str(carpeta / "modelo.json"), str(tmp / "frases.txt")],
                                       capture_output=True, check=True).stdout.decode().splitlines())
        tam_flash = len(modelo["vocabulario"]) * (len(CLASES) * 4 + 2 + (4 if modelo["idf"] else 0)) \
            + sum(len(w) + 1 for w in modelo["vocabulario"])
        print(f"\n{alg}: vocabulario {len(modelo['vocabulario'])} palabras, tablas ≈ {tam_flash / 1024:.1f} KB")
        print(f"  máx |lineal - sklearn| = {np.abs(lin - sk).max():.2e}")
        print(f"  máx |C++ - sklearn|    = {np.abs(cpp - sk).max():.2e}")
        print(f"  máx |JS - sklearn|     = {np.abs(js - sk).max():.2e}")
        for f, p in zip(PRUEBAS, cpp):
            print(f"  {f[:34]!r:<38} -> {CLASES[int(np.argmax(p))]:<9} {p.max():.0%}")
        assert np.abs(cpp - sk).max() < 1e-4 and np.abs(js - sk).max() < 1e-4
        (AQUI / f"modelo_{alg}.h").write_text(ex.a_cabecera_c(modelo, CLASES), encoding="utf-8")


if __name__ == "__main__":
    main()
