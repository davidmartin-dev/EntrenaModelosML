"""«Números» en los exportadores (2.0, fase 2).

Cada algoritmo de números se descarga en los siete destinos y los motores de Python, JavaScript,
Java (App Inventor) y C++ (placas) dan los mismos porcentajes que el servidor. Java necesita el
.jar de org.json (variable EMML_JSON_JAR o ~/jvm/json-*.jar); sin él, esa prueba se salta.
"""

import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest
from test_exportadores import DESTINOS, _descargar, _portable
from test_numeros import ALGORITMOS, numeros  # noqa: F401  (fixture)
from test_pruebas import _entrenar

from entrenamodelosml.exportadores import CARPETA_INTEGRADOS
from entrenamodelosml.exportadores.api import CARPETA_MOTOR

FILAS = ["0,05;-0,1;9,85", "2.2,1.1,8.7", "1 0.5 9.4", "0.3, 0.2, 9.6", "1.7\t0,9\t9,1"]
NOMBRE = "acelerometro"

PRUEBA_CPP = r"""
#include <cstdio>
#include <cstring>
#include "emml.h"
int main() {
  static float prob[EMML_CLASES], valores[EMML_RASGOS];
  static char linea[2048];
  while (fgets(linea, sizeof(linea), stdin)) {
    linea[strcspn(linea, "\n")] = 0;
    if (emml::leerNumeros(linea, valores) != EMML_RASGOS) { printf("ERROR\n"); continue; }
    emml::clasificarNumeros(valores, prob);
    for (int c = 0; c < EMML_CLASES; c++) printf("%s%.9g", c ? " " : "", prob[c]);
    printf("\n");
  }
  return 0;
}
"""

PRUEBA_JAVA = """
import es.entrenamodelosml.Motor;
import java.io.*;
import java.nio.file.*;
public class Prueba {
  public static void main(String[] a) throws Exception {
    Motor m = new Motor(new String(Files.readAllBytes(Paths.get(a[0])), "UTF-8"));
    BufferedReader r = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
    for (String l; (l = r.readLine()) != null; ) {
      double[] p = m.probabilidades(l);
      StringBuilder s = new StringBuilder();
      for (int c = 0; c < p.length; c++) s.append(c > 0 ? " " : "").append(p[c]);
      System.out.println(s);
    }
  }
}
"""


def _jar_json():
    if os.environ.get("EMML_JSON_JAR"):
        return Path(os.environ["EMML_JSON_JAR"])
    return next(iter(sorted((Path.home() / "jvm").glob("json-*.jar"))), None)


@pytest.fixture(scope="module")
def java(tmp_path_factory):
    """Motor.java compilado (una vez por módulo); None si no hay javac o el .jar de org.json."""
    jar = _jar_json()
    if shutil.which("javac") is None or jar is None or not jar.exists():
        return None
    d = tmp_path_factory.mktemp("java")
    (d / "Prueba.java").write_text(PRUEBA_JAVA)
    fuentes = CARPETA_INTEGRADOS / "appinventor" / "java"
    r = subprocess.run(["javac", "-encoding", "UTF-8", "-cp", str(jar), "-d", str(d),
                        str(fuentes / "es/entrenamodelosml/Motor.java"), str(d / "Prueba.java")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return ["java", "-cp", f"{d}{os.pathsep}{jar}", "Prueba"]


def _modelo(app, docente, numeros, modulo):  # noqa: F811
    p, base = numeros
    return p, base, _entrenar(app, docente, base, modulo)


def _servidor(cliente, base, mid):
    r = cliente.post(f"{base}/probar", data={"modelos": str(mid), "texto": "\n".join(FILAS)}).json()
    assert not r["rechazadas"], r["rechazadas"]
    return np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])


