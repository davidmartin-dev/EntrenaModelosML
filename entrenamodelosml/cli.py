"""Órdenes de administración: `entrenamodelosml <orden>`.

  bd-actualizar          aplica las migraciones pendientes
  crear-admin USUARIO    crea un administrador (pide la contraseña)
  servir                 arranca el servidor web y, salvo --sin-trabajadores, los trabajadores
  trabajador             arranca solo los trabajadores de la cola (servicio aparte)
  compilador             arranca el servicio de compilación (comprueba los sketches de Arduino/ESP32)
  compilador --revisar   muestra si hay arduino-cli, los núcleos y las librerías que hacen falta
  modulos                lista los módulos de algoritmos y el resultado de su prueba
  probar-modulo ID       prueba un módulo con datos sintéticos (lo habilita si la pasa)
  descargar-pesos        descarga las redes preentrenadas que usan los módulos (MobileNet, YAMNet)
"""

from __future__ import annotations

import argparse
import getpass
import sys

from sqlalchemy import select

from .config import cargar
from .db import actualizar_esquema, crear_motor, fabrica_sesiones
from .modelos import Usuario
from .seguridad import cifrar_clave


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="entrenamodelosml")
    ap.add_argument("--config", help="ruta de config.toml")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("bd-actualizar")
    ca = sub.add_parser("crear-admin")
    ca.add_argument("usuario")
    ca.add_argument("--nombre", default="")
    sv = sub.add_parser("servir")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--puerto", type=int, default=8000)
    sv.add_argument("--sin-trabajadores", action="store_true",
                    help="no arrancar trabajadores (se ejecutan como servicio aparte)")
    sv.add_argument("--trabajadores", type=int, help="número de trabajadores (por defecto, el de config.toml)")
    tr = sub.add_parser("trabajador")
    tr.add_argument("--procesos", type=int, help="número de trabajadores (por defecto, el de config.toml)")
    co = sub.add_parser("compilador")
    co.add_argument("--procesos", type=int, help="compilaciones a la vez (por defecto, el de config.toml)")
    co.add_argument("--revisar", action="store_true", help="solo muestra lo que hay instalado y lo que falta")
    sub.add_parser("modulos")
    pm = sub.add_parser("probar-modulo")
    pm.add_argument("id")
    sub.add_parser("descargar-pesos")
    a = ap.parse_args(argv)
    cfg = cargar(a.config)
    cfg.datos.mkdir(parents=True, exist_ok=True)

    if a.orden == "bd-actualizar":
        actualizar_esquema(cfg.url_bd)
        print("Base de datos actualizada.")
    elif a.orden == "crear-admin":
        actualizar_esquema(cfg.url_bd)
        clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
        if len(clave) < 8 or clave != getpass.getpass("Repite la contraseña: "):
            print("Las contraseñas no coinciden o son demasiado cortas.", file=sys.stderr)
            return 1
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            if s.scalar(select(Usuario).where(Usuario.usuario == a.usuario.lower())):
                print("Ese usuario ya existe.", file=sys.stderr)
                return 1
            s.add(Usuario(usuario=a.usuario.lower(), nombre=a.nombre, clave_hash=cifrar_clave(clave), rol="admin"))
            s.commit()
        print(f"Administrador {a.usuario} creado.")
    elif a.orden == "servir":
        import uvicorn

        from .principal import crear_app
        app = crear_app(cfg)
        procesos = parar = None
        if not a.sin_trabajadores:
            from .cola import lanzar_trabajadores
            procesos, parar = lanzar_trabajadores(cfg, a.trabajadores or cfg.trabajadores)
        try:
            uvicorn.run(app, host=a.host, port=a.puerto, proxy_headers=True)
        finally:
            if procesos:
                from .cola import parar_trabajadores
                parar_trabajadores(procesos, parar)
    elif a.orden == "trabajador":
        return _trabajador(cfg, a.procesos or cfg.trabajadores)
    elif a.orden == "compilador":
        return _revisar_compilador(cfg) if a.revisar else _compilador(cfg, a.procesos or cfg.compilacion_procesos)
    elif a.orden == "modulos":
        actualizar_esquema(cfg.url_bd)
        from .modelos import Modulo
        from .modulos import sincronizar
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            sincronizar(s, cfg.datos)
            s.commit()
            for m in s.scalars(select(Modulo).order_by(Modulo.id)):
                estado = "habilitado" if m.habilitado else "deshabilitado"
                print(f"{m.id:24} {m.version:10} {estado:14} prueba: {m.prueba} {m.prueba_mensaje}")
    elif a.orden == "probar-modulo":
        return _probar_modulo(cfg, a.id)
    elif a.orden == "descargar-pesos":
        from . import pesos
        for nombre, info in pesos.PESOS.items():
            try:
                ruta = pesos.ruta(nombre, cfg.datos)
                print(f"{nombre}: {ruta} ({info['licencia']})")
            except pesos.ErrorPesos as e:
                print(f"{nombre}: {e}", file=sys.stderr)
                return 1
    return 0


