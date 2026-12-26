// Palabras propias para micro:bit V2: instalar los dos .zip, grabar y subir por palabras, entrenar, probar y descargar.
// Servidor vacío con trabajadores y TensorFlow en el puerto 8060. «palabra.wav»: una palabra repetida 12 veces o más, con
// silencios. Uso: SALIDA=capturas node microbit_palabras.mjs audio_palabras.zip microbit_palabras.zip palabra.wav otras.wav
import { chromium } from "playwright";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const [, , zip, zipExportador, palabra, otras] = process.argv;
const b = await chromium.launch({ args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream",
  `--use-file-for-fake-audio-capture=${resolve(palabra)}`] });
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1200, height: 950 }, deviceScaleFactor: 2, permissions: ["microphone"] });
const p = await ctx.newPage();
p.on("pageerror", (e) => console.log("PAGEERROR", e.message, e.stack));
p.on("console", (m) => m.type() === "error" && console.log("CONSOLE", m.text()));
const comprobar = (cond, texto) => { if (!cond) throw new Error(`Falla: ${texto}`); console.log(`✓ ${texto}`); };
const H = { "X-EntrenaModelosML": "1" };
const api = async (m, r, data) => { const x = await ctx.request.fetch(url + r, { method: m, headers: H, ...data }); return x.status() === 204 ? null : x.json(); };
const archivo = (ruta) => ({ name: ruta.split("/").pop(), mimeType: "application/zip", buffer: readFileSync(ruta) });
await api("POST", "/api/instalacion/admin", { data: { usuario: "admin", clave: "clave-admin" } });
for (const z of [zip, zipExportador]) await api("POST", "/api/admin/paquetes", { multipart: { archivo: archivo(z), reemplazar: "false" } });
let modulo;
for (let i = 0; i < 120 && !modulo?.habilitado; i++) {
  modulo = (await api("GET", "/api/admin/modulos")).modulos.find((x) => x.id === "audio_palabras");
  await p.waitForTimeout(500);
}
comprobar(modulo?.habilitado, `módulo instalado: ${modulo?.prueba_mensaje}`);
await api("POST", "/api/admin/docentes", { data: { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" } });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { data: { usuario: "ana", clave: "clave-ana-1" } });
const g = await api("POST", "/api/grupos", { data: { nombre: "G" } });
const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { data: { nombre: "Palabras", clave: "palabras1", tipo: "audio" } });
await api("DELETE", "/api/sesion");
await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Palabras");
await p.locator("#f-entrar [name=clave]").fill("palabras1");
await p.locator("#f-entrar [type=submit]").click();

const crear = async (nombre) => {
  await p.locator("#nueva-clase").fill(nombre);
  await p.locator("#f-clase [type=submit]").click();
  await p.getByRole("heading", { level: 2, name: new RegExp(`^${nombre}`) }).waitFor();
};
const cuantos = async () => (await api("GET", `/api/proyectos/${pr.id}/clases`)).clases.map((c) => c.num_ejemplos);
// Con el micrófono: unos segundos por palabras.
await crear("abracadabra");
await p.locator("[data-captura=microfono]").click();
const boton = p.locator("dialog[open] [data-palabras]");
const texto = await boton.innerText();
await boton.click();
comprobar(await p.locator("dialog[open] [data-grabar]").isDisabled(), "mientras graba palabras, los otros botones no se pueden pulsar");
await p.waitForTimeout(9000);
await boton.click();
await p.waitForFunction(() => /[1-9]/.test(document.querySelector("dialog[open] .contador-captura")?.textContent));
await p.evaluate(() => document.getElementById("avisos")?.replaceChildren());
await p.screenshot({ path: `${salida}/grabar-palabras.png` });
comprobar(await boton.innerText() === texto, `grabado con el micrófono: ${await p.locator("dialog[open] .contador-captura").innerText()}`);
await p.locator("dialog[open] [data-cerrar]").click();
const [grabadas] = await cuantos();
comprobar(grabadas >= 2 && grabadas <= 8, "un ejemplo por palabra");
// Un archivo largo, con la casilla marcada; sigue marcada al volver a pintar la página.
await p.locator("#c-palabras").check();
await p.locator("#i-archivos").setInputFiles(palabra);
for (let i = 0; i < 60 && (await cuantos())[0] < grabadas + 12; i++) await p.waitForTimeout(500);
comprobar((await cuantos())[0] >= grabadas + 12, `subido por palabras: ${(await cuantos())[0] - grabadas}`);
await p.waitForTimeout(800);
comprobar(await p.locator("#c-palabras").isChecked(), "la casilla se queda marcada");
await p.screenshot({ path: `${salida}/clase.png` });
await crear("Otras palabras");
await p.locator("#c-palabras").uncheck();
await p.locator("#i-archivos").setInputFiles(otras);
for (let i = 0; i < 60 && !(await cuantos())[1]; i++) await p.waitForTimeout(500);

await p.getByText("2. Generar modelo").click();
await p.getByText("Palabras para micro:bit V2").first().click();
await p.waitForTimeout(700);
await p.screenshot({ path: `${salida}/algoritmo.png` });
const t = await api("POST", `/api/proyectos/${pr.id}/entrenar`, { data: { modulo_id: "audio_palabras", parametros: { duracion: "rapido" } } });
let e;
for (let i = 0; i < 160; i++) {
  e = await api("GET", `/api/trabajos/${t.id}`);
  if (["terminado", "fallido"].includes(e.estado)) break;
  await p.waitForTimeout(500);
}
comprobar(e.estado === "terminado", `entrenamiento: ${e.estado} ${e.mensaje ?? ""}`);
const [m] = await api("GET", `/api/proyectos/${pr.id}/modelos?idioma=es`);
console.log(m.metricas.exactitud, m.metricas.ejemplos_validacion, m.metricas.avisos_modulo.map((a) => "\n  - " + a.texto).join(""));
await p.reload();
await p.getByText("2. Generar modelo").click();
await p.locator("tr", { hasText: "Modelo 1" }).locator("[data-accion=ficha]").first().click();
await p.locator("dialog[open] .ficha-modelo").waitFor();
await p.screenshot({ path: `${salida}/ficha.png` });
await p.reload();
await p.getByText("4. Descargas").click();
const tarjeta = p.locator("[data-destino=microbit]");
await tarjeta.scrollIntoViewIfNeeded();
await p.screenshot({ path: `${salida}/descargas.png` });
const descarga = p.waitForEvent("download");
await tarjeta.locator("[data-accion=descargar]").click();
await (await descarga).saveAs(`${salida}/palabras.mkcd`);
comprobar(true, "proyecto de MakeCode descargado");
await b.close();
