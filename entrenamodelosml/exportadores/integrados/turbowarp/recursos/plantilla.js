// EntrenaModelosML: extensión de TurboWarp para el modelo «__NOMBRE__».
// /*__AYUDA__*/
// Funciona sin conexión: el modelo y el motor que lo ejecuta van dentro de este archivo.
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
(function (Scratch) {
  "use strict";
  const T = /*__TEXTOS__*/;
  if (!Scratch.extensions.unsandboxed) throw new Error(T.sin_sandbox);

/*__MOTOR__*/
/*__CAPTURA__*/

  const modelo = new EntrenaModelosML.Modelo(__MODELO__);
  const TIPO = modelo.tipo;
  const clases = modelo.clases;
  let ultima = { clase: "", confianza: 0, confianzas: {} };
  let microfono = null;
  let escuchando = false;

  function reconocer(entrada) {
    ultima = modelo.predecir(entrada);
    return ultima;
  }

  function claseValida(c) {
    return String(c);
  }

  function imagenDeDisfraz(target) {
    const disfraz = target.getCostumes()[target.currentCostume];
    if (!disfraz || !disfraz.asset) return Promise.resolve(null);
    const url = disfraz.asset.encodeDataURI();
    return new Promise((resolver) => {
      const img = new Image();
      img.onload = () => resolver(CapturaEMML.imagenDe(img));
      img.onerror = () => resolver(null);
      img.src = url;
    });
  }

  async function abrirMicrofono() {
    if (!microfono) microfono = await CapturaEMML.Microfono.abrir();
    return microfono;
  }

  function bucleEscucha() {
    if (!escuchando || !microfono) return;
    const m = microfono;
    if (m.posicion >= m.frecuencia && m.posicion - (bucleEscucha.ultima || 0) >= m.frecuencia / 2) {
      bucleEscucha.ultima = m.posicion;
      reconocer(m.ultimoSegundo());
    }
    setTimeout(bucleEscucha, 50);
  }

  const argClase = { type: Scratch.ArgumentType.STRING, menu: "clases", defaultValue: clases[0] };

  class Extension {
    getInfo() {
      const bloques = [];
      if (TIPO === "texto") {
        bloques.push(
          { opcode: "claseDeTexto", blockType: Scratch.BlockType.REPORTER, text: T.clase_de_texto,
            arguments: { TEXTO: { type: Scratch.ArgumentType.STRING, defaultValue: T.texto_defecto } } },
          { opcode: "reconocerTexto", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_texto,
            arguments: { TEXTO: { type: Scratch.ArgumentType.STRING, defaultValue: T.texto_defecto } } });
      } else if (TIPO === "imagen") {
        bloques.push(
          { opcode: "camara", blockType: Scratch.BlockType.COMMAND, text: T.camara,
            arguments: { ESTADO: { type: Scratch.ArgumentType.STRING, menu: "estados", defaultValue: "on" } } },
          { opcode: "reconocerCamara", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_camara },
          { opcode: "reconocerDisfraz", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_disfraz });
      } else {
        bloques.push(
          { opcode: "escucharSegundo", blockType: Scratch.BlockType.COMMAND, text: T.escuchar_segundo },
          { opcode: "escucharSinParar", blockType: Scratch.BlockType.COMMAND, text: T.escuchar_sin_parar,
            arguments: { ESTADO: { type: Scratch.ArgumentType.STRING, menu: "estados", defaultValue: "on" } } });
      }
      bloques.push(
        "---",
        { opcode: "clase", blockType: Scratch.BlockType.REPORTER, text: T.clase },
        { opcode: "confianza", blockType: Scratch.BlockType.REPORTER, text: T.confianza, arguments: { CLASE: argClase } },
        { opcode: "esClase", blockType: Scratch.BlockType.BOOLEAN, text: T.es_clase, arguments: { CLASE: argClase } },
        { opcode: "cuandoClase", blockType: Scratch.BlockType.HAT, isEdgeActivated: true, text: T.cuando_clase,
          arguments: { CLASE: argClase } });
      return {
        id: "__ID__",
        name: __NOMBRE_JSON__,
        color1: "#2f7d6d",
        color2: "#225c50",
        color3: "#1a473e",
        blocks: bloques,
        menus: {
          clases: { acceptReporters: true, items: clases.slice() },
          estados: { acceptReporters: false, items: [{ text: T.encender, value: "on" }, { text: T.apagar, value: "off" }] },
        },
      };
    }

    claseDeTexto({ TEXTO }) { return reconocer(String(TEXTO)).clase; }
    reconocerTexto({ TEXTO }) { reconocer(String(TEXTO)); }

    camara({ ESTADO }) {
      const video = Scratch.vm.runtime.ioDevices.video;
      if (ESTADO === "off") video.disableVideo();
      else video.enableVideo();
    }

    reconocerCamara() {
      const video = Scratch.vm.runtime.ioDevices.video;
      const cuadro = video.getFrame({ format: "image-data", dimensions: [480, 360] });
      if (cuadro) reconocer(cuadro);
    }

    async reconocerDisfraz(args, util) {
      const datos = await imagenDeDisfraz(util.target);
      if (datos) reconocer(datos);
    }

    async escucharSegundo() {
      const m = await abrirMicrofono();
      reconocer(await m.grabarSegundo());
    }

    async escucharSinParar({ ESTADO }) {
      escuchando = ESTADO !== "off";
      if (escuchando) {
        await abrirMicrofono();
        bucleEscucha();
      }
    }

    clase() { return ultima.clase; }
    confianza({ CLASE }) { return Math.round(1000 * (ultima.confianzas[claseValida(CLASE)] || 0)) / 10; }
    esClase({ CLASE }) { return ultima.clase === claseValida(CLASE); }
    cuandoClase({ CLASE }) { return ultima.clase === claseValida(CLASE); }
  }

  const extension = new Extension();
  extension._pruebas = { modelo, reconocer };   // para las pruebas automáticas
  Scratch.extensions.register(extension);
})(Scratch);
