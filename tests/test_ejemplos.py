"""Editor de clases y ejemplos: subida, normalización, duplicados, cuota, papelera, .zip."""

import io
import json
import subprocess
import wave
import zipfile

import numpy as np
import pytest
from PIL import Image

from entrenamodelosml import medios
from entrenamodelosml.almacen import carpeta_proyecto


def png(color=(255, 0, 0), tam=(800, 600), exif_gps=False):
    b = io.BytesIO()
    img = Image.new("RGB", tam, color)
    if exif_gps:
        exif = Image.Exif()
        exif[0x8825] = {1: "N", 2: (40.0, 25.0, 0.0)}  # GPSInfo
        img.save(b, "JPEG", exif=exif)
    else:
        img.save(b, "PNG")
    return b.getvalue()


def sonido(segundos=2.5, formato="wav"):
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f=440:d={segundos}",
                           "-ar", "44100", "-ac", "2", "-f", formato, "pipe:1"], capture_output=True, check=True).stdout


def zip_de(archivos):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for nombre, contenido in archivos.items():
            z.writestr(nombre, contenido)
    return b.getvalue()


@pytest.fixture
def proyecto(docente, nuevo_cliente):
    """Devuelve una función que crea un proyecto del tipo pedido y un alumno dentro."""
    g = docente.post("/api/grupos", json={"nombre": "Grupo"}).json()

    def crear(tipo="imagen", nombre="Proyecto"):
        p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": nombre, "clave": "clave1234", "tipo": tipo}).json()
        alumno = nuevo_cliente()
        assert alumno.post("/api/sesion/proyecto", json={"nombre": nombre, "clave": "clave1234"}).status_code == 200
        return p, alumno
    crear.grupo = g
    return crear


def subir(c, pid, cid, archivos, origen="archivo"):
    r = c.post(f"/api/proyectos/{pid}/clases/{cid}/ejemplos", data={"origen": origen},
               files=[("archivos", (n, d)) for n, d in archivos])
    assert r.status_code == 201, r.text
    return r.json()


def test_clases_crear_renombrar_ordenar(proyecto):
    p, a = proyecto()
    base = f"/api/proyectos/{p['id']}/clases"
    gato = a.post(base, json={"nombre": " Gato "}).json()
    perro = a.post(base, json={"nombre": "perro"}).json()
    assert gato["nombre"] == "Gato"
    assert a.post(base, json={"nombre": "GATO"}).status_code == 409
    assert a.post(base, json={"nombre": "Gató"}).status_code == 409
    assert a.patch(f"{base}/{perro['id']}", json={"nombre": "gato"}).status_code == 409
    assert a.patch(f"{base}/{perro['id']}", json={"nombre": "Perro"}).json()["nombre"] == "Perro"
    assert a.put(f"{base}/orden", json={"ids": [perro["id"], gato["id"]]}).status_code == 204
    assert [c["nombre"] for c in a.get(base).json()["clases"]] == ["Perro", "Gato"]


def test_imagenes_normalizadas_sin_metadatos_y_duplicados(app, proyecto):
    p, a = proyecto()
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "rojo"}).json()
    r = subir(a, p["id"], c["id"], [("a.png", png()), ("b.jpg", png((0, 0, 255), exif_gps=True)),
                                     ("c.png", png()), ("mal.jpg", b"no soy una imagen"), ("x.mp3", b"123")])
    assert r["anadidas"] == 2 and r["duplicadas"] == 1
    assert {x["motivo"] for x in r["rechazadas"]} == {"error.archivo_no_valido", "error.tipo_de_archivo"}
    lista = a.get(f"/api/proyectos/{p['id']}/clases/{c['id']}/ejemplos").json()
    assert {(x["ancho"], x["alto"]) for x in lista} == {(512, 384)}
    imagen = a.get(f"/api/proyectos/{p['id']}/ejemplos/{lista[0]['id']}/archivo")
    assert imagen.headers["content-type"] == "image/jpeg"
    assert not Image.open(io.BytesIO(imagen.content)).getexif()
    assert a.get(f"/api/proyectos/{p['id']}/ejemplos/{lista[0]['id']}/miniatura").status_code == 200
    # Los recuentos de la fase 1 ven las imágenes.
    assert a.get("/api/proyecto").json()["recursos"]["imagenes"] == 2


def test_audio_troceado_en_segundos(proyecto):
    p, a = proyecto("audio", "Sonidos")
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "pitido"}).json()
    r = subir(a, p["id"], c["id"], [("tono.ogg", sonido(2.5, "ogg")), ("corto.wav", sonido(0.1))], "microfono")
    assert r["anadidas"] == 3
    assert r["rechazadas"][0]["motivo"] == "error.audio_demasiado_corto"
    m = a.get(f"/api/proyectos/{p['id']}/clases/{c['id']}/ejemplos").json()[0]
    assert m["origen"] == "microfono"
    w = wave.open(io.BytesIO(a.get(f"/api/proyectos/{p['id']}/ejemplos/{m['id']}/archivo").content))
    assert (w.getnchannels(), w.getframerate(), w.getnframes()) == (1, 16000, 16000)


