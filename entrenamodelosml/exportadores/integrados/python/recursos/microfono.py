# {{ej_cabecera}}
# {{micro_uso}}
#   pip install sounddevice
import sounddevice as sd

import {{=nombre}}

print("{{micro_salir}}")
try:
    while True:
        audio = sd.rec(16000, samplerate=16000, channels=1, dtype="float32")
        sd.wait()
        clase, confianza, _ = {{=nombre}}.predecir(audio[:, 0])
        print(f"{clase} ({confianza:.0%})")
except KeyboardInterrupt:
    pass
