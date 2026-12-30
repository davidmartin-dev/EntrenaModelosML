"""Árbol o bosque pequeño para el kit de micro:bit V2, con números enteros y sin pasarse de su memoria.

Aprende con scikit-learn y después redondea: los umbrales pasan a enteros (con lecturas enteras,
«x <= 4,5» y «x <= 4» son la misma pregunta) y cada hoja reparte 100 votos enteros entre las clases.
Los aciertos se miden con el modelo ya redondeado, que es el que lleva la placa.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from entrenamodelosml.kits import microbit as kit
from entrenamodelosml.microbit import modelo as placa
from entrenamodelosml.modulos.api import Datos, ErrorModulo
from entrenamodelosml.modulos.comun import numeros, portable

MINIMO_POR_CLASE = 5
RECOMENDADO_POR_CLASE = 20
DESCOMPENSADAS = 3              # veces que la clase mayor supera a la menor
MUCHAS_COLUMNAS = 18
# Medidas que cambian con el sitio y no con lo que hace la persona.
DEL_SITIO = ("luz", "temperatura", "campo_x", "campo_y", "campo_z", "ldr_media", "ntc_media", "luzambiente_media",
             "ultravioleta_media", "vapor_media")
PESO_DEL_SITIO = 0.1            # parte de las decisiones del modelo a partir de la que se avisa


def _nota(clave: str, tipo: str = "aviso", **datos) -> dict:
    return {"clave": clave, "tipo": tipo, "datos": datos}


def _arboles(clasificador) -> list:
    return [e.tree_ for e in getattr(clasificador, "estimators_", [clasificador])]


def a_enteros(clasificador) -> list[placa.ArbolEntero]:
    return [placa.ArbolEntero(t.children_left.tolist(), t.children_right.tolist(), np.maximum(t.feature, 0).tolist(),
                              np.floor(t.threshold).astype(int).tolist(), [placa.repartir(v) for v in t.value[:, 0, :]])
            for t in _arboles(clasificador)]


class Modulo(numeros.AlgoritmoNumeros):
    def datos_de_prueba(self, tipo, carpeta):
        carpeta.mkdir(parents=True, exist_ok=True)
        azar = np.random.default_rng(7)
        ejemplos = []
        for c in range(2):
            for i in range(12):
                ruta = carpeta / f"{c}_{i}.csv"
                ruta.write_text(f"{azar.integers(0, 400) + 600 * c},{azar.integers(0, 40)}", encoding="utf-8")
                ejemplos.append((ruta, c))
        return Datos("numeros", ["seca", "mojada"], ejemplos, columnas=kit.columnas([], ["tierra"]))

    # --- Controles antes de aprender ---

    def comprobar(self, datos, X, y) -> list[dict]:
        """Avisos sobre las filas. Lanza ErrorModulo si con ellas no saldría un modelo útil para la placa."""
        columnas = list(datos.columnas or [])
        if kit.receta_de(columnas) is None:
            raise ErrorModulo("Las columnas no son las que mide el kit de micro:bit. Registra las filas con «Registrar con "
                              "el kit de micro:bit» y no cambies los nombres de las columnas, o elige otro algoritmo.")
        if (X != np.round(X)).any():
            fila, col = np.argwhere(X != np.round(X))[0]
            raise ErrorModulo(f"La placa solo da números enteros, y en «{columnas[col]}» hay un {X[fila, col]:g}.")
        for i, c in enumerate(columnas):
            menor, mayor = kit.rango(c)
            fuera = X[(X[:, i] < menor) | (X[:, i] > mayor), i]
            if len(fuera):
                raise ErrorModulo(f"En «{c}» hay un {fuera[0]:g}, y la placa solo puede dar valores de {menor} a "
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
        r = super().entrenar(datos, parametros, control, salida, punto)
        del_sitio = [x["columna"] for x in r["importancias"]
                     if x["columna"] in DEL_SITIO and x["importancia"] >= PESO_DEL_SITIO]
        # Si solo se miden cosas del sitio (cuánta luz hay, qué tiempo hace), es lo que se quiere.
        lentas = {c.replace("_media", "_var") for c in DEL_SITIO}
        if del_sitio and any(c not in DEL_SITIO and c not in lentas for c in datos.columnas):
            notas.insert(0, _nota("depende_del_sitio", columnas=", ".join(del_sitio)))
        if r["placa"]["kb"] * 1000 > placa.AVISO_BYTES:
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
        """Sin normalizar: la placa compara las lecturas tal como salen del sensor."""
        n = X.shape[1]
        return np.zeros(n, np.float32), np.ones(n, np.float32)

    def ajustar(self, clasificador):
        enteros = a_enteros(clasificador)
        ocupa = placa.bytes_estimados(enteros)
        if ocupa > placa.MAX_BYTES:
            raise ErrorModulo(f"El modelo no cabe bien en la placa: ocuparía unos {round(ocupa / 1000)} KB y el máximo son "
                              f"{placa.MAX_BYTES // 1000} KB. Baja la profundidad o el número de árboles.")
        for t, e in zip(_arboles(clasificador), enteros):
            t.threshold[:] = e.umbral
            t.value[:, 0, :] = np.asarray(e.votos, np.float64) / placa.VOTOS

    def probabilidades(self, info, clasificador, Xn):
        """Los mismos votos enteros que suma la placa."""
        enteros = a_enteros(clasificador)
        prob = np.zeros((len(Xn), len(info["clases"])))
        for fila, x in enumerate(np.asarray(Xn).tolist()):
            prob[fila, info["clases_vistas"]] = placa.votar(enteros, x)
        return prob / (placa.VOTOS * len(enteros))

    def extra(self, info, clasificador, columnas, clases):
        enteros = a_enteros(clasificador)
        ocupa = placa.bytes_estimados(enteros)
        r = {"importancias": numeros.importancias(clasificador, columnas),
             "placa": {"arboles": len(enteros), "preguntas": sum(a.preguntas for a in enteros),
                       "kb": max(1, round(ocupa / 1000)), "porcentaje": max(1, round(100 * ocupa / placa.LIBRES))}}
        if len(enteros) == 1:
            r.update(arbol=numeros.dibujo_arbol(clasificador, columnas, clases, info["clases_vistas"], info["media"],
                                                info["escala"]),
                     profundidad_real=int(clasificador.get_depth()), hojas=int(clasificador.get_n_leaves()))
        return r

    def cabeza(self, info, clasificador):
        bosque = clasificador if hasattr(clasificador, "estimators_") else SimpleNamespace(estimators_=[clasificador])
        return portable.cabeza_bosque(bosque, info["clases_vistas"])
