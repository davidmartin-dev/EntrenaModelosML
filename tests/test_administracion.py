"""Panel de administración (fase 7): módulos desde .zip, ajustes y perfil, estado del servidor,
caducidad, copias de seguridad, migración de base de datos y tareas periódicas."""

import io
import json
import time
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import func, select, text, update

from entrenamodelosml import cola, copias, exportadores, paquetes, periodicas
from entrenamodelosml.config import Config
from entrenamodelosml.db import actualizar_esquema, crear_motor, fabrica_sesiones
from entrenamodelosml.modelos import Base, Proyecto, ahora

EJEMPLO = Path(__file__).parent.parent / "ejemplos" / "modulos" / "texto_centroide"
FRASES = {
    "saludos": "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola\nbuenas noches",
    "despedidas": "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao adiós\nhasta pronto",
}


def _zip(carpeta: Path = EJEMPLO, prefijo: str | None = None, extra: dict | None = None,
         cambiar: dict | None = None) -> bytes:
    prefijo = carpeta.name if prefijo is None else prefijo
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                nombre = f.relative_to(carpeta).as_posix()
                contenido = f.read_bytes()
                for viejo, nuevo in (cambiar or {}).get(nombre, {}).items():
                    contenido = contenido.replace(viejo.encode(), nuevo.encode())
                z.writestr(f"{prefijo}/{nombre}" if prefijo else nombre, contenido)
        for nombre, contenido in (extra or {}).items():
            z.writestr(nombre, contenido)
    return b.getvalue()


def _subir(admin, contenido: bytes, reemplazar=False):
    return admin.post("/api/admin/paquetes", files={"archivo": ("paquete.zip", contenido, "application/zip")},
                      data={"reemplazar": "true" if reemplazar else "false"})


def _modulo(admin, id_):
    return next((m for m in admin.get("/api/admin/modulos").json()["modulos"] if m["id"] == id_), None)


@pytest.fixture
def proyecto(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "Grupo"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Frases", "clave": "clave1234", "tipo": "texto"}).json()
    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": "Frases", "clave": "clave1234"}).status_code == 200
    for nombre, texto in FRASES.items():
        c = alumno.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": nombre}).json()
        alumno.post(f"/api/proyectos/{p['id']}/clases/{c['id']}/frases", json={"texto": texto})
    return p, alumno


# --- Módulos desde .zip --------------------------------------------------------------------------

def test_instalar_modulo_desde_zip_se_prueba_y_se_deshabilita(app, admin, proyecto):
    p, alumno = proyecto
    r = _subir(admin, _zip())
    assert r.status_code == 201, r.text
    info = r.json()
    assert info["tipo"] == "algoritmo" and info["id"] == "texto_centroide" and info["trabajo_prueba"]
    m = _modulo(admin, "texto_centroide")
    assert not m["habilitado"] and m["prueba"] == "probando" and not m["integrado"]
    # Hasta pasar la prueba no se puede elegir.
    ids = [a["id"] for a in alumno.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]]
    assert "texto_centroide" not in ids
    assert cola.procesar_pendientes(app.state.config) == 1
    m = _modulo(admin, "texto_centroide")
    assert m["prueba"] == "correcto" and m["habilitado"], m["prueba_mensaje"]
    ids = [a["id"] for a in alumno.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]]
    assert "texto_centroide" in ids
    # Se entrena y predice con él.
    t = alumno.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "texto_centroide", "parametros": {}})
    assert t.status_code == 201
    cola.procesar_pendientes(app.state.config)
    assert alumno.get(f"/api/trabajos/{t.json()['id']}").json()["estado"] == "terminado"
    # El administrador lo deshabilita: deja de ofrecerse.
    assert admin.patch("/api/admin/modulos/texto_centroide", json={"habilitado": False}).status_code == 200
    ids = [a["id"] for a in alumno.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]]
    assert "texto_centroide" not in ids
    # Y lo elimina: el modelo entrenado se conserva.
    assert admin.get("/api/admin/modulos/texto_centroide/uso").json()["modelos"] == 1
    assert admin.delete("/api/admin/modulos/texto_centroide").status_code == 204
    assert _modulo(admin, "texto_centroide") is None
    assert not (Path(app.state.config.datos) / "modulos" / "texto_centroide").exists()
    assert len(alumno.get(f"/api/proyectos/{p['id']}/modelos").json()) == 1


