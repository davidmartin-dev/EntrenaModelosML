// node prueba_js.js entrada.wav salida.txt
const fs = require("fs");
const path = require("path");
const { logMel } = require("./log_mel.js");

const C = JSON.parse(fs.readFileSync(path.join(__dirname, "mel_constantes.json")));
const buf = fs.readFileSync(process.argv[2]);
const audio = new Int16Array(buf.buffer.slice(buf.byteOffset + 44, buf.byteOffset + 44 + 32000));
const s = logMel(audio, C);
const filas = [];
for (let t = 0; t < C.tramas; t++) {
  filas.push(Array.from(s.slice(t * C.bandas, (t + 1) * C.bandas), (v) => v.toPrecision(7)).join(" "));
}
fs.writeFileSync(process.argv[3], filas.join("\n") + "\n");
