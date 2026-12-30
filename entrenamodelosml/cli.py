"""Órdenes de administración: `entrenamodelosml <orden>`.

  bd-actualizar          aplica las migraciones pendientes
  probar-bd              comprueba la conexión y los permisos en la base de datos configurada
  borrar-tablas          borra de la base de datos las tablas de la plataforma, y solo esas (pide --si)
  crear-admin USUARIO    crea un administrador (pide la contraseña o la lee de
                         ENTRENAMODELOSML_CLAVE_ADMIN, para los instaladores)
  recursos               muestra los recursos del servidor y el perfil recomendado (JSON)
  servir                 arranca el servidor web y, salvo --sin-trabajadores, los trabajadores
  trabajador             arranca solo los trabajadores de la cola (servicio aparte)
  modulos                lista los módulos de algoritmos y el resultado de su prueba
  probar-modulo ID       prueba un módulo con datos sintéticos (lo habilita si la pasa)
  descargar-pesos        descarga las redes preentrenadas que usan los módulos (MobileNet, YAMNet)
  copia crear            crea una copia de seguridad (base de datos + archivos) en datos/copias/
  copia listar           lista las copias
  copia restaurar ZIP    restaura una copia en una instalación vacía (o --forzar para sustituir)
  migrar-bd URL          copia la base de datos actual a otra vacía (p. ej. MySQL) y la comprueba
  caducidad              archiva y borra los proyectos caducados (con --revisar solo los enseña)
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys

from sqlalchemy import select

from .config import cargar
from .db import ErrorBaseDatos, actualizar_esquema, borrar_tablas, con_prefijo, crear_motor, fabrica_sesiones
from .modelos import Usuario
from .seguridad import cifrar_clave


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except ErrorBaseDatos as e:
        print(f"Base de datos: {e}.", file=sys.stderr)
        return 1


def puerto_ocupado(host: str, puerto: int) -> bool:
    import errno
    import socket
    familia, _, _, _, destino = socket.getaddrinfo(host, puerto, type=socket.SOCK_STREAM)[0]
    with socket.socket(familia, socket.SOCK_STREAM) as s:
        if os.name == "posix":  # como uvicorn: no molestan las conexiones que se están cerrando
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(destino)
        except OSError as e:
            # En Windows un puerto reservado por otro programa da EACCES.
            return e.errno == errno.EADDRINUSE or (os.name == "nt" and e.errno == errno.EACCES)
    return False


def _main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="entrenamodelosml")
    ap.add_argument("--config", help="ruta de config.toml")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("bd-actualizar")
    sub.add_parser("probar-bd")
    bt = sub.add_parser("borrar-tablas")
    bt.add_argument("--si", action="store_true", help="confirma el borrado (no se puede deshacer)")
    ca = sub.add_parser("crear-admin")
    ca.add_argument("usuario")
    ca.add_argument("--nombre", default="")
    ca.add_argument("--si-no-existe", action="store_true", help="no falla si el usuario ya existe")
    sub.add_parser("recursos")
    sv = sub.add_parser("servir")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--puerto", type=int, default=8000)
    sv.add_argument("--sin-trabajadores", action="store_true",
                    help="no arrancar trabajadores (se ejecutan como servicio aparte)")
    sv.add_argument("--trabajadores", type=int, help="número de trabajadores (por defecto, el de config.toml)")
    tr = sub.add_parser("trabajador")
    tr.add_argument("--procesos", type=int, help="número de trabajadores (por defecto, el de config.toml)")
    sub.add_parser("modulos")
    pm = sub.add_parser("probar-modulo")
    pm.add_argument("id")
    sub.add_parser("descargar-pesos")
    cp = sub.add_parser("copia")
    cps = cp.add_subparsers(dest="accion", required=True)
    cps.add_parser("crear")
    cps.add_parser("listar")
    cr = cps.add_parser("restaurar")
    cr.add_argument("zip")
    cr.add_argument("--forzar", action="store_true", help="borra lo que haya en la base de datos y en datos/")
    mb = sub.add_parser("migrar-bd")
    mb.add_argument("url", help="p. ej. mysql+pymysql://usuario:clave@localhost/entrenamodelosml?charset=utf8mb4")
    mb.add_argument("--prefijo", default="", help="texto delante de los nombres de las tablas en la base de datos nueva, p. ej. ml_")
    cd = sub.add_parser("caducidad")
    cd.add_argument("--revisar", action="store_true", help="solo enseña qué proyectos se archivarían o borrarían")
    a = ap.parse_args(argv)
    cfg = cargar(a.config)
    cfg.datos.mkdir(parents=True, exist_ok=True)

    if a.orden == "bd-actualizar":
        actualizar_esquema(cfg.url_bd)
        print("Base de datos actualizada.")
    elif a.orden == "probar-bd":
        return _probar_bd(cfg)
    elif a.orden == "borrar-tablas":
        if not a.si:
            print("Borra todas las cuentas, proyectos y modelos de la base de datos. Repite con --si para confirmarlo.",
                  file=sys.stderr)
            return 1
        print("Tablas borradas:", ", ".join(borrar_tablas(cfg.url_bd)) or "ninguna")
    elif a.orden == "crear-admin":
        actualizar_esquema(cfg.url_bd)
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            if s.scalar(select(Usuario).where(Usuario.usuario == a.usuario.lower())):
                print("Ese usuario ya existe.", file=sys.stderr)
                return 0 if a.si_no_existe else 1
        clave = os.environ.get("ENTRENAMODELOSML_CLAVE_ADMIN")
        if clave is None:
            clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
            if clave != getpass.getpass("Repite la contraseña: "):
                print("Las contraseñas no coinciden.", file=sys.stderr)
                return 1
        if len(clave) < 8:
            print("La contraseña debe tener al menos 8 caracteres.", file=sys.stderr)
            return 1
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            from .modelos import NOMBRE_CENTRO_POR_DEFECTO, Centro
            centro = s.scalar(select(Centro).order_by(Centro.id))
            if centro is None:
                centro = Centro(nombre=NOMBRE_CENTRO_POR_DEFECTO, ajustes={})
                s.add(centro)
                s.flush()
            s.add(Usuario(usuario=a.usuario.lower(), nombre=a.nombre, clave_hash=cifrar_clave(clave), rol="admin",
                          centro_id=centro.id))
            s.commit()
        from . import auditoria
        auditoria.registrar(cfg.carpeta_registros, "cuenta_creada", elemento=a.usuario.lower())
        print(f"Administrador {a.usuario} creado.")
    elif a.orden == "recursos":
        import json
        from .ajustes import recomendacion, recursos
        r = recursos()
        print(json.dumps({**r, "ram_gb": round(r["ram"] / 1024 ** 3, 1), "recomendacion": recomendacion(r)}, ensure_ascii=False))
    elif a.orden == "servir":
        import uvicorn

        if puerto_ocupado(a.host, a.puerto):
            libre = next((p for p in range(a.puerto + 1, min(a.puerto + 100, 65536)) if not puerto_ocupado(a.host, p)), None)
            print(f"El puerto {a.puerto} ya lo usa otro programa."
                  + (f" Arranca la plataforma en otro: entrenamodelosml servir --puerto {libre}" if libre else ""),
                  file=sys.stderr)
            return 1

        from .principal import crear_app
        app = crear_app(cfg, tareas_periodicas=True)
        procesos = parar = None
        if not a.sin_trabajadores:
            from .cola import lanzar_trabajadores
            procesos, parar = lanzar_trabajadores(cfg, a.trabajadores or cfg.trabajadores)
        try:
            # Proxies de los que se aceptan X-Forwarded-For/-Proto: Apache en el mismo equipo o, en
            # Docker, Caddy en la red interna (ENTRENAMODELOSML_PROXIES="*").
            uvicorn.run(app, host=a.host, port=a.puerto, proxy_headers=True,
                        forwarded_allow_ips=os.environ.get("ENTRENAMODELOSML_PROXIES", "127.0.0.1"))
        finally:
            if procesos:
                from .cola import parar_trabajadores
                parar_trabajadores(procesos, parar)
    elif a.orden == "trabajador":
        return _trabajador(cfg, a.procesos)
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
    elif a.orden == "copia":
        return _copia(cfg, a)
    elif a.orden == "migrar-bd":
        from . import copias
        actualizar_esquema(cfg.url_bd)
        destino = con_prefijo(a.url, a.prefijo)
        try:
            r = copias.migrar(cfg.url_bd, destino, avance=lambda h, t, f: print(f"\r{f}: {h}/{t}", end="", flush=True))
        except Exception as e:
            print(f"\nNo se ha podido migrar: {e}", file=sys.stderr)
            return 1
        print(f"\nCopiadas y comprobadas {r['total']} filas. Pon en [base_datos] de config.toml:\n"
              f'{copias.lineas_config(destino)}\ny reinicia el servicio.')
    elif a.orden == "caducidad":
        from . import ajustes, caducidad
        actualizar_esquema(cfg.url_bd)
        ajustes.cargar_en(cfg)
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            if a.revisar:
                r = caducidad.revisar(cfg, s)
                print("Se archivarían:", ", ".join(p.nombre for p in r["archivar"]) or "ninguno")
                print("Se borrarían:", ", ".join(p.nombre for p in r["borrar"]) or "ninguno")
            else:
                r = caducidad.aplicar(cfg, s)
                print("Archivados:", ", ".join(r["archivados"]) or "ninguno")
                print("Borrados:", ", ".join(r["borrados"]) or "ninguno")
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


def _probar_bd(cfg) -> int:
    from sqlalchemy.exc import SQLAlchemyError

    from . import copias
    from .db import comprobar_tablas_ajenas
    try:
        r = copias.probar_conexion(cfg.url_bd, permisos=True)
    except SQLAlchemyError as e:
        # Solo el mensaje de la base de datos: el completo puede llevar la consulta y la dirección.
        print(f"Base de datos: {getattr(e, 'orig', None) or e}", file=sys.stderr)
        return 1
    comprobar_tablas_ajenas(cfg.url_bd)
    print(f"Conexión y permisos correctos ({r['motor']} {r['version']}). "
          + ("No hay datos de la plataforma." if r["vacia"] else "Ya hay datos de la plataforma."))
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
    from .ajustes import cargar_en
    configurar_registro(cfg)
    actualizar_esquema(cfg.url_bd)
    cargar_en(cfg)
    hijos, parar = lanzar_trabajadores(cfg, procesos or cfg.trabajadores)
    _esperar_senal()
    parar_trabajadores(hijos, parar)
    return 0


def _copia(cfg, a) -> int:
    from . import copias
    if a.accion == "crear":
        actualizar_esquema(cfg.url_bd)
        from . import ajustes
        ajustes.cargar_en(cfg)
        ruta = copias.crear(cfg, avance=lambda h, t, f: print(f"\r{f}: {h}/{t}", end="", flush=True))
        copias.podar(cfg, cfg.copias_conservar)
        print(f"\nCopia creada: {ruta}")
    elif a.accion == "listar":
        for c in copias.listar(cfg):
            print(f"{c['nombre']:32} {c['tamano'] / 1e6:10.1f} MB  {c['fecha']}{'  (en curso)' if c['en_curso'] else ''}")
    else:
        from pathlib import Path
        ruta = Path(a.zip)
        if not ruta.is_file():
            ruta = copias.carpeta(cfg) / a.zip
        if not ruta.is_file():
            print("No encuentro esa copia.", file=sys.stderr)
            return 1
        try:
            r = copias.restaurar(cfg, ruta, forzar=a.forzar)
        except copias.ErrorCopia as e:
            print(f"No se ha restaurado: {e}", file=sys.stderr)
            return 1
        from . import auditoria
        auditoria.registrar(cfg.carpeta_registros, "copia_restaurada", elemento=ruta.name)
        print(f"Restaurada: {sum(r['filas'].values())} filas y {r['archivos']} archivos.")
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
        t = encolar(s, cfg, None, id_, manifiesto, validar_parametros(manifiesto, {}), 24, "cli", tipo="probar_modulo")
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