def test_zip_en_la_raiz_y_reemplazar(app, admin):
    assert _subir(admin, _zip(prefijo="")).status_code == 201
    r = _subir(admin, _zip())
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.paquete_ya_instalado"
    r = _subir(admin, _zip(cambiar={"manifest.toml": {'version = "1.0.0"': 'version = "1.1.0"'}}), reemplazar=True)
    assert r.status_code == 201 and r.json()["reemplazado"] and r.json()["version"] == "1.1.0"
    m = _modulo(admin, "texto_centroide")
    assert m["version"] == "1.1.0" and not m["habilitado"]


@pytest.mark.parametrize("contenido, error", [
    (b"esto no es un zip", "error.paquete_no_valido"),
    (_zip(extra={"../fuera.txt": "x"}), "error.paquete_no_valido"),
    (_zip(extra={"/absoluta.txt": "x"}), "error.paquete_no_valido"),
    (_zip(cambiar={"manifest.toml": {'id = "texto_centroide"': 'id = "texto_naive_bayes"'}}), "error.paquete_id_integrado"),
    (_zip(cambiar={"manifest.toml": {'tipos = ["texto"]': 'tipos = ["video"]'}}), "error.paquete_manifiesto"),
    (_zip(cambiar={"manifest.toml": {'id = "texto_centroide"': 'id = "Mal Id"'}}), "error.paquete_no_valido"),
])
def test_paquetes_no_validos(app, admin, contenido, error):
    r = _subir(admin, contenido)
    assert r.status_code == 422 and r.json()["detail"]["error"] == error, r.text
    assert not (Path(app.state.config.datos) / "modulos" / "texto_centroide").exists()


def test_zip_sin_modulo_ni_exportador(app, admin, tmp_path):
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "manifest.toml").write_text('id = "x"\n')
    r = _subir(admin, _zip(tmp_path / "x"))
    assert r.status_code == 422 and "modulo.py" in r.json()["detail"]["motivo"]


def test_no_se_borran_los_integrados_y_solo_el_admin(app, admin, docente):
    r = admin.delete("/api/admin/modulos/texto_naive_bayes")
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.paquete_integrado"
    assert admin.delete("/api/admin/exportadores/python").status_code == 409
    assert _subir(docente, _zip()).status_code == 403
    assert docente.get("/api/admin/estado").status_code == 403
    assert docente.patch("/api/admin/ajustes", json={"max_epocas": 5}).status_code == 403


def test_modulo_con_dependencias_que_faltan_no_se_prueba(app, admin):
    r = _subir(admin, _zip(cambiar={"manifest.toml": {'dependencias = ["numpy"]': 'dependencias = ["paquete_que_no_existe_emml"]'}}))
    assert r.status_code == 201
    assert r.json()["dependencias_que_faltan"] == ["paquete_que_no_existe_emml"] and r.json()["trabajo_prueba"] is None
    m = _modulo(admin, "texto_centroide")
    assert m["prueba"] == "fallido" and not m["habilitado"]
    d = admin.get("/api/admin/modulos/texto_centroide/dependencias").json()
    assert d["paquetes"] == ["paquete_que_no_existe_emml"] and d["faltan"] == ["paquete_que_no_existe_emml"]


def test_paquetes_pip_validados():
    assert paquetes.paquetes_pip({"dependencias": ["numpy", "scikit-learn>=1.3", "tensorflow[and-cuda]==2.17"]})
    for malo in ["--index-url=http://x", "numpy; rm -rf /", "-r requisitos.txt", "git+https://x"]:
        with pytest.raises(paquetes.ErrorPaquete):
            paquetes.paquetes_pip({"dependencias": [malo]})


# --- Exportadores ----------------------------------------------------------------------------------

