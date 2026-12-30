"""Árbol o bosque pequeño para el kit de Arduino UNO R4 WiFi, sin pasarse de su memoria.

La placa redondea las medidas a uno o dos decimales antes de decidir. Aquí se aprende con esos números en
enteros (12,34 es 1234) y cada límite se deja en medio de dos valores posibles: la pregunta sale igual en la
plataforma y en la placa. Cada hoja reparte 128 votos enteros entre las clases: 1/128 es exacto en los decimales
de la placa, y así un empate también se resuelve igual. Los aciertos se miden con el modelo ya redondeado.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from entrenamodelosml.kits import arduino as kit
from entrenamodelosml.microbit.modelo import repartir
from entrenamodelosml.modulos.api import Datos, ErrorModulo
from entrenamodelosml.modulos.comun import numeros, portable

MINIMO_POR_CLASE = 5
RECOMENDADO_POR_CLASE = 20
DESCOMPENSADAS = 3              # veces que la clase mayor supera a la menor
MUCHAS_COLUMNAS = 18
# Medidas que cambian con el sitio y no con lo que hace la persona.
DEL_SITIO = ("brillo_media", "ambiente_temp", "ambiente_humedad", "presion_aire")
PESO_DEL_SITIO = 0.1            # parte de las decisiones del modelo a partir de la que se avisa
VOTOS = 128
# Valores posibles según el principio del nombre de la columna. El acelerómetro mide hasta 4 g.
RANGOS = {"eje_total": (0, 70), "eje_": (-40, 40), "ruido_": (0, 1024), "brillo_": (0, 1024), "ambiente_temp": (-20, 80),
          "ambiente_humedad": (0, 100), "presion_": (300, 1100), "bandas_": (0, 100)}


def _nota(clave: str, tipo: str = "aviso", **datos) -> dict:
    return {"clave": clave, "tipo": tipo, "datos": datos}


def _arboles(clasificador) -> list:
    return [e.tree_ for e in getattr(clasificador, "estimators_", [clasificador])]


def _escalas(columnas) -> np.ndarray:
    return np.array([dict(c for s in kit.SENSORES for c in s.columnas)[n] for n in columnas])


def _coma(v: float) -> str:
    return f"{v:g}".replace(".", ",")


class Modulo(numeros.AlgoritmoNumeros):
    def datos_de_prueba(self, tipo, carpeta):
        carpeta.mkdir(parents=True, exist_ok=True)
        azar = np.random.default_rng(7)
        ejemplos = []
        for c in range(2):
            for i in range(12):
                ruta = carpeta / f"{c}_{i}.csv"
                ruta.write_text(f"{azar.integers(0, 400) / 10 + 90 * c:.1f},{azar.integers(0, 200) / 10:.1f},{100 + c * i}", encoding="utf-8")
                ejemplos.append((ruta, c))
        return Datos("numeros", ["silencio", "palmadas"], ejemplos, columnas=kit.columnas(["sonido"]))

    # --- Controles antes de aprender ---

    def comprobar(self, datos, X, y) -> list[dict]:
        """Avisos sobre las filas. Lanza ErrorModulo si con ellas no saldría un modelo útil para la placa."""
        columnas = list(datos.columnas or [])
        if kit.receta_de(columnas) is None:
            raise ErrorModulo("Las columnas no son las que mide el kit de Arduino. Registra las filas con «Registrar con el "
                              "kit de Arduino» y no cambies los nombres de las columnas, o elige otro algoritmo.")
        enteros = X * _escalas(columnas)
        mal = np.abs(enteros - np.round(enteros)) > 1e-6
        if mal.any():
            fila, col = np.argwhere(mal)[0]
            raise ErrorModulo(f"La placa da como mucho {len(str(_escalas(columnas)[col])) - 1} decimales en «{columnas[col]}», "
                              f"y hay un {_coma(X[fila, col])}.")
        for i, c in enumerate(columnas):
            menor, mayor = next(r for principio, r in RANGOS.items() if c.startswith(principio))
            fuera = X[(X[:, i] < menor) | (X[:, i] > mayor), i]
            if len(fuera):
                raise ErrorModulo(f"En «{c}» hay un {_coma(fuera[0])}, y la placa solo puede dar valores de {menor} a "
                                  f"{mayor}. Busca esa fila en sus ejemplos y bórrala.")
        cuentas = dict(zip(datos.clases, np.bincount(y, minlength=len(datos.clases)).tolist()))
        pocas = [c for c, n in cuentas.items() if n < MINIMO_POR_CLASE]
        if pocas:
            raise ErrorModulo(f"Hacen falta al menos {MINIMO_POR_CLASE} filas en cada clase. Tienen menos: "
                              f"{', '.join(pocas)}. Graba más o borra la clase.")
        notas = []
        justas = [f"{c} ({n})" for c, n in cuentas.items() if n < RECOMENDADO_POR_CLASE]
        if justas:
            notas.append(_nota("pocas_filas", clases=", ".join(justas), n=RECOMENDADO_POR_CLASE))
        if max(cuentas.values()) > DESCOMPENSADAS * min(cuentas.values()):
            notas.append(_nota("descompensadas", mayor=max(cuentas, key=cuentas.get), menor=min(cuentas, key=cuentas.get)))
        if len(columnas) > MUCHAS_COLUMNAS:
            notas.append(_nota("muchas_columnas", n=len(columnas)))
        iguales = [c for i, c in enumerate(columnas) if X[:, i].min() == X[:, i].max()]
        if iguales:
            notas.append(_nota("columnas_iguales", columnas=", ".join(iguales)))
        return notas

    def entrenar(self, datos, parametros, control, salida, punto):
        X, y = numeros.matriz(datos)
        notas = self.comprobar(datos, X, y)
        self._columnas = list(datos.columnas)
        r = super().entrenar(datos, parametros, control, salida, punto)
        del_sitio = [x["columna"] for x in r["importancias"]
                     if x["columna"] in DEL_SITIO and x["importancia"] >= PESO_DEL_SITIO]
        # Si solo se miden cosas del sitio (cuánta luz hay, qué tiempo hace), es lo que se quiere.
        if del_sitio and any(c not in (*DEL_SITIO, "brillo_var") for c in datos.columnas):
            notas.insert(0, _nota("depende_del_sitio", columnas=", ".join(del_sitio)))
        if r["placa"]["kb"] * 1000 > kit.AVISO_BYTES:
            notas.insert(0, _nota("modelo_grande"))
        r["avisos_modulo"] = [_nota("ocupa", "info", **r["placa"]), *notas]
        return r

    # --- El modelo ---

    def crear(self, parametros, n_clases):
        comunes = {"max_depth": int(parametros["profundidad"]), "min_samples_leaf": 2, "random_state": 1}
        if parametros["modelo"] == "bosque":
            from sklearn.ensemble import RandomForestClassifier

            return RandomForestClassifier(n_estimators=int(parametros["arboles"]), n_jobs=1, **comunes)
        from sklearn.tree import DecisionTreeClassifier

        return DecisionTreeClassifier(**comunes)

    def escalado(self, X):
        """Las columnas pasan a centésimas o décimas, que son los números enteros que guarda la placa."""
        return np.zeros(X.shape[1], np.float32), (1 / _escalas(self._columnas)).astype(np.float32)

    def ajustar(self, clasificador):
        for t in _arboles(clasificador):
            t.threshold[:] = np.floor(t.threshold) + 0.5
            t.value[:, 0, :] = np.array([repartir(v, VOTOS) for v in t.value[:, 0, :]], np.float64) / VOTOS
        ocupa = self.ocupa(clasificador)
        if ocupa > kit.MAX_BYTES:
            raise ErrorModulo(f"El modelo no cabe bien en la placa: ocuparía unos {round(ocupa / 1000)} KB y el máximo son "
                              f"{kit.MAX_BYTES // 1000} KB. Baja la profundidad o el número de árboles.")

    @staticmethod
    def ocupa(clasificador) -> int:
        arboles = _arboles(clasificador)
        hojas = {tuple(v) for t in arboles for v in t.value[t.children_left < 0, 0, :]}
        return kit.bytes_estimados(len(arboles), sum(int((t.children_left >= 0).sum()) for t in arboles),
                                   len(hojas) * len(clasificador.classes_))

    def extra(self, info, clasificador, columnas, clases):
        ocupa = self.ocupa(clasificador)
        arboles = _arboles(clasificador)
        r = {"importancias": numeros.importancias(clasificador, columnas),
             "placa": {"arboles": len(arboles), "preguntas": sum(int((t.children_left >= 0).sum()) for t in arboles),
                       "kb": max(1, round(ocupa / 1000)), "porcentaje": max(1, round(100 * ocupa / kit.LIBRES))}}
        if len(arboles) == 1:
            r.update(arbol=numeros.dibujo_arbol(clasificador, columnas, clases, info["clases_vistas"],
                                                -0.5 * np.array(info["escala"]), info["escala"]),     # el mayor valor que dice que sí
                     profundidad_real=int(clasificador.get_depth()), hojas=int(clasificador.get_n_leaves()))
        return r

    def cabeza(self, info, clasificador):
        bosque = clasificador if hasattr(clasificador, "estimators_") else SimpleNamespace(estimators_=[clasificador])
        return portable.cabeza_bosque(bosque, info["clases_vistas"])