def _esperar_senal() -> None:
    """Espera a SIGTERM o Ctrl+C. El manejador solo cambia una variable: llamar a
    multiprocessing.Event.set() desde él puede bloquear el proceso si la señal llega mientras
    el propio hilo tiene tomado el cerrojo del evento."""
    import signal
    import time

    recibida = []
    signal.signal(signal.SIGTERM, lambda *_: recibida.append(True))
    try:
        while not recibida:
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass


def _trabajador(cfg, procesos: int) -> int:
    from .cola import lanzar_trabajadores, parar_trabajadores
    from .principal import configurar_registro
    configurar_registro(cfg)
    actualizar_esquema(cfg.url_bd)
    hijos, parar = lanzar_trabajadores(cfg, procesos)
    _esperar_senal()
    parar_trabajadores(hijos, parar)
    return 0


# Lo que necesita cada placa en el caso más exigente (red int8 con TensorFlow Lite y micrófono).
REQUISITOS_PLACAS = {
    "ESP32-S3": ("esp32:esp32:esp32s3", ["Chirale_TensorFlowLite.h", "ESP_I2S.h"]),
    "XIAO ESP32S3": ("esp32:esp32:XIAO_ESP32S3", ["Chirale_TensorFlowLite.h", "ESP_I2S.h"]),
    "ESP32-P4": ("esp32:esp32:esp32p4", ["Chirale_TensorFlowLite.h", "ESP_I2S.h"]),
    "UNO R4": ("arduino:renesas_uno:minima", []),
}


def _revisar_compilador(cfg) -> int:
    from .compilador import faltas, inventario
    inv = inventario(cfg)
    print(f"arduino-cli: {inv['arduino_cli'] or 'no encontrado'}")
    for id_, n in sorted(inv["nucleos"].items()):
        print(f"núcleo {id_} {n['version']}: {len(n['placas'])} placas, {len(n['includes'])} cabeceras de librerías")
    if inv["error"]:
        print(f"error: {inv['error']}")
    todo = True
    for placa, (fqbn, includes) in REQUISITOS_PLACAS.items():
        falta = faltas(inv, {"fqbn": fqbn, "includes": includes})
        todo = todo and not falta
        detalle = "; ".join(f"falta {f['nombre']}" + (f" ({f['ayuda']})" if f["ayuda"] else "") for f in falta)
        print(f"{placa:13} {'listo' if not falta else detalle}")
    return 0 if inv["arduino_cli"] else 1


def _compilador(cfg, procesos: int) -> int:
    from .compilador import lanzar
    from .principal import configurar_registro
    configurar_registro(cfg)
    actualizar_esquema(cfg.url_bd)
    hijos, parar = lanzar(cfg, procesos)
    _esperar_senal()
    parar.set()
    for h in hijos:
        h.join(15)
        if h.is_alive():
            h.kill()
    return 0


def _probar_modulo(cfg, id_: str) -> int:
    from .cola import ejecutar, encolar, preparar_entorno
    from .modelos import Modulo
    from .modulos import info_modulo, sincronizar, validar_parametros
    actualizar_esquema(cfg.url_bd)
    preparar_entorno(cfg)
    fabrica = fabrica_sesiones(crear_motor(cfg.url_bd))
    with fabrica() as s:
        sincronizar(s, cfg.datos)
        try:
            _, manifiesto = info_modulo(s, id_)
        except KeyError:
            print("Ese módulo no existe o su manifiesto no es válido.", file=sys.stderr)
            return 1
        t = encolar(s, None, id_, manifiesto, validar_parametros(manifiesto, {}), 24, "cli", tipo="probar_modulo")
        t.prioridad = 10
        s.commit()
        id_trabajo = t.id
        # Se ejecuta aquí mismo, sin esperar a los trabajadores.
        from sqlalchemy import update
        from .modelos import Trabajo, ahora
        s.execute(update(Trabajo).where(Trabajo.id == id_trabajo).values(
            estado="ejecutando", trabajador="cli", iniciado=ahora(), tramo_iniciado=ahora(), latido=ahora()))
        s.commit()
    ejecutar(cfg, id_trabajo)
    with fabrica() as s:
        m = s.get(Modulo, id_)
        print(f"{m.id}: prueba {m.prueba}. {m.prueba_mensaje}")
        if m.prueba == "correcto" and not m.habilitado:
            m.habilitado = True
            s.commit()
            print("Módulo habilitado.")
        return 0 if m.prueba == "correcto" else 1


if __name__ == "__main__":
    sys.exit(main())