def test_audio_cortado_por_palabras(proyecto):
    azar = np.random.default_rng(0)
    t = np.arange(16000 * 6) / 16000
    x = azar.normal(0, 60, len(t))
    # Tres «palabras»: la segunda tiene dos sílabas con una pausa corta. Y un clic, que no cuenta.
    for desde, hasta in ((0.8, 1.3), (2.2, 2.45), (2.6, 2.9), (4.4, 5.1)):
        x += 6000 * np.sin(2 * np.pi * 440 * t) * ((t > desde) & (t < hasta))
    x[16000 * 35 // 10:16000 * 35 // 10 + 300] += 6000
    trozos = [np.frombuffer(p, "<i2") for p in medios.separar_palabras(x.astype("<i2").tobytes())]
    assert [len(p) for p in trozos] == [16000] * 3
    for p, dura in zip(trozos, (0.5, 0.7, 0.7)):
        suena = np.flatnonzero(np.abs(p) > 3000) / 16000
        assert abs(suena[0] + suena[-1] - 1) < 0.06 and abs(suena[-1] - suena[0] - dura) < 0.03
    assert medios.separar_palabras(azar.normal(0, 60, 32000).astype("<i2").tobytes()) == []

    p, a = proyecto("audio", "Palabras")
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "música"}).json()
    archivo = io.BytesIO()
    with wave.open(archivo, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(x.astype("<i2").tobytes())
    url = f"/api/proyectos/{p['id']}/clases/{c['id']}/ejemplos"
    r = a.post(url, files=[("archivos", ("larga.wav", archivo.getvalue()))], data={"por_palabras": "true"}).json()
    assert r["anadidas"] == 3
    r = a.post(url, files=[("archivos", ("larga.wav", archivo.getvalue()))]).json()
    assert r["anadidas"] == 6
    r = a.post(url, files=[("archivos", ("pitido.wav", sonido(1)))], data={"por_palabras": "true"}).json()
    assert r["rechazadas"][0]["motivo"] == "error.sin_palabras"


def test_frases_una_por_linea(proyecto):
    p, a = proyecto("texto", "Frases")
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "saludo"}).json()
    r = a.post(f"/api/proyectos/{p['id']}/clases/{c['id']}/frases", json={"texto": "Hola\n\n  buenos   días\nHOLA\n"}).json()
    assert r["anadidas"] == 2 and r["duplicadas"] == 1
    assert [x["texto"] for x in a.get(f"/api/proyectos/{p['id']}/clases/{c['id']}/ejemplos").json()] == ["buenos días", "Hola"]
    r = subir(a, p["id"], c["id"], [("mas.txt", "adiós\nhasta luego\n".encode("cp1252"))])
    assert r["anadidas"] == 2


def test_mover_papelera_restaurar_y_borrar(app, proyecto):
    p, a = proyecto()
    base = f"/api/proyectos/{p['id']}"
    c1 = a.post(f"{base}/clases", json={"nombre": "uno"}).json()
    c2 = a.post(f"{base}/clases", json={"nombre": "dos"}).json()
    subir(a, p["id"], c1["id"], [(f"{i}.png", png((i * 40, 0, 0))) for i in range(4)])
    ids = [m["id"] for m in a.get(f"{base}/clases/{c1['id']}/ejemplos").json()]
    assert a.post(f"{base}/ejemplos/mover", json={"ids": ids[:2], "clase_id": c2["id"]}).status_code == 204
    assert {c["nombre"]: c["num_ejemplos"] for c in a.get(f"{base}/clases").json()["clases"]} == {"uno": 2, "dos": 2}
    # Borrado lógico y restauración.
    a.post(f"{base}/ejemplos/papelera", json={"ids": [ids[2]]})
    assert a.get(f"{base}/clases").json()["en_papelera"] == 1
    a.post(f"{base}/papelera/restaurar", json={"ids": [ids[2]]})
    assert a.get(f"{base}/clases").json()["en_papelera"] == 0
    # Borrar una clase manda sus ejemplos a la papelera; al restaurar se vuelve a crear la clase.
    assert a.delete(f"{base}/clases/{c2['id']}").json() == {"a_papelera": 2}
    papelera = a.get(f"{base}/papelera").json()
    assert {m["clase_nombre"] for m in papelera} == {"dos"}
    assert a.post(f"{base}/papelera/restaurar", json={"ids": [papelera[0]["id"]]}).json() == {"clases_creadas": ["dos"]}
    # Borrado definitivo.
    a.post(f"{base}/ejemplos/papelera", json={"ids": [ids[3]]})
    a.post(f"{base}/papelera/borrar", json={"ids": [ids[3]]})
    assert a.get(f"{base}/ejemplos/{ids[3]}/archivo").status_code == 404
    assert a.delete(f"{base}/papelera").json() == {"borrados": 1}
    assert a.get(f"{base}/papelera").json() == []


