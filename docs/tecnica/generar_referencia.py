"""Genera la referencia técnica a partir del código, para que no se quede vieja:

  docs/tecnica/openapi.json     especificación OpenAPI de la API (la misma que /api/openapi.json)
  docs/tecnica/api.md           índice de rutas agrupadas por etiqueta
  docs/tecnica/modelo-datos.md  tablas, columnas y relaciones de la base de datos

Uso: python docs/tecnica/generar_referencia.py
"""

from __future__ import annotations

import inspect
import json
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent.parent))

from entrenamodelosml import modelos  # noqa: E402
from entrenamodelosml.config import Config  # noqa: E402
from entrenamodelosml.principal import crear_app  # noqa: E402

AVISO = "<!-- Generado por docs/tecnica/generar_referencia.py: no lo edites a mano. -->\n\n"


def api() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        app = crear_app(Config(datos=Path(tmp)), migrar=False)
        esquema = app.openapi()
    (AQUI / "openapi.json").write_text(json.dumps(esquema, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    por_etiqueta: dict[str, list] = {}
    for ruta, metodos in esquema["paths"].items():
        for metodo, op in metodos.items():
            etiqueta = (op.get("tags") or ["otros"])[0]
            resumen = op.get("summary", "")
            # Primer párrafo de la documentación de la función o, si no tiene, el resumen de FastAPI.
            parrafo = " ".join((op.get("description") or "").strip().split("\n\n")[0].split())
            por_etiqueta.setdefault(etiqueta, []).append((ruta, metodo.upper(), parrafo or resumen))
    lineas = [AVISO, f"# API de EntrenaModelosML {esquema['info']['version']}\n\n",
              "La especificación completa está en [openapi.json](openapi.json). Con el servidor en marcha se puede ",
              "explorar y probar en `/api/docs`.\n\n",
              "Todas las peticiones que cambian algo (POST, PUT, PATCH, DELETE) necesitan la cabecera ",
              "`X-EntrenaModelosML: 1` y la cookie de sesión. Los errores se devuelven como ",
              "`{\"detail\": {\"error\": \"error.clave\"}}`, con la clave traducible en `locales/`.\n\n"]
    for etiqueta in sorted(por_etiqueta):
        lineas.append(f"## {etiqueta.capitalize()}\n\n| Método | Ruta | Qué hace |\n| --- | --- | --- |\n")
        for ruta, metodo, texto in sorted(por_etiqueta[etiqueta]):
            lineas.append(f"| {metodo} | `{ruta}` | {texto.replace('|', '\\|')} |\n")
        lineas.append("\n")
    (AQUI / "api.md").write_text("".join(lineas), encoding="utf-8")


def modelo_datos() -> None:
    lineas = [AVISO, "# Modelo de datos\n\n",
              "Tablas de la base de datos (SQLAlchemy 2, `entrenamodelosml/modelos.py`). Funcionan igual en SQLite y ",
              "en MySQL/MariaDB; el esquema se crea y actualiza con Alembic (`entrenamodelosml bd-actualizar`). ",
              "Los archivos (ejemplos, modelos, cachés) no van en la base de datos sino en la carpeta de datos: ",
              "ver [arquitectura.md](arquitectura.md#archivos).\n\n",
              "Si hay `prefijo` en `[base_datos]`, va delante de todos estos nombres (ADR 0017).\n\n", "```mermaid\nerDiagram\n"]
    tablas = [c for _, c in inspect.getmembers(modelos, inspect.isclass)
              if issubclass(c, modelos.Base) and c is not modelos.Base and hasattr(c, "__table__")]
    tablas.sort(key=lambda c: c.__table__.name)
    for c in tablas:
        for col in c.__table__.columns:
            for fk in col.foreign_keys:
                lineas.append(f"    {fk.column.table.name} ||--o{{ {c.__table__.name} : \"{col.name}\"\n")
    lineas.append("```\n\n")
    for c in tablas:
        t = c.__table__
        doc = inspect.getdoc(c) or ""
        lineas.append(f"## `{t.name}` ({c.__name__})\n\n")
        if doc:
            lineas.append(doc + "\n\n")
        lineas.append("| Columna | Tipo | Nulo | Notas |\n| --- | --- | --- | --- |\n")
        for col in t.columns:
            notas = []
            if col.primary_key:
                notas.append("clave primaria")
            for fk in col.foreign_keys:
                notas.append(f"→ `{fk.target_fullname}`" + (f" ({fk.ondelete})" if fk.ondelete else ""))
            if col.unique:
                notas.append("única")
            if col.index:
                notas.append("índice")
            lineas.append(f"| `{col.name}` | {col.type} | {'sí' if col.nullable else 'no'} | {', '.join(notas)} |\n")
        lineas.append("\n")
    (AQUI / "modelo-datos.md").write_text("".join(lineas), encoding="utf-8")


if __name__ == "__main__":
    api()
    modelo_datos()
    print("Referencia generada en", AQUI)
