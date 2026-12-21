# {{ej_cabecera}}
# {{ej_imagen_uso}}
import sys

import {{=nombre}}

if len(sys.argv) < 2:
    print("{{ej_imagen_falta}}")
    sys.exit(1)

for ruta in sys.argv[1:]:
    clase, confianza, confianzas = {{=nombre}}.predecir(ruta)
    print(f"{ruta}: {clase} ({confianza:.0%})")
