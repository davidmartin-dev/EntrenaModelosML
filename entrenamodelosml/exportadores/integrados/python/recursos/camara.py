# {{ej_cabecera}}
# {{camara_uso}}
#   pip install opencv-python
import cv2

import {{=nombre}}

camara = cv2.VideoCapture(0)
print("{{camara_salir}}")
while True:
    ok, foto = camara.read()
    if not ok:
        print("{{camara_error}}")
        break
    rgb = cv2.cvtColor(foto, cv2.COLOR_BGR2RGB)
    clase, confianza, _ = {{=nombre}}.predecir(rgb)
    cv2.putText(foto, f"{clase} {confianza:.0%}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 0), 2)
    cv2.imshow("{{=proyecto}}", foto)
    if cv2.waitKey(30) & 0xFF == ord("q"):
        break
camara.release()
cv2.destroyAllWindows()
