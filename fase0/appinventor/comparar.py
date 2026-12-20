"""Comprueba que el clasificador en Java (núcleo de la extensión .aix) da las
mismas probabilidades que sklearn. Necesita javac y el jar de org.json.

Uso: python comparar.py RUTA_JSON_JAR
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "texto_clasico"))
import comparar as texto  # noqa: E402
import exportar as ex  # noqa: E402


def main(jar):
    tmp = Path(tempfile.mkdtemp())
    fuentes = [str(p) for p in (AQUI / "src").rglob("ClasificadorLineal.java")] + [str(AQUI / "PruebaJVM.java")]
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", str(tmp)] + fuentes, check=True)
    import random
    frases, etiquetas = texto.generar(30, random.Random(0))
    (tmp / "frases.txt").write_text("\n".join(texto.PRUEBAS) + "\n", encoding="utf-8")
    for alg in ("naive_bayes", "regresion_logistica"):
        modelo = ex.entrenar(frases, etiquetas, alg)
        vec, m = modelo["_sklearn"]
        sk = m.predict_proba(vec.transform(texto.PRUEBAS))
        (tmp / "modelo.json").write_text(ex.a_json(modelo, texto.CLASES), encoding="utf-8")
        salida = subprocess.run(["java", "-Dfile.encoding=UTF-8", "-cp", f"{tmp}:{jar}", "PruebaJVM",
                                 str(tmp / "modelo.json"), str(tmp / "frases.txt")],
                                capture_output=True, check=True, text=True).stdout
        jv = np.loadtxt(salida.splitlines())
        print(f"{alg}: máx |Java - sklearn| = {np.abs(jv - sk).max():.2e}")
        assert np.abs(jv - sk).max() < 1e-6


if __name__ == "__main__":
    main(sys.argv[1])
