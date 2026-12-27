"""Aplicación FastAPI."""

from __future__ import annotations

import logging
import logging.handlers
import mimetypes
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import __version__, auditoria
from .config import Config, cargar
from .db import actualizar_esquema, crear_motor, fabrica_sesiones
from .dependencias import ip_cliente
from .errores import ErrorApi
from .rutas import (admin, administracion, alumnado, auditoria as ruta_auditoria, centros, clases, descargas, entrenamiento, graficos, grupos, panel,
                    pruebas, sesion)

RAIZ = Path(__file__).resolve().parent.parent

# En Windows, mimetypes lee el registro y a veces asocia .js a text/plain: el navegador no carga
# entonces los módulos ES y la página sale en blanco. Se fijan los tipos que sirve la web.
for _tipo, _extension in (("text/javascript", ".js"), ("text/javascript", ".mjs"), ("text/css", ".css"),
                          ("application/json", ".json"), ("text/markdown", ".md"), ("image/svg+xml", ".svg"),
                          ("application/wasm", ".wasm")):
    mimetypes.add_type(_tipo, _extension)
METODOS_SEGUROS = {"GET", "HEAD", "OPTIONS"}
CABECERA_CSRF = "x-entrenamodelosml"


def configurar_registro(cfg: Config) -> None:
    cfg.carpeta_registros.mkdir(parents=True, exist_ok=True)
    raiz = logging.getLogger("entrenamodelosml")
    if raiz.handlers:
        return
    raiz.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    archivo = logging.handlers.RotatingFileHandler(cfg.carpeta_registros / "entrenamodelosml.log",
                                                   maxBytes=5_000_000, backupCount=5, encoding="utf-8")
    archivo.setFormatter(formato)
    consola = logging.StreamHandler()
    consola.setFormatter(formato)
    raiz.addHandler(archivo)
    raiz.addHandler(consola)


def crear_app(cfg: Config | None = None, migrar: bool = True, tareas_periodicas: bool = False) -> FastAPI:
    cfg = cfg or cargar()
    cfg.datos.mkdir(parents=True, exist_ok=True)
    configurar_registro(cfg)
    if migrar:
        actualizar_esquema(cfg.url_bd)
    @asynccontextmanager
    async def ciclo(app: FastAPI):
        periodicas = None
        if tareas_periodicas:
            from .periodicas import arrancar
            periodicas = arrancar(cfg, app.state.fabrica, app.state.motor)
        yield
        if periodicas is not None:
            periodicas.set()
        # Al parar el servidor se cierra el proceso de las pruebas (si se llegó a arrancar).
        if getattr(app.state, "predictor", None) is not None:
            app.state.predictor.cerrar()

    app = FastAPI(title="EntrenaModelosML", version=__version__, docs_url="/api/docs", openapi_url="/api/openapi.json",
                  lifespan=ciclo)
    app.state.config = cfg
    app.state.predictor = None
    app.state.motor = crear_motor(cfg.url_bd)
    app.state.fabrica = fabrica_sesiones(app.state.motor)
    if migrar:
        from .modulos import sincronizar
        with app.state.fabrica() as s:
            sincronizar(s, cfg.datos)
            s.commit()
    # Los ajustes guardados desde el panel mandan sobre config.toml.
    from .ajustes import aplicar
    try:
        with app.state.fabrica() as s:
            aplicar(cfg, s)
    except Exception:  # sin esquema todavía (pruebas con migrar=False)
        pass

    @app.middleware("http")
    async def proteccion_csrf(request: Request, siguiente):
        # Las peticiones que modifican datos deben llevar una cabecera propia, que un
        # formulario de otra web no puede añadir. Junto con SameSite=Lax evita CSRF.
        if (request.method not in METODOS_SEGUROS and request.url.path.startswith("/api/")
                and request.headers.get(CABECERA_CSRF) != "1"):
            return JSONResponse({"detail": {"error": "error.csrf"}}, status_code=403)
        respuesta = await siguiente(request)
        respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")
        respuesta.headers.setdefault("Referrer-Policy", "same-origin")
        return respuesta

    @app.middleware("http")
    async def auditar(request: Request, siguiente):
        # Se añade después que la protección CSRF, así que la envuelve. Las rutas completan `datos`.
        datos = auditoria.empezar()
        estado = 500
        try:
            respuesta = await siguiente(request)
            estado = respuesta.status_code
            return respuesta
        finally:
            ruta = getattr(request.scope.get("route"), "path", None)
            if estado == 500:
                datos.setdefault("error", "error.inesperado")
            auditoria.registrar_peticion(cfg.carpeta_registros, request.method, ruta, estado, ip_cliente(request), datos)

    @app.exception_handler(ErrorApi)
    async def error_api(request: Request, e: ErrorApi):
        auditoria.anotar(error=e.detail["error"], error_datos={
            k: v[:200] if isinstance(v, str) else v for k, v in e.detail.items()
            if k != "error" and isinstance(v, (str, int, float))})
        return await http_exception_handler(request, e)

    @app.exception_handler(RequestValidationError)
    async def error_validacion(request: Request, e: RequestValidationError):
        campo = str((e.errors() or [{}])[0].get("loc", ("",))[-1])
        auditoria.anotar(error="error.datos_no_validos", error_datos={"campo": campo[:80]})
        return await request_validation_exception_handler(request, e)

    for r in (sesion.router, admin.router, grupos.router, alumnado.router, panel.router, clases.router,
              entrenamiento.router, pruebas.router, descargas.router, graficos.router, administracion.router, centros.router,
              ruta_auditoria.router):
        app.include_router(r)

    # En la instalación clásica Apache sirve estas carpetas directamente;
    # aquí se montan para desarrollo y para la imagen Docker.
    app.mount("/locales", StaticFiles(directory=RAIZ / "locales"), name="locales")
    app.mount("/", StaticFiles(directory=RAIZ / "web", html=True), name="web")
    return app