def test_deshabilitar_exportador_y_exportador_desde_zip(app, admin):
    cfg = app.state.config
    assert "python" in exportadores.por_destino(cfg.datos, cfg.exportadores_deshabilitados)
    r = admin.patch("/api/admin/exportadores/python", json={"habilitado": False})
    assert r.status_code == 200 and not r.json()["habilitado"]
    assert "python" not in exportadores.por_destino(cfg.datos, cfg.exportadores_deshabilitados)
    lista = admin.get("/api/admin/exportadores").json()["exportadores"]
    assert next(x for x in lista if x["id"] == "python")["atiende"] == []
    # Un exportador instalado con otro id atiende el destino que ha quedado libre.
    origen = exportadores.CARPETA_INTEGRADOS / "python"
    r = _subir(admin, _zip(origen, prefijo="python_copia",
                           cambiar={"manifest.toml": {'id = "python"': 'id = "python_copia"'}}))
    assert r.status_code == 201, r.text
    assert r.json()["tipo"] == "exportador"
    assert exportadores.por_destino(cfg.datos, cfg.exportadores_deshabilitados)["python"][0]["id"] == "python_copia"
    assert admin.delete("/api/admin/exportadores/python_copia").status_code == 204
    assert admin.patch("/api/admin/exportadores/python", json={"habilitado": True}).json()["habilitado"]


def test_ejemplos_instalables_de_la_guia(app, admin, proyecto, tmp_path):
    """Las guías crear-algoritmo.md y crear-exportador.md: el módulo de ejemplo se descarga con
    el exportador de ejemplo y el programa descargado reconoce igual que el servidor."""
    import subprocess
    import sys
    p, alumno = proyecto
    assert _subir(admin, _zip()).status_code == 201
    cola.procesar_pendientes(app.state.config)
    assert _modulo(admin, "texto_centroide")["prueba"] == "correcto"
    ejemplo_exp = Path(__file__).parent.parent / "ejemplos" / "exportadores" / "python_ligero"
    r = _subir(admin, _zip(ejemplo_exp))
    assert r.status_code == 201 and r.json()["tipo"] == "exportador", r.text
    cfg = app.state.config
    assert exportadores.por_destino(cfg.datos, cfg.exportadores_deshabilitados)["python"][0]["id"] == "python_ligero"
    t = alumno.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "texto_centroide", "parametros": {}})
    cola.procesar_pendientes(cfg)
    mid = alumno.get(f"/api/trabajos/{t.json()['id']}").json()["modelo_id"]
    base = f"/api/proyectos/{p['id']}"
    destinos = {d["destino"]: d for d in alumno.get(f"{base}/modelos/{mid}/descargas").json()["destinos"]}
    assert set(destinos) >= {"python", "html", "turbowarp"}
    r = alumno.get(f"{base}/modelos/{mid}/descargar/python", params={"opciones": "{}", "idioma": "es"})
    assert r.status_code == 200, r.text
    descarga = tmp_path / "descarga"
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        z.extractall(descarga)
    carpeta = next(descarga.iterdir())
    assert {f.name for f in carpeta.iterdir()} == {"modelo.json", "motor.py", "LEEME.md", "usar.py"}
    servidor = alumno.post(f"{base}/probar", data={"modelos": str(mid), "texto": "hasta luego"}).json()
    clase_servidor = servidor["resultados"][0]["predicciones"][0]["clase"]
    salida = subprocess.run([sys.executable, "usar.py", "hasta luego"], cwd=carpeta, capture_output=True,
                            text=True, check=True).stdout
    assert salida.startswith("Clase: despedidas") and clase_servidor == 1, (salida, servidor)

# --- Ajustes, perfil y estado -----------------------------------------------------------------------

