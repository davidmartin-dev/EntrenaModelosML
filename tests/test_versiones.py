"""Aviso de versión nueva: qué se compara, cuándo se consulta GitHub y qué ve quien va a entrar."""

import json
import os
from datetime import timedelta

import pytest

from entrenamodelosml import versiones
from entrenamodelosml.config import cargar
from entrenamodelosml.modelos import ahora


def test_orden_de_las_versiones():
    orden = ["1.0.0", "v2.0.0-beta.1", "2.0.0", "V2.0.1", "v2.1.0rc1", "v2.1.0", "2.1.1", "2.10.0"]
    assert [versiones.numeros(v)[:3] for v in orden] == sorted(versiones.numeros(v)[:3] for v in orden)
    assert versiones.numeros("2.1.0rc1") < versiones.numeros("2.1.0") == versiones.numeros("V2.1")
    for mala in ("", "ultima", "v2", "2.1.0/../x", '2.1.0"><script>'):
        assert versiones.numeros(mala) is None


@pytest.mark.parametrize("etiqueta, avisa", [("v2.2.0", True), ("v2.1.0", False), ("V2.0.1", False), ("v2.2.0rc1", True), ("nada", False)])
def test_aviso_en_el_estado(app, nuevo_cliente, monkeypatch, etiqueta, avisa):
    monkeypatch.setattr(versiones, "__version__", "2.1.0")
    cfg, c = app.state.config, nuevo_cliente()
    assert c.get("/api/estado").json()["version_nueva"] is None   # todavía no se ha consultado
    (cfg.datos / versiones.ARCHIVO).write_text(json.dumps({"etiqueta": etiqueta}))
    nueva = c.get("/api/estado").json()["version_nueva"]
    assert (nueva is not None) == avisa
    if avisa:
        assert nueva == {"version": etiqueta[1:], "url": f"https://github.com/{versiones.REPOSITORIO}/releases/tag/{etiqueta}"}
    cfg.avisar_versiones = False
    assert c.get("/api/estado").json()["version_nueva"] is None
    (cfg.datos / versiones.ARCHIVO).write_text("[")   # un archivo estropeado no impide entrar
    cfg.avisar_versiones = True
    assert c.get("/api/estado").json()["version_nueva"] is None


def test_se_consulta_una_vez_al_dia(app, monkeypatch):
    cfg, veces = app.state.config, []
    monkeypatch.setattr(versiones, "consultar", lambda: veces.append(1) or "v9.0.0")
    momento, estado = ahora(), {}
    for horas, total in ((0, 1), (1, 1), (23, 1), (25, 2)):
        versiones.revisar(cfg, estado, momento + timedelta(hours=horas))
        assert len(veces) == total
    versiones.revisar(cfg, {}, momento)   # al reiniciar vale lo guardado hace menos de un día
    assert len(veces) == 2
    os.utime(cfg.datos / versiones.ARCHIVO, (0, 0))
    versiones.revisar(cfg, {}, momento)
    assert len(veces) == 3
    cfg.avisar_versiones = False
    versiones.revisar(cfg, {}, momento + timedelta(days=9))
    assert len(veces) == 3


def test_sin_internet_se_reintenta_mas_tarde(app, monkeypatch):
    cfg, veces = app.state.config, []

    def falla():
        veces.append(1)
        raise OSError("sin red")
    monkeypatch.setattr(versiones, "consultar", falla)
    momento, estado = ahora(), {}
    for minutos, total in ((0, 1), (30, 1), (61, 2)):
        versiones.revisar(cfg, estado, momento + timedelta(minutes=minutos))
        assert len(veces) == total
    assert not (cfg.datos / versiones.ARCHIVO).exists()


def test_se_desactiva_en_config(tmp_path):
    f = tmp_path / "config.toml"
    f.write_text("[general]\navisar_versiones = false\n")
    assert cargar(f).avisar_versiones is False
    f.write_text("")
    assert cargar(f).avisar_versiones is True
