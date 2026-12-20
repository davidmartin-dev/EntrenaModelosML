// Carga la extensión generada con un objeto Scratch simulado y clasifica
// imágenes RGBA en crudo. Escribe las probabilidades en JSON.
// Uso: node probar_en_node.js extension.js imagenes.json salida.json
const fs = require("fs");

const [ruta, rutaImgs, rutaSalida] = process.argv.slice(2);
let instancia = null;
const Scratch = {
  extensions: { unsandboxed: true, register: (x) => { instancia = x; } },
  BlockType: { COMMAND: "command", REPORTER: "reporter", BOOLEAN: "Boolean", HAT: "hat" },
  ArgumentType: { STRING: "string", NUMBER: "number" },
  vm: { runtime: { ioDevices: { video: {} } } },
};
globalThis.Scratch = Scratch;
globalThis.require = require;  // TensorFlow.js detecta Node y pide módulos propios
const t0 = Date.now();
// Como en TurboWarp sin sandbox: el código se ejecuta en el ámbito global.
new Function(fs.readFileSync(ruta, "utf8"))();
const info = instancia.getInfo();

(async () => {
  await instancia._pruebas.cargarBase();
  const tCarga = Date.now() - t0;
  const imgs = JSON.parse(fs.readFileSync(rutaImgs));
  const res = [];
  const t1 = Date.now();
  for (const im of imgs) {
    const rgba = Buffer.from(im.rgba, "base64");
    const r = instancia._pruebas.clasificarRGBA(rgba, im.ancho, im.alto);
    res.push(info.menus.clases.items.map((c) => r.confianzas[c]));
  }
  const tMedio = (Date.now() - t1) / imgs.length;
  fs.writeFileSync(rutaSalida, JSON.stringify({ probs: res, carga_ms: tCarga, ms_por_imagen: tMedio,
    bloques: info.blocks.map((b) => b.text) }));
})();
