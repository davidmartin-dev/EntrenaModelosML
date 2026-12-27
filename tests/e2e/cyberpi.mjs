// Ventana «Registrar con CyberPi», lector del cable (puerto simulado) y entrenamiento con el CSV.
// Servidor vacío en el puerto 8060, con trabajadores. Deja en SALIDA (por defecto, /tmp) las descargas y las capturas.
import { chromium } from "playwright";
import { readFileSync } from "node:fs";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const csvReal = process.argv[2];      // opcional: un CSV grabado con una placa
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.on("pageerror", (e) => console.log("PAGEERROR", e.message, e.stack));
p.on("console", (m) => m.type() === "error" && console.log("CONSOLE", m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (m, r, data) => { const x = await ctx.request.fetch(url + r, { method: m, data, headers: H }); return x.status() === 204 ? null : x.json(); };
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/admin/docentes", { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await api("POST", "/api/grupos", { nombre: "G" });
await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Sala", clave: "numeros1", tipo: "numeros" });
await api("DELETE", "/api/sesion");
await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Sala");
await p.locator("#f-entrar [name=clave]").fill("numeros1");
await p.locator("#f-entrar [type=submit]").click();
const abrir = async () => { await p.locator("#b-cyberpi").click(); await p.locator("dialog[open] .microbit").waitFor(); };
const cerrar = async () => { await p.locator("#dialogo-aceptar").click(); await p.locator("dialog[open]").waitFor({ state: "hidden" }); };
await abrir();
console.log("sin clases, desactivado:", await p.locator("[data-descarga=programa]").isDisabled());
await cerrar();
const campo = p.locator("#nueva-clase");
for (const c of ["abierto", "tapado", "lejos"]) { await campo.fill(c); await campo.press("Enter"); await p.locator("#lista-clases").getByText(c).waitFor(); }
await abrir();
await p.locator("[name=sensor][value=acelerometro]").uncheck();
for (const s of ["distancia", "luz", "gas"]) await p.locator(`[name=sensor][value=${s}]`).check();
await p.locator("[data-sensor=distancia]").fill("9");
console.log("nueve sensores iguales, desactivado:", await p.locator("[data-descarga=programa]").isDisabled());
await p.locator("[data-sensor=distancia]").fill("2");
console.log(await p.locator("[data-parte=columnas]").innerText());
const bajar = async (pagina, boton) => {
  const [d] = await Promise.all([pagina.waitForEvent("download"), pagina.locator(boton).click()]);
  await d.saveAs(`${salida}/${d.suggestedFilename()}`);
  console.log("→", d.suggestedFilename());
  return `${salida}/${d.suggestedFilename()}`;
};
await bajar(p, "[data-descarga=programa]");
const lector = await bajar(p, "[data-descarga=lector]");
await p.waitForTimeout(400);
await p.screenshot({ path: `${salida}/cyberpi.png` });
await p.setViewportSize({ width: 390, height: 800 });
await p.screenshot({ path: `${salida}/cyberpi-movil.png` });
await cerrar();
console.log("la página cabe en el móvil:", await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
await p.setViewportSize({ width: 1200, height: 900 });

// Lector: la placa se reinicia a mitad (dos bloques), pierde una línea y la reenvía. Hay ruido entre medias.
const l = await ctx.newPage();
l.on("pageerror", (e) => console.log("PAGEERROR", e.message));
await l.goto(`file://${lector}`);
console.log("contexto seguro y Web Serial:", await l.evaluate(() => isSecureContext && !!navigator.serial));
const filas = csvReal ? readFileSync(csvReal, "utf8").trim().split(/\r?\n/)
  : ["clase,distancia,distancia_2,luz,gas", ...Array.from({ length: 30 }, (_, i) => `${["abierto", "tapado", "lejos"][i % 3]},${180 + i / 4},0,${[90, 2, 40][i % 3] + (i % 7)},0`)];
const envio = (id, x) => x.map((y, i) => `EMML|${id}|${i}|${y}\r\n`);
const uno = envio("a1", filas.slice(0, 11)), dos = envio("b2", [filas[0], ...filas.slice(11)]);
const total = filas.length - 11;
const texto = ["\u0003\u00ffarranque\r\n", ...uno, "EMML|a1|FIN|10\r\n", "\u0000basura", ...dos.filter((_, i) => i !== 3), `EMML|b2|FIN|${total}\r\n`];
await l.evaluate((trozos) => {
  let control;
  const readable = new ReadableStream({ start(c) { control = c; } });
  window.recibir = (t) => { const x = new TextEncoder().encode(t); for (let i = 0; i < x.length; i += 37) control.enqueue(x.slice(i, i + 37)); };
  window.cortar = () => control.close();
  Object.defineProperty(navigator, "serial", { value: { requestPort: async () => ({ open: async () => {}, close: async () => {}, readable }) } });
  window.trozos = trozos.join("");
}, texto);
await l.locator("#conectar").click();
await l.evaluate(() => recibir(trozos));
await l.locator("#aviso").waitFor();
console.log("aviso:", await l.locator("#aviso").innerText());
await l.evaluate((t) => recibir(t), [...dos, `EMML|b2|FIN|${total}\r\n`].join(""));
await l.locator("#aviso").waitFor({ state: "hidden" });
console.log(await l.locator("#estado").innerText(), "|", (await l.locator("#cuenta").innerText()).replace(/\s+/g, " "));
await l.screenshot({ path: `${salida}/cyberpi-lector.png`, fullPage: true });
const csv = await bajar(l, "#guardar");
console.log("CSV igual:", readFileSync(csv, "utf8") === filas.join("\n") + "\n");
await l.evaluate(() => cortar());
await l.waitForTimeout(200);
console.log("al cortar:", await l.locator("#estado").innerText(), "| se puede volver a conectar:", await l.locator("#conectar").isEnabled());

await p.locator("#i-importar").setInputFiles(csv);
await p.waitForTimeout(1200);
console.log("clases:", (await p.locator("#lista-clases").innerText()).replace(/\s+/g, " "), "|", await p.locator("#columnas").innerText());
const { proyecto } = await api("GET", "/api/sesion");
const base = `/api/proyectos/${proyecto.id}`;
const algoritmos = await api("GET", `${base}/algoritmos`);
const lista = algoritmos.algoritmos ?? algoritmos;
const elegido = lista.find((x) => /arbol|bosque/.test(x.id)) ?? lista[0];
console.log("algoritmo:", elegido.id, JSON.stringify(await api("POST", `${base}/entrenar`, { modulo_id: elegido.id, parametros: {} })).slice(0, 160));
for (let i = 0; i < 30; i++) {
  await p.waitForTimeout(500);
  const r = await api("GET", `${base}/trabajos`);
  const x = (r.trabajos ?? r)[0];
  if (x && !["en_cola", "ejecutando"].includes(x.estado)) { console.log("trabajo:", x.estado, x.mensaje); break; }
}
await b.close();