def test_ajustes_y_limite_de_epocas(app, admin, proyecto, nuevo_cliente):
    p, alumno = proyecto
    a = admin.get("/api/admin/ajustes").json()
    assert set(a["perfiles"]) == {"pequeno", "medio", "grande"} and a["recomendacion"]["trabajadores"] >= 1
    assert admin.patch("/api/admin/ajustes", json={"max_epocas": -1}).status_code == 422
    assert admin.patch("/api/admin/ajustes", json={"no_existe": 1}).status_code == 422
    assert admin.patch("/api/admin/ajustes", json={"perfil": "enorme"}).status_code == 422
    r = admin.patch("/api/admin/ajustes", json={"perfil": "pequeno", "max_epocas": 7, "trabajadores": 3})
    assert r.status_code == 200 and r.json()["reiniciar"] == ["trabajadores"]
    assert app.state.config.max_epocas == 7
    # demo_lineal tiene el parámetro de épocas: su máximo baja a 7.
    admin.patch("/api/admin/modulos/demo_lineal", json={"habilitado": True})
    algs = alumno.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]
    epocas = next(q for q in next(x for x in algs if x["id"] == "demo_lineal")["parametros"] if q["nombre"] == "epocas")
    assert epocas["max"] == 7 and epocas["defecto"] == 7
    r = alumno.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal", "parametros": {"epocas": 50}})
    assert r.status_code == 422
    # Los ajustes guardados mandan sobre config.toml al arrancar otra vez.
    from entrenamodelosml.principal import crear_app
    cfg2 = Config(datos=app.state.config.datos, bd_url=app.state.config.bd_url, bd_prefijo=app.state.config.bd_prefijo,
                  cookie_segura=False)
    otra = crear_app(cfg2)
    assert cfg2.max_epocas == 7 and cfg2.trabajadores == 3 and cfg2.perfil == "pequeno"
    otra.state.motor.dispose()


def test_estado_del_servidor_con_latido(app, admin):
    from entrenamodelosml import sistema
    with app.state.fabrica() as s:
        sistema.latir(s, "prueba-1", "trabajador", {"trabajo": None})
        s.commit()
    e = admin.get("/api/admin/estado").json()
    assert e["trabajadores_vivos"] == 1 and e["trabajadores"][0]["nombre"] == "prueba-1"
    assert e["memoria"]["total"] > 0 and e["disco"]["total"] > 0 and e["base_datos"]["motor"]
    assert set(e["cola"]) == {"en_cola", "pausados", "en_marcha"}
    with app.state.fabrica() as s:
        sistema.despedir(s, "prueba-1")
        s.commit()
    assert admin.get("/api/admin/estado").json()["trabajadores_vivos"] == 0


# --- Caducidad -------------------------------------------------------------------------------------

def test_caducidad_archiva_y_borra(app, admin, proyecto):
    p, _ = proyecto
    datos = Path(app.state.config.datos) / "proyectos" / str(p["id"])
    assert admin.get("/api/admin/caducidad?archivar_dias=30").json() == {"archivar": [], "borrar": []}
    with app.state.fabrica() as s:
        s.execute(update(Proyecto).where(Proyecto.id == p["id"]).values(ultimo_acceso=ahora() - timedelta(days=40)))
        s.commit()
    vista = admin.get("/api/admin/caducidad?archivar_dias=30").json()
    assert [x["nombre"] for x in vista["archivar"]] == ["Frases"]
    # Desactivada (0) no hace nada.
    assert admin.post("/api/admin/caducidad/aplicar").json() == {"archivados": [], "borrados": []}
    admin.patch("/api/admin/ajustes", json={"caducidad_archivar_dias": 30, "caducidad_borrar_dias": 60})
    assert admin.post("/api/admin/caducidad/aplicar").json()["archivados"] == ["Frases"]
    with app.state.fabrica() as s:
        assert s.get(Proyecto, p["id"]).archivado
        s.execute(update(Proyecto).where(Proyecto.id == p["id"]).values(archivado_el=ahora() - timedelta(days=61)))
        s.commit()
    assert admin.post("/api/admin/caducidad/aplicar").json()["borrados"] == ["Frases"]
    with app.state.fabrica() as s:
        assert s.get(Proyecto, p["id"]) is None
    assert not datos.exists()


