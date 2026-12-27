"""Predicciones para la sección de Pruebas y modelos portables para las descargas.

Los modelos se usan en un proceso aparte (el «predictor») para que la web no cargue
TensorFlow ni el código de los módulos, y para que un módulo que falle no la tumbe.
El predictor guarda en memoria los últimos modelos usados, así que la segunda prueba
con el mismo modelo tarda solo lo que tarda la red. Si pasa un rato sin pruebas, el
proceso termina y libera la memoria; la siguiente prueba lo vuelve a arrancar.

El mismo proceso prepara el modelo «portable» que usan los exportadores (necesita
TensorFlow para leer las redes), y lo guarda en la carpeta del modelo (portable.json).
"""

from __future__ import annotations

import logging
import multiprocessing as mp
import threading
import time
import traceback
from collections import OrderedDict
from pathlib import Path

from .config import Config

registro = logging.getLogger("entrenamodelosml.prediccion")

MODELOS_EN_MEMORIA = 6


class ErrorPrediccion(Exception):
    """El módulo no ha podido predecir. `mensaje` es el texto que devolvió."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


# --- Proceso predictor -------------------------------------------------------------------

ARCHIVO_PORTABLE = "portable.json"
# Lo que se añade a la carpeta después de entrenar: el portable y los dibujos (graficos/cache.py).
NO_CUENTAN = {ARCHIVO_PORTABLE, f".{ARCHIVO_PORTABLE}.tmp", "graficos"}


def _version(carpeta: Path) -> int:
    """Cambia si se reescriben los archivos del modelo (p. ej., si se borra y se reutiliza el id)."""
    try:
        return max((f.stat().st_mtime_ns for f in carpeta.iterdir() if f.name not in NO_CUENTAN), default=0)
    except FileNotFoundError:
        return 0


def _bucle(cfg: Config, conexion, inactividad: float) -> None:
    from .cola import preparar_entorno
    from .modulos import cargar_algoritmo, leer_manifiesto
    from .modulos.api import ErrorModulo
    from .principal import configurar_registro

    preparar_entorno(cfg)
    configurar_registro(cfg)
    algoritmos: dict[tuple[str, int], object] = {}
    cargados: OrderedDict[tuple[str, int], object] = OrderedDict()
    while True:
        if not conexion.poll(inactividad):
            registro.info("Predictor sin uso durante %.0f s: se cierra", inactividad)
            return
        try:
            peticion = conexion.recv()
        except EOFError:
            return
        if peticion is None:
            return
        operacion, ruta_modulo, ruta_modelo, entradas = peticion
        try:
            # Si el administrador actualiza el módulo, se vuelve a importar.
            clave_modulo = (ruta_modulo, (Path(ruta_modulo) / "modulo.py").stat().st_mtime_ns)
            modulo = algoritmos.get(clave_modulo)
            if modulo is None:
                modulo = cargar_algoritmo(Path(ruta_modulo), leer_manifiesto(Path(ruta_modulo)))
                algoritmos[clave_modulo] = modulo
            carpeta = Path(ruta_modelo)
            if operacion == "portable":
                inicio = time.perf_counter()
                _guardar_portable(modulo, carpeta)
                conexion.send(("ok", None, time.perf_counter() - inicio))
                continue
            clave = (ruta_modelo, _version(carpeta))
            funcion = cargados.get(clave)
            if funcion is None:
                inicio = time.perf_counter()
                funcion = modulo.cargar(carpeta)
                registro.info("Modelo %s cargado en %.2f s", carpeta.name, time.perf_counter() - inicio)
                cargados[clave] = funcion
                while len(cargados) > MODELOS_EN_MEMORIA:
                    cargados.popitem(last=False)
            cargados.move_to_end(clave)
            inicio = time.perf_counter()
            probabilidades = [[float(x) for x in fila] for fila in funcion(entradas)]
            conexion.send(("ok", probabilidades, time.perf_counter() - inicio))
        except (ErrorModulo, ErrorPrediccion) as e:
            conexion.send(("error", str(e), 0.0))
        except Exception as e:  # noqa: BLE001 - el error se devuelve a la web
            registro.error("Error al predecir con %s: %s\n%s", ruta_modelo, e, traceback.format_exc())
            conexion.send(("error", f"{type(e).__name__}: {e}"[:500], 0.0))


def _guardar_portable(modulo, carpeta: Path) -> None:
    import json

    try:
        modelo = modulo.portable(carpeta)
    except NotImplementedError:
        raise ErrorPrediccion("el módulo no permite descargar sus modelos") from None
    temporal = carpeta / f".{ARCHIVO_PORTABLE}.tmp"
    temporal.write_text(json.dumps(modelo, ensure_ascii=False), encoding="utf-8")
    temporal.replace(carpeta / ARCHIVO_PORTABLE)


class Predictor:
    """Cliente del proceso predictor. Seguro para varios hilos (las peticiones van de una en una)."""

    def __init__(self, cfg: Config, inactividad: float = 600.0, espera: float = 120.0):
        self.cfg = cfg
        self.inactividad = inactividad
        self.espera = espera
        self._cerrojo = threading.Lock()
        self._proceso = None
        self._conexion = None

    def _arrancar(self) -> None:
        contexto = mp.get_context("spawn")
        local, remoto = contexto.Pipe()
        self._proceso = contexto.Process(target=_bucle, args=(self.cfg, remoto, self.inactividad),
                                         name="emml-predictor", daemon=True)
        self._proceso.start()
        remoto.close()
        self._conexion = local

    def _parar(self) -> None:
        if self._proceso is not None:
            try:
                self._conexion.send(None)
            except (OSError, ValueError):
                pass
            self._proceso.join(2)
            if self._proceso.is_alive():
                self._proceso.kill()
                self._proceso.join(2)
            self._conexion.close()
        self._proceso = self._conexion = None

    def predecir(self, ruta_modulo: Path, ruta_modelo: Path, entradas: list) -> tuple[list[list[float]], float]:
        """Probabilidades por clase de cada entrada y segundos que ha tardado el modelo."""
        return self._pedir("predecir", ruta_modulo, ruta_modelo, entradas)

    def portable(self, ruta_modulo: Path, ruta_modelo: Path) -> Path:
        """Ruta de portable.json del modelo; lo prepara si no existe o si el modelo ha cambiado."""
        carpeta = Path(ruta_modelo)
        archivo = carpeta / ARCHIVO_PORTABLE
        modulo = Path(ruta_modulo) / "modulo.py"
        if archivo.exists() and archivo.stat().st_mtime_ns >= max(_version(carpeta), modulo.stat().st_mtime_ns):
            return archivo
        self._pedir("portable", ruta_modulo, ruta_modelo, None)
        return archivo

    def _pedir(self, operacion: str, ruta_modulo: Path, ruta_modelo: Path, entradas):
        with self._cerrojo:
            for intento in range(2):
                if self._proceso is None or not self._proceso.is_alive():
                    self._parar()
                    self._arrancar()
                try:
                    self._conexion.send((operacion, str(ruta_modulo), str(ruta_modelo), entradas))
                    if not self._conexion.poll(self.espera):
                        self._parar()
                        raise ErrorPrediccion("el modelo ha tardado demasiado en responder")
                    estado, valor, segundos = self._conexion.recv()
                    break
                except (EOFError, BrokenPipeError, ConnectionResetError, OSError):
                    # El proceso se cerró por inactividad justo ahora o se ha caído: se reintenta una vez.
                    self._parar()
                    if intento:
                        raise ErrorPrediccion("el proceso de predicción se ha detenido") from None
        if estado != "ok":
            raise ErrorPrediccion(valor)
        return valor, segundos

    def cerrar(self) -> None:
        with self._cerrojo:
            self._parar()