def test_cuota(app, docente, proyecto):
    p, a = proyecto()
    docente.patch(f"/api/proyectos/{p['id']}", json={"cuota_mb": 0})
    app.state.config.cuota_proyecto_mb = 0  # nada cabe
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "x"}).json()
    r = subir(a, p["id"], c["id"], [("a.png", png())])
    assert r["anadidas"] == 0 and r["rechazadas"][0]["motivo"] == "error.cuota_superada"


def test_permisos(admin, docente, proyecto, nuevo_cliente):
    p1, a1 = proyecto(nombre="Uno")
    p2, a2 = proyecto(nombre="Dos")
    assert a1.get(f"/api/proyectos/{p2['id']}/clases").status_code == 403
    assert docente.get(f"/api/proyectos/{p2['id']}/clases").status_code == 200
    assert admin.get(f"/api/proyectos/{p2['id']}/clases").status_code == 200
    assert nuevo_cliente().get(f"/api/proyectos/{p2['id']}/clases").status_code == 401
    # Un proyecto archivado no se puede modificar.
    docente.patch(f"/api/proyectos/{p1['id']}", json={"archivado": True})
    assert docente.post(f"/api/proyectos/{p1['id']}/clases", json={"nombre": "x"}).status_code == 409


def test_zip_con_carpetas_y_seguro(proyecto):
    p, a = proyecto()
    contenido = zip_de({"frutas/fresa/1.png": png((255, 0, 0)), "frutas/fresa/2.png": png((250, 0, 0)),
                        "frutas/pera/1.png": png((0, 255, 0)), "frutas/../../malo.png": png((1, 1, 1)),
                        "__MACOSX/frutas/._1.png": b"x", "frutas/leeme.doc": b"x"})
    r = a.post(f"/api/proyectos/{p['id']}/importar", files={"archivo": ("frutas.zip", contenido)}).json()
    assert r["anadidas"] == 3 and sorted(r["clases_creadas"]) == ["fresa", "pera"]
    assert [x["motivo"] for x in r["rechazadas"]] == ["error.tipo_de_archivo"]
    assert a.post(f"/api/proyectos/{p['id']}/importar", files={"archivo": ("x.zip", b"no")}).status_code == 422


def test_exportar_e_importar_como_proyecto_nuevo(app, docente, proyecto):
    p, a = proyecto("texto", "Original")
    docente.put(f"/api/proyectos/{p['id']}/instrucciones", json={"texto": "# Hola"})
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "saludo"}).json()
    a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "vacía"})
    a.post(f"/api/proyectos/{p['id']}/clases/{c['id']}/frases", json={"texto": "hola\nbuenas"})
    r = a.get(f"/api/proyectos/{p['id']}/exportar")
    assert r.headers["content-type"] == "application/zip"
    z = zipfile.ZipFile(io.BytesIO(r.content))
    cabecera = json.loads(z.read("proyecto.json"))
    assert cabecera["tipo"] == "texto" and [x["nombre"] for x in cabecera["clases"]] == ["saludo", "vacía"]

    g = proyecto.grupo
    r = docente.post(f"/api/grupos/{g['id']}/proyectos/importar", data={"nombre": "Copia", "clave": "claveabcd"},
                     files={"archivo": ("original.zip", r.content)})
    assert r.status_code == 201, r.text
    nuevo = r.json()
    assert nuevo["anadidas"] == 2 and nuevo["proyecto"]["tipo"] == "texto" and nuevo["proyecto"]["tiene_instrucciones"]
    clases = docente.get(f"/api/proyectos/{nuevo['proyecto']['id']}/clases").json()["clases"]
    assert {c["nombre"]: c["num_ejemplos"] for c in clases} == {"saludo": 2, "vacía": 0}


def test_borrar_proyecto_borra_clases_y_archivos(app, docente, proyecto):
    p, a = proyecto()
    c = a.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": "x"}).json()
    subir(a, p["id"], c["id"], [("a.png", png())])
    docente.patch(f"/api/proyectos/{p['id']}", json={"archivado": True})
    assert docente.delete(f"/api/proyectos/{p['id']}").status_code == 204
    assert not carpeta_proyecto(app.state.config.datos, p["id"]).exists()
