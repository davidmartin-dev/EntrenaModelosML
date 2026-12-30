// micro:bit simulada para probar los programas de MakeCode: node placa.mjs <proyecto.json> <flash.json> <guion.json>
// El tiempo es ficticio: una pausa lo adelanta y, de paso, cumple lo que toca del guion ([ms, qué, valor]).
// Necesita un Node que sepa quitar los tipos de TypeScript (22.13 o posterior).
import { stripTypeScriptTypes } from "node:module";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
const [archivos, memoria, guion] = process.argv.slice(2);
const F = JSON.parse(readFileSync(archivos, "utf8")), G = JSON.parse(readFileSync(guion, "utf8"));
const flash = existsSync(memoria) ? JSON.parse(readFileSync(memoria, "utf8")) : { filas: [], cabecera: [] };
const capacidad = Number(process.env.CAPACIDAD ?? 100000);
let ahora = 0, us = 0, entrada = "", alRecibir, pantalla = "", salida = "";
const analogico = { P0: 100, P1: 200, P2: 300 }, digital = {}, sinResistencia = new Set(), pulsar = {};
const eje = { X: 10, Y: 20, Z: -1000, Strength: 1000 };
let eco = 50, fila = null, trozo = "";
class Fin extends Error {}
const error = (x) => { salida += `ERROR ${x}\n`; };
const hacer = { analogico: ([p, v]) => { analogico[p] = v; }, digital: ([p, v]) => { digital[p] = v; }, eco: (v) => { eco = v; }, eje: (v) => Object.assign(eje, v),
  boton: (b) => pulsar[b]?.(), orden: (o) => { entrada += o + "\n"; alRecibir?.(); }, trozo: (o) => { entrada += o; if (o.includes("\n")) alRecibir?.(); }, fin: () => { throw new Fin(); } };
const pausa = (ms) => {
  const hasta = ahora + ms;
  while (G.length && G[0][0] <= hasta) { const [cuando, que, valor] = G.shift(); ahora = Math.max(ahora, cuando); hacer[que](valor); }
  ahora = Math.max(ahora, hasta);
};
const nombres = (lista) => Object.fromEntries(lista.map((x) => [x, x]));
const basic = { pause: pausa, clearScreen: () => { salida += "PANTALLA\n"; }, showNumber: (n) => { pantalla = String(n); salida += `PANTALLA ${n}\n`; }, showIcon: (i, ms = 600) => { pantalla = i; salida += `PANTALLA ${i}\n`; pausa(ms); }, showString: (t) => { salida += `PANTALLA ${t}\n`; } };
const led = { toggle() {} };
const control = { millis: () => ahora, micros: () => ahora * 1000 + us, waitMicros: (n) => { us += n; }, inBackground: (f) => { if (enMarcha) f(); else fondo.push(f); } };
const fondo = [];
let enMarcha = false;    // con el programa en marcha, lo que se lanza aparte se hace en el momento
const input = { onButtonPressed: (b, f) => { pulsar[b] = f; }, acceleration: (d) => eje[d], soundLevel: () => 40, lightLevel: () => 90, temperature: () => 21, magneticForce: () => 12.4, logoIsPressed: () => false, buttonIsPressed: () => false };
const pins = {
  analogReadPin: (p) => (p in analogico ? analogico[p] : error(`analógico en ${p}`)),
  digitalReadPin: (p) => { if (!sinResistencia.has(p)) error(`${p} con resistencia`); return digital[p] ?? 0; },
  digitalWritePin: (p, v) => { salida += `PIN ${p} ${v}\n`; }, setAudioPin: (p) => { salida += `SONIDO ${p}\n`; }, setAudioPinEnabled: (x) => { salida += `SONIDO ${x}\n`; },
  createBuffer: (n) => new Uint8Array(n), i2cWriteBuffer: (a, b) => { salida += `I2C ${a} ${[...b]}\n`; }, setPull: (p, r) => { if (r === "PullNone") sinResistencia.add(p); }, pulseIn: () => eco * 58,
};
const serial = { setRxBufferSize() {}, onDataReceived: (_, f) => { alRecibir = f; }, readString: () => { const x = entrada; entrada = ""; return x; },
  writeString: (t) => { trozo += t; const l = trozo.split("\n"); trozo = l.pop(); for (const x of l) salida += x + "\n"; } };
const flashlog = {
  setTimeStamp() {}, setSerialMirroring() {}, beginRow() { fila = {}; return 0; },
  logData(c, v) { fila[c] = v; return 0; },
  endRow() {
    if (Object.keys(fila).join() !== flash.cabecera.join()) {
      flash.cabecera = Object.keys(fila);
      flash.filas.push(flash.cabecera.join(","));
    }
    const texto = flash.cabecera.map((c) => fila[c]).join(",");
    if (!texto.replaceAll(",", "")) return 0;
    if (flash.filas.join("\n").length + texto.length > capacidad) return -1012;
    flash.filas.push(texto);
    return 0;
  },
  clear() { flash.filas = []; flash.cabecera = []; }, getNumberOfRows: () => flash.filas.length,
  getRows(n, cuantas) { const x = flash.filas.slice(n, n + cuantas).join("\n"); if (x.length > 1200) error(`${x.length} letras de golpe: no caben en la pila`); return x; },
};
const music = { playTone: (_, ms) => { salida += "PITIDO\n"; pausa(ms); } };
const light = { sendWS2812Buffer: (b, p) => { salida += `TIRA ${p} ${b.length} ${[...b.slice(0, 3)]} ${b.filter((x) => x).length}\n`; } };
Object.assign(Math, { idiv: (a, b) => Math.trunc(a / b), randomRange: (a, b) => a + Math.floor(Math.random() * (b - a + 1)) });
const entorno = { basic, led, control, input, pins, serial, flashlog, music, light, Button: nombres(["A", "B", "AB"]), IconNames: nombres(["Yes", "No", "Skull", "SmallDiamond"]),
  Dimension: nombres(["X", "Y", "Z", "Strength"]), AnalogPin: nombres(["P0", "P1", "P2"]), DigitalPin: nombres(["P0", "P1", "P2", "P8", "P13", "P14", "P15", "P16"]),
  PinPullMode: nombres(["PullNone"]), PulseValue: nombres(["High"]), FlashLogTimeStampFormat: nombres(["None"]) };
const orden = JSON.parse(F["pxt.json"]).files.filter((x) => x.endsWith(".ts"));
const js = stripTypeScriptTypes(orden.map((x) => F[x]).join("\n"), { mode: "transform" });
try {
  new Function(...Object.keys(entorno), js)(...Object.values(entorno));
  enMarcha = true;
  for (const f of fondo) f();
} catch (e) {
  if (!(e instanceof Fin)) error(e.stack);
}
writeFileSync(memoria, JSON.stringify(flash));
process.stdout.write(salida);
