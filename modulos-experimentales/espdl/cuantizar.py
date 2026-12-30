"""Convierte la red de un modelo portable a ONNX y la cuantiza con esp-ppq para ESP-DL.

Se ejecuta en un proceso aparte (PyTorch no se carga en el servidor):

    python cuantizar.py MODELO.json CALIBRACION.npz SALIDA/ esp32s3|esp32s31|esp32p4 RUTA_DE_motor.py [8|16]

Deja en SALIDA/: modelo.onnx, modelo.espdl e informe.json (forma de la entrada, normalización,
diferencia entre ONNX y el motor de la plataforma y coincidencias del modelo cuantizado frente al
de números reales con las imágenes de calibración).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


MINIMO_COINCIDEN = 0.9   # con menos coincidencias en 8 bits se prueba con las capas en profundidad a 16


def _motor(ruta: str):
    spec = importlib.util.spec_from_file_location("emml_motor_espdl", ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _esp_ppq():
    """esp-ppq viene con el módulo (paquetes/): Python lo importa del .whl sin instalarlo. Ver manifest.toml."""
    paquete = next((Path(__file__).resolve().parent / "paquetes").glob("esp_ppq-*.whl"))
    sys.path.insert(0, str(paquete))


def a_onnx(red, entrada: list[int], n_salida: int):
    """Grafo portable (alto × ancho × canales) → modelo ONNX (NCHW, lote 1)."""
    import onnx
    from onnx import TensorProto, helper, numpy_helper

    nodos, iniciales, contador = [], [], [0]

    def nombre(base):
        contador[0] += 1
        return f"{base}_{contador[0]}"

    def constante(valor, base="c"):
        n = nombre(base)
        iniciales.append(numpy_helper.from_array(np.asarray(valor, np.float32), n))
        return n

    def entero(valor, base="s"):
        n = nombre(base)
        iniciales.append(numpy_helper.from_array(np.asarray(valor, np.int64), n))
        return n

    def activar(x, act, rango):
        if not act or act == "lineal":
            return x
        y = nombre("act")
        if act == "relu":
            nodos.append(helper.make_node("Relu", [x], [y]))
        elif act == "relu6":
            nodos.append(helper.make_node("Clip", [x, constante(0.0), constante(6.0)], [y]))
        elif act == "sigmoide":
            nodos.append(helper.make_node("Sigmoid", [x], [y]))
        elif act == "tanh":
            nodos.append(helper.make_node("Tanh", [x], [y]))
        elif act == "softmax":
            nodos.append(helper.make_node("Softmax", [x], [y], axis=1))
        else:
            raise ValueError(f"activación no admitida: {act}")
        return y

    h, w, c = entrada
    valores, rangos = ["entrada"], [4]          # rango 4: N C H W; 2: N F
    for n in red["nodos"]:
        op, xs = n["op"], [valores[i] for i in n["x"]]
        x, rango = xs[0], rangos[n["x"][0]]
        act = n.get("act")
        y = nombre(op)
        if op in ("conv", "dwconv"):
            peso = np.asarray(n["w"], np.float32)                     # kh, kw, cin, cout (dw: kh, kw, c, 1)
            peso = peso.transpose(2, 3, 0, 1) if op == "dwconv" else peso.transpose(3, 2, 0, 1)
            entradas = [x, constante(peso, "w")]
            if n.get("b") is not None:
                entradas.append(constante(n["b"], "b"))
            t, b, i, d = n["relleno"]
            # ESP-DL exige «dilations» aunque sea el valor por defecto: sin él, la placa se reinicia.
            nodos.append(helper.make_node("Conv", entradas, [y], strides=list(n["paso"]), pads=[t, i, b, d],
                                          dilations=[1, 1],
                                          kernel_shape=list(peso.shape[2:]),
                                          group=peso.shape[0] if op == "dwconv" else 1))
        elif op == "densa":
            if rango != 2:
                raise ValueError("capa densa sobre una imagen sin aplanar")
            entradas = [x, constante(n["w"], "w")] + ([constante(n["b"], "b")] if n.get("b") is not None else [])
            nodos.append(helper.make_node("Gemm", entradas, [y]))
        elif op == "suma":
            nodos.append(helper.make_node("Add", xs, [y]))
        elif op == "media":
            g = nombre("gap")
            nodos.append(helper.make_node("GlobalAveragePool", [x], [g]))
            nodos.append(helper.make_node("Flatten", [g], [y], axis=1))
            rango = 2
        elif op == "maxpool":
            t, b, i, d = n["relleno"]
            nodos.append(helper.make_node("MaxPool", [x], [y], kernel_shape=list(n["tam"]), strides=list(n["paso"]),
                                          pads=[t, i, b, d]))
        elif op == "relleno":
            t, b, i, d = n["relleno"]
            nodos.append(helper.make_node("Pad", [x, entero([0, 0, t, i, 0, 0, b, d])], [y], mode="constant"))
        elif op == "afin":
            a, cc = np.asarray(n["a"], np.float32), np.asarray(n["c"], np.float32)
            forma = (1, -1, 1, 1) if rango == 4 else (1, -1)
            m = nombre("mul")
            nodos.append(helper.make_node("Mul", [x, constante(a.reshape(forma) if a.ndim else a)], [m]))
            nodos.append(helper.make_node("Add", [m, constante(cc.reshape(forma) if cc.ndim else cc)], [y]))
        elif op == "forma":
            if len(n["forma"]) != 1:
                raise ValueError("cambio de forma no admitido")
            if rango == 4:                                         # el motor aplana en orden alto, ancho, canales
                tr = nombre("nhwc")
                nodos.append(helper.make_node("Transpose", [x], [tr], perm=[0, 2, 3, 1]))
                x = tr
            nodos.append(helper.make_node("Reshape", [x, entero([1, n["forma"][0]])], [y]))
            rango = 2
        elif op == "act":
            nodos.append(helper.make_node("Identity", [x], [y]))
        else:
            raise ValueError(f"operación no admitida en ESP-DL: {op}")
        y = activar(y, act, rango)
        valores.append(y)
        rangos.append(rango)
    salida = valores[-1]
    nodos.append(helper.make_node("Identity", [salida], ["salida"]))
    for n in nodos:                      # nombre = su salida (p. ej. «dwconv_7»), para elegir capas
        n.name = n.output[0]
    grafo = helper.make_graph(nodos, "entrenamodelosml",
                              [helper.make_tensor_value_info("entrada", TensorProto.FLOAT, [1, c, h, w])],
                              [helper.make_tensor_value_info("salida", TensorProto.FLOAT, [1, n_salida])], iniciales)
    modelo = helper.make_model(grafo, opset_imports=[helper.make_opsetid("", 13)], producer_name="EntrenaModelosML")
    modelo.ir_version = 8
    onnx.checker.check_model(modelo)
    return modelo


def main():
    ruta_modelo, ruta_cal, salida, objetivo, ruta_motor = sys.argv[1:6]
    bits = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    if bits not in (8, 16):
        raise SystemExit("bits debe ser 8 o 16")
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    motor = _motor(ruta_motor)
    portable = json.loads(Path(ruta_modelo).read_text(encoding="utf-8"))
    r = portable["rasgos"]
    if not portable.get("red") or portable["cabeza"]["tipo"] != "ninguna":
        raise SystemExit("ESP-DL solo admite redes completas")
    red = motor.Red(portable["red"])
    h, w, c = red.entrada
    calibracion = np.load(ruta_cal)
    if r["tipo"] == "imagen":                                                       # X: lo que recibe la red
        X = calibracion["pixeles"].astype(np.float32).reshape(-1, h, w, c) * np.float32(r["escala"]) + \
            np.float32(r["desplazamiento"])
    else:                                                                           # sonido: espectros ya calculados
        X = calibracion["rasgos"].astype(np.float32).reshape(-1, h, w, c)
    modelo = a_onnx({"nodos": red.nodos}, [h, w, c], len(portable["clases"]))

    import onnx
    import onnxruntime as ort

    onnx.save(modelo, salida / "modelo.onnx")
    sesion = ort.InferenceSession(str(salida / "modelo.onnx"), providers=["CPUExecutionProvider"])
    Xc = np.ascontiguousarray(X.transpose(0, 3, 1, 2))
    onnx_sal = np.concatenate([sesion.run(None, {"entrada": Xc[i:i + 1]})[0] for i in range(len(Xc))])
    ref = np.stack([red(x) for x in X])
    diferencia = float(np.abs(onnx_sal - ref).max())
    if diferencia > 1e-3:
        raise SystemExit(f"la red en ONNX no da lo mismo que la plataforma (diferencia {diferencia:.4f})")

    import torch

    _esp_ppq()
    from esp_ppq import QuantizationSettingFactory
    from esp_ppq.api import espdl_quantize_onnx
    from esp_ppq.executor import TorchExecutor

    from esp_ppq.api import get_target_platform

    tensores = [torch.from_numpy(Xc[i]) for i in range(len(Xc))]
    profundas = [n.name for n in modelo.graph.node if n.name.startswith("dwconv_")]

    def cuantizar(mixto: bool):
        ajustes = QuantizationSettingFactory.espdl_setting()
        if bits == 8:
            # Igualar capas consecutivas reparte mejor los rangos de los pesos.
            ajustes.equalization = True
            ajustes.equalization_setting.iterations = 4
            ajustes.equalization_setting.value_threshold = 0.5
            ajustes.equalization_setting.opt_level = 2
        if mixto:
            # Las convoluciones en profundidad (MobileNet) son las que más pierden con 8 bits por tensor
            # (ESP32-S3): se dejan en 16 bits y el resto en 8.
            for nombre in profundas:
                ajustes.dispatching_table.append(nombre, get_target_platform(objetivo, 16))
        cargador = torch.utils.data.DataLoader(tensores, batch_size=1, shuffle=False)
        grafo = espdl_quantize_onnx(
            onnx_import_file=str(salida / "modelo.onnx"), espdl_export_file=str(salida / "modelo.espdl"),
            calib_dataloader=cargador, calib_steps=len(tensores), input_shape=[1, c, h, w], target=objetivo,
            num_of_bits=bits, collate_fn=lambda b: b.to("cpu"), device="cpu", error_report=False, skip_export=False,
            export_test_values=False, verbose=0, setting=ajustes)
        ejecutor = TorchExecutor(graph=grafo, device="cpu")
        q = np.concatenate([ejecutor.forward(inputs=t.unsqueeze(0))[0].detach().numpy().reshape(1, -1)
                            for t in tensores])
        return q, float((q.argmax(1) == ref.argmax(1)).mean())

    onnx.save(modelo, salida / "modelo.onnx")            # esp-ppq lo reescribe: se parte del original
    q, coinciden = cuantizar(False)
    mixto = False
    if bits == 8 and coinciden < MINIMO_COINCIDEN and profundas:
        onnx.save(modelo, salida / "modelo.onnx")
        q2, coinciden2 = cuantizar(True)
        if coinciden2 > coinciden:
            q, coinciden, mixto = q2, coinciden2, True
        else:                                             # se queda el de 8 bits: volver a exportarlo
            onnx.save(modelo, salida / "modelo.onnx")
            q, coinciden = cuantizar(False)
    onnx.save(modelo, salida / "modelo.onnx")
    informe = {"entrada": [h, w, c], "diferencia_onnx": diferencia, "bits": bits, "mixto": mixto,
               "softmax": red.nodos[-1].get("act") == "softmax", "coinciden": coinciden,
               "imagenes": len(tensores), "diferencia": float(np.abs(q - ref).max()), "bytes": (salida / "modelo.espdl").stat().st_size}
    (salida / "informe.json").write_text(json.dumps(informe, indent=1))
    print(json.dumps(informe))


if __name__ == "__main__":
    main()