def test_archivar_a_mano_guarda_la_fecha(app, docente, proyecto):
    p, _ = proyecto
    assert docente.patch(f"/api/proyectos/{p['id']}", json={"archivado": True}).status_code == 200
    with app.state.fabrica() as s:
        assert s.get(Proyecto, p["id"]).archivado_el is not None


# --- Copias de seguridad y migración ---------------------------------------------------------------

def _contar(url):
    motor = crear_motor(url)
    try:
        with motor.connect() as c:
            return {t.name: c.execute(select(func.count()).select_from(t)).scalar() for t in Base.metadata.sorted_tables}
    finally:
        motor.dispose()


def test_copia_y_restauracion(app, admin, proyecto, tmp_path_factory):
    cfg = app.state.config
    ruta = copias.crear(cfg, app.state.motor)
    info = copias.leer_info(ruta)
    assert info["revision"] and info["filas"]["proyectos"] == 1 and info["archivos"] > 0
    with zipfile.ZipFile(ruta) as z:
        nombres = z.namelist()
    assert any(n.startswith("datos/proyectos/") for n in nombres) and "bd/usuarios.jsonl" in nombres
    assert not any("/cache/" in n for n in nombres)
    # Se restaura en una instalación nueva y vacía.
    destino = tmp_path_factory.mktemp("restaurada")
    cfg2 = Config(datos=destino)
    r = copias.restaurar(cfg2, ruta)
    assert _contar(cfg2.url_bd) == _contar(cfg.url_bd)
    assert r["archivos"] == info["archivos"]
    for n in nombres:
        if n.startswith("datos/"):
            assert (destino / n.removeprefix("datos/")).read_bytes() == (Path(cfg.datos) / n.removeprefix("datos/")).read_bytes()
    # Sobre una base de datos con datos solo con forzar.
    with pytest.raises(copias.ErrorCopia):
        copias.restaurar(cfg2, ruta)
    copias.restaurar(cfg2, ruta, forzar=True)
    assert _contar(cfg2.url_bd) == _contar(cfg.url_bd)


def test_copia_de_la_1_0_se_restaura_en_la_2_0(app, admin, proyecto, tmp_path_factory):
    """Una copia de antes de los centros (sin centros.jsonl ni centro_id) va al «Centro por defecto»."""
    cfg = app.state.config
    ruta = copias.crear(cfg, app.state.motor)
    vieja = tmp_path_factory.mktemp("copia10") / "copia-1.0.zip"
    with zipfile.ZipFile(ruta) as z, zipfile.ZipFile(vieja, "w") as nueva:
        for n in z.namelist():
            if n == "bd/centros.jsonl":
                continue
            datos = z.read(n)
            if n in ("bd/usuarios.jsonl", "bd/grupos.jsonl", "bd/proyectos.jsonl"):
                filas = [json.loads(linea) for linea in datos.decode().splitlines() if linea.strip()]
                datos = "".join(json.dumps({k: v for k, v in f.items() if k != "centro_id"}) + "\n" for f in filas).encode()
            nueva.writestr(n, datos)
    cfg2 = Config(datos=tmp_path_factory.mktemp("restaurada10"))
    r = copias.restaurar(cfg2, vieja)
    assert r["filas"]["centros"] == 1 and r["filas"]["proyectos"] == 1
    motor = crear_motor(cfg2.url_bd)
    try:
        with motor.connect() as c:
            assert c.execute(text("SELECT nombre FROM centros")).scalars().all() == ["Centro por defecto"]
            for tabla in ("usuarios", "grupos", "proyectos"):
                assert set(c.execute(text(f"SELECT centro_id FROM {tabla}")).scalars()) == {1}, tabla
    finally:
        motor.dispose()


