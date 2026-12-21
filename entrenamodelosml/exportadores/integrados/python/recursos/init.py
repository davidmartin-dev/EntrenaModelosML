"""{{doc_paquete}}

    import {{=nombre}}
    clase, confianza, confianzas = {{=nombre}}.predecir(...)

{{clases_del_modelo}}: {{=clases}}
"""

from pathlib import Path

from .motor import Modelo

modelo = Modelo(Path(__file__).with_name("modelo.json"))
clases = modelo.clases


def predecir(entrada):
    """{{doc_predecir}}"""
    return modelo.predecir(entrada)


def probabilidades(entrada):
    """{{doc_probabilidades}}"""
    return modelo.probabilidades(entrada)
