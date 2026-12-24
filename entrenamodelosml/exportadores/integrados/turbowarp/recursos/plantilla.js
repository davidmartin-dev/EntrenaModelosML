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

  // Fila de números desde una lista de Scratch (del objeto o del escenario) o desde un texto.
  function filaDeLista(target, nombre) {
    const lista = target.lookupVariableByNameAndType(String(nombre), "list");
    if (!lista) throw new Error(T.sin_lista + " " + nombre);
    return lista.value.map((v) => Number(String(v).trim().replace(",", ".")));
  }

  function reconocerFila(fila) {
    try {
      return reconocer(fila);
    } catch (e) {
      console.warn("EntrenaModelosML:", e.message);
      ultima = { clase: "", confianza: 0, confianzas: {} };
      return ultima;
    }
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

  // Imagen desde una dirección (data:image/... que dan otras extensiones, o una URL con CORS).
  function imagenDeDireccion(url) {
    return new Promise((resolver) => {
      const img = new Image();
      img.crossOrigin = "anonymous";
      img.onload = () => { try { resolver(CapturaEMML.imagenDe(img)); } catch (e) { resolver(null); } };
      img.onerror = () => resolver(null);
      img.src = String(url);
    });
  }

  // Lo que se ve en el escenario: fondo, objetos y la cámara si está encendida.
  function imagenDelEscenario() {
    const render = Scratch.vm.renderer;
    if (!render) return Promise.resolve(null);
    return new Promise((resolver) => {
      render.requestSnapshot((url) => imagenDeDireccion(url).then(resolver));
      Scratch.vm.runtime.requestRedraw && Scratch.vm.runtime.requestRedraw();
    });
  }

  // Sonidos del objeto (grabados con el editor de sonidos de TurboWarp o subidos).
  function buscarSonido(target, nombre) {
    const sonidos = target.getSounds ? target.getSounds() : target.sprite.sounds;
    const n = Number(nombre);
    let s = sonidos.find((x) => x.name === String(nombre));
    if (!s && Number.isInteger(n) && n >= 1 && n <= sonidos.length) s = sonidos[n - 1];
    return s || null;
  }

  async function sonidoDelObjeto(target, nombre) {
    const s = buscarSonido(target, nombre);
    if (!s || !s.asset || !s.asset.data) return null;
    return CapturaEMML.leerSonido(new Blob([s.asset.data]));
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
      } else if (TIPO === "numeros") {
        const defecto = modelo.entrada.columnas.map(() => "0").join(", ");
        bloques.push(
          { opcode: "reconocerLista", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_lista,
            arguments: { LISTA: { type: Scratch.ArgumentType.STRING, menu: "listas" } } },
          { opcode: "claseDeNumeros", blockType: Scratch.BlockType.REPORTER, text: T.clase_de_numeros,
            arguments: { NUMEROS: { type: Scratch.ArgumentType.STRING, defaultValue: defecto } } },
          { opcode: "reconocerNumeros", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_numeros,
            arguments: { NUMEROS: { type: Scratch.ArgumentType.STRING, defaultValue: defecto } } },
          { opcode: "columnas", blockType: Scratch.BlockType.REPORTER, text: T.columnas });
      } else if (TIPO === "imagen") {
        bloques.push(
          { opcode: "camara", blockType: Scratch.BlockType.COMMAND, text: T.camara,
            arguments: { ESTADO: { type: Scratch.ArgumentType.STRING, menu: "estados", defaultValue: "on" } } },
          { opcode: "reconocerCamara", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_camara },
          { opcode: "reconocerDisfraz", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_disfraz },
          { opcode: "reconocerEscenario", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_escenario },
          { opcode: "reconocerImagen", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_imagen,
            arguments: { IMAGEN: { type: Scratch.ArgumentType.STRING, defaultValue: "data:image/png;base64,..." } } });
      } else {
        bloques.push(
          { opcode: "escucharSegundo", blockType: Scratch.BlockType.COMMAND, text: T.escuchar_segundo },
          { opcode: "escucharSinParar", blockType: Scratch.BlockType.COMMAND, text: T.escuchar_sin_parar,
            arguments: { ESTADO: { type: Scratch.ArgumentType.STRING, menu: "estados", defaultValue: "on" } } },
          { opcode: "reconocerSonido", blockType: Scratch.BlockType.COMMAND, text: T.reconocer_sonido,
            arguments: { SONIDO: { type: Scratch.ArgumentType.STRING, menu: "sonidos" } } });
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
          sonidos: { acceptReporters: true, items: "menuSonidos" },
          listas: { acceptReporters: true, items: "menuListas" },
          estados: { acceptReporters: false, items: [{ text: T.encender, value: "on" }, { text: T.apagar, value: "off" }] },
        },
      };
    }

    menuSonidos() {
      const objeto = Scratch.vm.editingTarget || Scratch.vm.runtime.getEditingTarget?.();
      const sonidos = objeto ? (objeto.getSounds ? objeto.getSounds() : objeto.sprite.sounds) : [];
      return sonidos.length ? sonidos.map((s) => s.name) : [""];
    }

    menuListas() {
      const nombres = new Set();
      const objeto = Scratch.vm.editingTarget;
      for (const t of [objeto, Scratch.vm.runtime.getTargetForStage()]) {
        if (!t) continue;
        for (const v of Object.values(t.variables)) if (v.type === "list") nombres.add(v.name);
      }
      return nombres.size ? Array.from(nombres) : [""];
    }

    reconocerLista({ LISTA }, util) {
      try {
        reconocer(filaDeLista(util.target, LISTA));
      } catch (e) {
        console.warn("EntrenaModelosML:", e.message);
      }
    }

    claseDeNumeros({ NUMEROS }) { return reconocerFila(String(NUMEROS)).clase; }
    reconocerNumeros({ NUMEROS }) { reconocerFila(String(NUMEROS)); }
    columnas() { return modelo.entrada.columnas.join(", "); }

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

    async reconocerEscenario() {
      const datos = await imagenDelEscenario();
      if (datos) reconocer(datos);
    }

    async reconocerImagen({ IMAGEN }) {
      const datos = await imagenDeDireccion(IMAGEN);
      if (datos) reconocer(datos);
    }

    async reconocerSonido({ SONIDO }, util) {
      try {
        const datos = await sonidoDelObjeto(util.target, SONIDO);
        if (datos) reconocer(datos);
      } catch (e) {
        console.warn("EntrenaModelosML:", e);
      }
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
  extension._pruebas = { modelo, reconocer, sonidoDelObjeto };   // para las pruebas automáticas
  Scratch.extensions.register(extension);
})(Scratch);