def test_copias_desde_el_panel(app, admin):
    r = admin.post("/api/admin/copias")
    assert r.status_code == 202
    tarea = r.json()["tarea"]
    for _ in range(100):
        t = admin.get(f"/api/admin/tareas/{tarea}").json()
        if t["estado"] != "en_curso":
            break
        time.sleep(0.1)
    assert t["estado"] == "correcto", t["error"]
    nombre = t["resultado"]["nombre"]
    lista = admin.get("/api/admin/copias").json()["copias"]
    assert [c["nombre"] for c in lista] == [nombre]
    d = admin.get(f"/api/admin/copias/{nombre}")
    assert d.status_code == 200 and zipfile.ZipFile(io.BytesIO(d.content)).read("copia.json")
    assert admin.get("/api/admin/copias/..%2Fentrenamodelosml.sqlite").status_code == 404
    assert admin.delete(f"/api/admin/copias/{nombre}").status_code == 204
    assert admin.get("/api/admin/copias").json()["copias"] == []


def test_podar_copias(app, tmp_path):
    cfg = Config(datos=tmp_path / "d")
    cfg.datos.mkdir()
    actualizar_esquema(cfg.url_bd)
    for i in range(4):
        copias.crear(cfg, nombre=f"copia-2026010{i}-000000.zip")
    assert copias.podar(cfg, 2) == ["copia-20260101-000000.zip", "copia-20260100-000000.zip"]
    assert [c["nombre"] for c in copias.listar(cfg)] == ["copia-20260103-000000.zip", "copia-20260102-000000.zip"]


def test_migrar_base_de_datos(app, admin, proyecto, tmp_path):
    origen = app.state.config.url_bd
    destino = f"sqlite:///{tmp_path / 'destino.sqlite'}"
    r = copias.migrar(origen, destino)
    assert r["total"] == sum(_contar(origen).values())
    assert _contar(destino) == _contar(origen)
    # El destino ya no está vacío: no se migra dos veces.
    with pytest.raises(copias.ErrorCopia):
        copias.migrar(origen, destino)
    # Con la base de datos nueva todo sigue funcionando (sesión de administrador incluida).
    with fabrica_sesiones(crear_motor(destino))() as s:
        assert s.scalar(select(Proyecto.nombre)) == "Frases"


def test_migrar_desde_el_panel_valida_y_no_enseña_la_clave(app, admin):
    r = admin.post("/api/admin/bd/probar", json={"servidor": "127.0.0.1", "puerto": 1, "base": "x",
                                                 "usuario": "u", "clave": "secreto-xyz"})
    assert r.status_code == 422 and "secreto-xyz" not in r.text
    assert admin.post("/api/admin/bd/probar", json={"servidor": "a b", "base": "x", "usuario": "u"}).status_code == 422
    assert copias.url_mysql("localhost", 3306, "emml", "u", "c@:/").startswith("mysql+pymysql://u:c%40%3A%2F@localhost:3306/emml")


# --- Tareas periódicas -----------------------------------------------------------------------------

def test_toca_copia_diaria():
    cfg = Config(copias_diarias=True, copias_hora=3)
    hoy = datetime(2026, 12, 22, 4, 0)
    assert periodicas.toca_copia(cfg, hoy, None)
    assert not periodicas.toca_copia(cfg, hoy.replace(hour=2), None)
    assert not periodicas.toca_copia(cfg, hoy, hoy.replace(hour=3, minute=5))
    assert periodicas.toca_copia(cfg, hoy, hoy - timedelta(days=1))
    assert not periodicas.toca_copia(Config(copias_diarias=False), hoy, None)


def test_vuelta_periodica_aplica_caducidad_y_copia(app, admin, proyecto):
    cfg = app.state.config
    p, _ = proyecto
    admin.patch("/api/admin/ajustes", json={"caducidad_archivar_dias": 1, "copias_diarias": True, "copias_hora": 0})
    with app.state.fabrica() as s:
        s.execute(update(Proyecto).where(Proyecto.id == p["id"]).values(ultimo_acceso=ahora() - timedelta(days=3)))
        s.commit()
    periodicas.vuelta(cfg, app.state.fabrica, app.state.motor, {})
    with app.state.fabrica() as s:
        assert s.get(Proyecto, p["id"]).archivado
    assert len(copias.listar(cfg)) == 1
    periodicas.vuelta(cfg, app.state.fabrica, app.state.motor, {})
    assert len(copias.listar(cfg)) == 1  # una al día
