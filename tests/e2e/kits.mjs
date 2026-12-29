// Ventana «Registrar con el kit de Arduino», lector con la placa simulada (se compila con g++) e importación del CSV.
// Servidor vacío en el puerto 8060. Deja en SALIDA (por defecto, /tmp) las descargas y las capturas. Hacen falta g++ y unzip.
import { chromium } from "playwright";
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, readFileSync, rmSync } from "node:fs";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const simulada = process.env.PLACA ?? new URL("../placa_r4", import.meta.url).pathname;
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
await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Cubo", clave: "numeros1", tipo: "numeros" });
await api("DELETE", "/api/sesion");
await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Cubo");
await p.locator("#f-entrar [name=clave]").fill("numeros1");
await p.locator("#f-entrar [type=submit]").click();
const campo = p.locator("#nueva-clase");
for (const c of ["quieto", "girar", "agitar"]) { await campo.fill(c); await campo.press("Enter"); await p.locator("#lista-clases").getByText(c).waitFor(); }
await p.locator("#b-kit-arduino").click();
await p.locator("dialog[open] .microbit").waitFor();
const pieza = (x) => p.locator(`[name=pieza][value=${x}]`);
await pieza("acelerometro").uncheck();
console.log("sin sensores, desactivado:", await p.locator("[data-descarga]").isDisabled());
for (const s of ["acelerometro", "sonido", "luz"]) await pieza(s).check();
console.log(await p.locator("[data-parte=columnas]").innerText(), "|", await p.locator("[data-parte=bibliotecas]").innerText());
const bajar = async (pagina, boton) => {
  const [d] = await Promise.all([pagina.waitForEvent("download"), pagina.locator(boton).click()]);
  await d.saveAs(`${salida}/${d.suggestedFilename()}`);
  console.log("→", d.suggestedFilename());
  return `${salida}/${d.suggestedFilename()}`;
};
const zip = await bajar(p, "[data-descarga]");
await p.waitForTimeout(400);
await p.screenshot({ path: `${salida}/kit-arduino.png` });
await p.setViewportSize({ width: 390, height: 800 });
await p.screenshot({ path: `${salida}/kit-arduino-movil.png` });
await p.locator("#dialogo-aceptar").click();
console.log("la página cabe en el móvil:", await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
await p.setViewportSize({ width: 1200, height: 900 });

const dir = `${salida}/kit`;
rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });
execFileSync("unzip", ["-q", zip, "-d", dir]);
execFileSync("g++", ["-std=gnu++17", "-O1", "-w", `-I${simulada}`, `-I${dir}/datos_kit_arduino`, `-DPROGRAMA="${dir}/datos_kit_arduino/datos_kit_arduino.ino"`,
  `${simulada}/main.cpp`, "-o", `${dir}/placa`]);
const c = await ctx.newPage();
await c.goto(`file://${dir}/conexiones.html`);
await c.screenshot({ path: `${salida}/kit-conexiones.png`, fullPage: true });
await c.close();

// El puerto del navegador se une a la entrada y la salida de la placa simulada. `perder` se come una línea.
const l = await ctx.newPage();
l.on("pageerror", (e) => console.log("PAGEERROR", e.message));
let placa, perder = false;
await l.exposeFunction("aPlaca", (t) => placa?.stdin.write(t));
await l.exposeFunction("abrir", () => {
  placa = spawn(`${dir}/placa`, ["0", "pote=100"], { env: { ...process.env, REAL: "1", FLASH: `${dir}/flash` } });
  placa.stdout.on("data", async (d) => {
    let t = d.toString();
    if (perder && /EMML\|[0-9A-F]+\|3\|/.test(t)) { t = t.replace(/EMML\|[0-9A-F]+\|3\|[^\n]*\n/, "ruido\n"); perder = false; }
    await l.evaluate((x) => recibir(x), t).catch(() => {});
  });
  placa.on("exit", () => l.evaluate(() => cortar()).catch(() => {}));
});
await l.addInitScript(() => {
  Object.defineProperty(navigator, "serial", { value: { requestPort: async () => {
    let control;
    const readable = new ReadableStream({ start(x) { control = x; } });
    const writable = new WritableStream({ write: (x) => aPlaca(new TextDecoder().decode(x)) });
    window.recibir = (t) => control.enqueue(new TextEncoder().encode(t));
    window.cortar = () => control.close();
    return { readable, writable, open: () => abrir(), close: async () => {} };
  } } });
});
await l.goto(`file://${dir}/lector.html`);
const estado = () => l.locator("#estado").innerText();
const filas = (n) => l.waitForFunction((x) => document.getElementById("estado").textContent.includes(`: ${x}.`), n, { timeout: 20000 });
await l.locator("#conectar").click();
await l.locator("#placa").waitFor();
console.log("clase por el potenciómetro:", await l.locator("#clase option:checked").innerText(), "|", await l.locator("#espacio").innerText());
await l.locator("#clase").selectOption({ label: "agitar" });
perder = true;
await l.locator("#grabar").click();
await l.getByText("Grabando «agitar»").waitFor();
await l.waitForTimeout(1500);
await l.screenshot({ path: `${salida}/kit-lector-grabando.png`, fullPage: true });
await filas(10);
await l.locator("#aviso").waitFor({ state: "hidden", timeout: 8000 });
console.log(await estado(), "(una línea perdida y recuperada:", !perder, ") | borrar sin guardar, desactivado:", await l.locator("#borrar").isDisabled());
await l.locator("#clase").selectOption({ label: "quieto" });
await l.waitForTimeout(1500);
await l.locator("#grabar").click();
await l.getByText("Grabando «quieto»").waitFor();
await l.waitForTimeout(4500);
await l.locator("#grabar").click();                 // parar a medias
await l.waitForTimeout(2500);
const antes = await estado();
await l.locator("#medida").selectOption("ruido_media");
await l.waitForTimeout(1200);
await l.screenshot({ path: `${salida}/kit-lector.png`, fullPage: true });
// Se quita el cable y se vuelve a conectar: las filas siguen en la placa y no se repiten.
placa.kill();
await l.locator("#conectar:enabled").waitFor();
console.log("al quitar el cable:", await estado());
await l.reload().catch(() => {});
await l.locator("#conectar").click();
await l.locator("#datos").waitFor();
await l.waitForTimeout(1500);
console.log("antes:", antes, "| página nueva:", await estado(), "|", (await l.locator("#cuenta").innerText()).replace(/\s+/g, " "));
const csv = await bajar(l, "#guardar");
await l.locator("#borrar:enabled").click();
await l.locator("#seguro").click();
await l.waitForTimeout(2500);
console.log("tras borrar:", await estado(), "|", await l.locator("#espacio").innerText(), "| tabla:", await l.locator("#datos").isVisible());
await l.setViewportSize({ width: 390, height: 800 });
console.log("el lector cabe en el móvil:", await l.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
placa.kill();

await p.locator("#i-importar").setInputFiles(csv);
await p.waitForTimeout(1200);
console.log("CSV:", readFileSync(csv, "utf8").split("\n").length - 2, "filas | clases:", (await p.locator("#lista-clases").innerText()).replace(/\s+/g, " "), "|", await p.locator("#columnas").innerText());
await b.close();