@pytest.mark.parametrize("modulo", ALGORITMOS)
def test_numeros_en_todos_los_destinos_y_motores(app, docente, numeros, modulo, tmp_path, java):  # noqa: F811
    p, base, m = _modelo(app, docente, numeros, modulo)
    r = docente.get(f"{base}/modelos/{m['id']}/descargas").json()
    assert r["disponible"] and [d["destino"] for d in r["destinos"]] == DESTINOS
    ref = _servidor(docente, base, m["id"])
    assert ref.argmax(1).tolist()[:2] == [0, 1]

    # Python: la librería y su ejemplo, con una fila escrita y con un CSV con cabecera.
    z = zipfile.ZipFile(io.BytesIO(_descargar(docente, base, m["id"], "python").content))
    z.extractall(tmp_path / "py")
    carpeta = tmp_path / "py" / f"{NOMBRE}_python"
    codigo = f"import json, {NOMBRE} as m; print(json.dumps([m.probabilidades(f) for f in {FILAS!r}]))"
    salida = subprocess.run([sys.executable, "-c", codigo], cwd=carpeta, capture_output=True, text=True)
    assert np.abs(np.array(json.loads(salida.stdout)) - ref).max() < 1e-5, salida.stderr
    (carpeta / "filas.csv").write_text("x;y;z\n" + "\n".join(FILAS[:2]) + "\n")
    salida = subprocess.run([sys.executable, "ejemplo.py", "filas.csv"], cwd=carpeta, capture_output=True, text=True)
    assert salida.stdout.count("->") == 2 and "quieto" in salida.stdout, salida.stdout + salida.stderr
    assert "x, y, z" in z.read(f"{NOMBRE}_python/ejemplo.py").decode()

    portable = _portable(app, base, m["id"])
    (tmp_path / "m.json").write_text(json.dumps(portable))

    # JavaScript (TurboWarp y la página HTML usan motor.js).
    if shutil.which("node"):
        programa = (f"const E=require({json.dumps(str(CARPETA_MOTOR / 'motor.js'))});"
                    "const m=new E.Modelo(require('./m.json'));"
                    f"console.log(JSON.stringify({json.dumps(FILAS)}.map(f=>m.probabilidades(f))));"
                    "console.log(JSON.stringify(m.probabilidades([0.05,-0.1,9.85])));"
                    "console.log(JSON.stringify(m.entrada))")
        s = subprocess.run(["node", "-e", programa], cwd=tmp_path, capture_output=True, text=True)
        assert s.returncode == 0, s.stderr
        lineas = s.stdout.splitlines()
        assert np.abs(np.array(json.loads(lineas[0])) - ref).max() < 1e-5
        assert np.abs(np.array(json.loads(lineas[1])) - ref[0]).max() < 1e-5
        assert json.loads(lineas[2]) == {"tipo": "numeros", "dimension": 3, "columnas": ["x", "y", "z"]}

    # Java (App Inventor).
    if java:
        s = subprocess.run([*java, str(tmp_path / "m.json")], input="\n".join(FILAS) + "\n",
                           capture_output=True, text=True)
        assert s.returncode == 0, s.stderr
        jv = np.array([[float(v) for v in linea.split()] for linea in s.stdout.splitlines()])
        assert np.abs(jv - ref).max() < 1e-5

    # C++ (placas): compila el motor del sketch con g++ y lee las mismas filas.
    if shutil.which("g++"):
        for destino, generador in (("unor4", "medida"), ("unor4", "generico"), ("esp32s3", "medida")):
            r = _descargar(docente, base, m["id"], destino, {"generador": generador})
            z = zipfile.ZipFile(io.BytesIO(r.content))
            z.extractall(tmp_path / generador / destino)
            sketch = tmp_path / generador / destino / f"{NOMBRE}_{destino}" / NOMBRE
            modelo_h = (sketch / "modelo.h").read_text()
            assert "EMML_RASGOS_VECTOR 1" in modelo_h
            # A medida: todo salvo los k vecinos (que siguen con el genérico).
            a_medida = generador == "medida" and modulo != "numeros_vecinos"
            assert ("#define EMML_A_MEDIDA 1" in modelo_h) == a_medida
            if a_medida and modulo in ("numeros_arbol", "numeros_bosque"):
                assert "static const float* arbol1(const float* x)" in modelo_h and "if (x[" in modelo_h
                assert "   // x <= " in modelo_h or "   // y <= " in modelo_h or "   // z <= " in modelo_h
            if a_medida and modulo == "numeros_red":
                assert "static void capa1(const float* x, float* y)" in modelo_h
            (sketch / "prueba.cpp").write_text(PRUEBA_CPP)
            exe = sketch / "prueba"
            c = subprocess.run(["g++", "-O2", "-std=c++17", "-Wall", "-Werror", "-Wno-unused-function",
                                "-Wno-unused-variable", "-I", str(sketch), str(sketch / "prueba.cpp"), "-o", str(exe)],
                               capture_output=True, text=True)
            assert c.returncode == 0, c.stderr[:3000]
            s = subprocess.run([str(exe)], input="\n".join(FILAS) + "\n", capture_output=True, text=True)
            cpp = np.array([[float(v) for v in linea.split()] for linea in s.stdout.splitlines()])
            assert np.abs(cpp - ref).max() < 1e-5, (destino, cpp, ref)


