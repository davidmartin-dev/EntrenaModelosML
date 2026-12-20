// EntrenaModelosML: extensión de TurboWarp generada para el proyecto "__NOMBRE__".
// Cárgala en TurboWarp con Extensión > Extensión personalizada > Archivo,
// y marca "Ejecutar extensión sin sandbox". Funciona sin conexión: el motor
// TensorFlow.js y el modelo van incluidos en este archivo.
// Licencia MIT. TensorFlow.js: Apache-2.0.

/* __TFJS__ */

(function (Scratch) {
  "use strict";
  if (!Scratch.extensions.unsandboxed) {
    throw new Error("Esta extensión debe cargarse sin sandbox (marca la casilla al cargarla).");
  }

  const MODELO = /* __MODELO__ */ null;     // { clases, W, b }
  const BASE = /* __BASE__ */ null;         // { topologia, pesos (base64), especificacion }
  const LADO = 224;

  let base = null;
  let cargando = null;
  let ultima = { clase: "", confianzas: {} };

  function cargarBase() {
    if (!cargando) {
      cargando = (async () => {
        const binario = atob(BASE.pesos);
        const bytes = new Uint8Array(binario.length);
        for (let i = 0; i < binario.length; i++) bytes[i] = binario.charCodeAt(i);
        base = await tf.loadLayersModel(tf.io.fromMemory({
          modelTopology: BASE.topologia, weightSpecs: BASE.especificacion, weightData: bytes.buffer,
        }));
      })();
    }
    return cargando;
  }

  // rgba: Uint8ClampedArray/Uint8Array de ancho*alto*4 (ImageData.data)
  function clasificarRGBA(rgba, ancho, alto) {
    const probs = tf.tidy(() => {
      let t = tf.tensor3d(Int32Array.from(rgba), [alto, ancho, 4]).slice([0, 0, 0], [alto, ancho, 3]).toFloat();
      const lado = Math.min(ancho, alto);   // recorte cuadrado centrado
      t = t.slice([Math.floor((alto - lado) / 2), Math.floor((ancho - lado) / 2), 0], [lado, lado, 3]);
      if (lado !== LADO) t = tf.image.resizeBilinear(t, [LADO, LADO]);
      t = t.div(127.5).sub(1).expandDims(0);
      const emb = base.predict(t).mean([1, 2]);
      return tf.softmax(emb.matMul(tf.tensor2d(MODELO.W)).add(tf.tensor1d(MODELO.b))).dataSync();
    });
    const confianzas = {};
    let mejor = 0;
    MODELO.clases.forEach((c, i) => {
      confianzas[c] = probs[i];
      if (probs[i] > probs[mejor]) mejor = i;
    });
    ultima = { clase: MODELO.clases[mejor], confianzas };
    return ultima;
  }

  class EntrenaModelosML {
    getInfo() {
      return {
        id: "entrenamodelosml__ID__",
        name: "__NOMBRE__",
        color1: "#2f7d6d",
        blocks: [
          { opcode: "camara", blockType: Scratch.BlockType.COMMAND, text: "cámara [ESTADO]",
            arguments: { ESTADO: { type: Scratch.ArgumentType.STRING, menu: "estados", defaultValue: "encender" } } },
          { opcode: "clasificarCamara", blockType: Scratch.BlockType.COMMAND, text: "reconocer imagen de la cámara" },
          { opcode: "clase", blockType: Scratch.BlockType.REPORTER, text: "clase reconocida" },
          { opcode: "confianza", blockType: Scratch.BlockType.REPORTER, text: "confianza de [CLASE] (%)",
            arguments: { CLASE: { type: Scratch.ArgumentType.STRING, menu: "clases", defaultValue: MODELO.clases[0] } } },
          { opcode: "esClase", blockType: Scratch.BlockType.BOOLEAN, text: "¿es [CLASE]?",
            arguments: { CLASE: { type: Scratch.ArgumentType.STRING, menu: "clases", defaultValue: MODELO.clases[0] } } },
          { opcode: "cuandoClase", blockType: Scratch.BlockType.HAT, isEdgeActivated: true, text: "cuando se reconozca [CLASE]",
            arguments: { CLASE: { type: Scratch.ArgumentType.STRING, menu: "clases", defaultValue: MODELO.clases[0] } } },
        ],
        menus: {
          clases: { acceptReporters: true, items: MODELO.clases },
          estados: { acceptReporters: false, items: ["encender", "apagar"] },
        },
      };
    }

    camara({ ESTADO }) {
      const video = Scratch.vm.runtime.ioDevices.video;
      if (ESTADO === "apagar") video.disableVideo();
      else video.enableVideo();
    }

    async clasificarCamara() {
      await cargarBase();
      const frame = Scratch.vm.runtime.ioDevices.video.getFrame({ format: "image-data", dimensions: [480, 360] });
      if (!frame) return;
      clasificarRGBA(frame.data, frame.width, frame.height);
    }

    clase() { return ultima.clase; }
    confianza({ CLASE }) { return Math.round(1000 * (ultima.confianzas[CLASE] ?? 0)) / 10; }
    esClase({ CLASE }) { return ultima.clase === CLASE; }
    cuandoClase({ CLASE }) { return ultima.clase === CLASE; }
  }

  const instancia = new EntrenaModelosML();
  instancia._pruebas = { cargarBase, clasificarRGBA };  // usado por las pruebas automáticas
  Scratch.extensions.register(instancia);
})(Scratch);