def test_numeros_destinos_propios(app, docente, numeros, tmp_path):  # noqa: F811
    p, base, m = _modelo(app, docente, numeros, "numeros_arbol")
    # Placa con sensores: sensores.h con las columnas y el sketch que llama a leerSensores().
    r = _descargar(docente, base, m["id"], "esp32s3", {"entrada": "sensores"})
    z = zipfile.ZipFile(io.BytesIO(r.content))
    raiz = f"{NOMBRE}_esp32s3/{NOMBRE}/"
    sensores = z.read(raiz + "sensores.h").decode()
    assert "valores[0] = x" in sensores and "valores[2] = z" in sensores and "Adafruit_MPU6050" in sensores
    ino = z.read(raiz + f"{NOMBRE}.ino").decode()
    assert '#include "sensores.h"' in ino and "leerSensores(valores)" in ino and "#NUM " in ino
    assert "## Sensores" in z.read(f"{NOMBRE}_esp32s3/LEEME.md").decode()
    assert "EMML_ENTRADA_SENSORES 1" in z.read(raiz + "modelo.h").decode()
    # Sin sensores, la entrada es el puerto serie; la cámara no vale para números.
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/esp32s3", params={"opciones": '{"entrada": "camara"}'})
    assert r.status_code == 422
    leeme = zipfile.ZipFile(io.BytesIO(_descargar(docente, base, m["id"], "unor4").content)).read(
        f"{NOMBRE}_unor4/LEEME.md").decode()
    assert "## Números" in leeme and "x, y, z" in leeme and "Fila de 3 números (x, y, z)" in leeme
    # enviar.py manda las filas de un CSV con #NUM.
    enviar = z.read(f"{NOMBRE}_esp32s3/enviar.py").decode()
    assert 'TIPO = "numeros"' in enviar and "#NUM " in enviar
    compile(enviar, "enviar.py", "exec")

    # TurboWarp: bloques de números y una lista «medidas» en el proyecto de ejemplo.
    z = zipfile.ZipFile(io.BytesIO(_descargar(docente, base, m["id"], "turbowarp").content))
    js = z.read(f"{NOMBRE}_turbowarp/{NOMBRE}.js").decode()
    assert "reconocer la lista [LISTA]" in js and "clase de los números [NUMEROS]" in js
    sb3 = zipfile.ZipFile(io.BytesIO(z.read(f"{NOMBRE}_turbowarp/{NOMBRE}_ejemplo.sb3")))
    proyecto = json.loads(sb3.read("project.json"))
    objeto = proyecto["targets"][1]
    nombre_lista, valores = next(iter(objeto["lists"].values()))
    assert nombre_lista == "medidas" and len(valores) == 3
    assert any(b["opcode"].endswith("_claseDeNumeros") for b in objeto["blocks"].values())

    # App Inventor: la app de ejemplo parte el texto por comas y llama a ReconocerNumeros.
    z = zipfile.ZipFile(io.BytesIO(_descargar(docente, base, m["id"], "appinventor").content))
    aia = zipfile.ZipFile(io.BytesIO(z.read(f"{NOMBRE}_appinventor/{NOMBRE}_ejemplo.aia")))
    bky = next(aia.read(n).decode() for n in aia.namelist() if n.endswith(".bky"))
    assert 'method_name="ReconocerNumeros"' in bky and 'type="text_split"' in bky
    aix = zipfile.ZipFile(io.BytesIO(z.read(f"{NOMBRE}_appinventor/entrenamodelosml.aix")))
    componentes = next(aix.read(n).decode() for n in aix.namelist() if n.endswith("components.json"))
    assert "ReconocerNumeros" in componentes and "Columnas" in componentes

    # Página HTML: casillas por columna y CSV.
    pagina = _descargar(docente, base, m["id"], "html").text
    assert 'data-tipo="numeros"' in pagina and "archivo-csv" in pagina and "Fila de 3 números" in pagina
