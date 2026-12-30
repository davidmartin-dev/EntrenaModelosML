// Columna «Recursos» de los proyectos de un grupo (dos filas) y traducciones al día tras actualizar.
// Uso: node columna_recursos.mjs URL CARPETA_CAPTURAS [CARPETA_LOCALES]   (servidor con la base de datos vacía)
// Con CARPETA_LOCALES (la que sirve ese servidor, siempre una copia: se modifica es.json) simula una actualización.
import { chromium } from "playwright";
import { readFileSync, utimesSync, writeFileSync } from "node:fs";
const CSV = new URL("../../ejemplos/numeros_movimiento/", import.meta.url);
const [url, salida, locales] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
const errores = [];
let fallos = 0;
const comprobar = (condicion, texto) => { console.log(`${condicion ? "✓" : "✗"} ${texto}`); if (!condicion) fallos++; };
const api = async (metodo, ruta, data) => {
  const r = await ctx.request.fetch(`${url}${ruta}`, { method: metodo, data, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/grupos", { nombre: "3º ESO A" });  // con otro grupo sale también «Mover»
const g = await api("POST", "/api/grupos", { nombre: "2º ESO B" });
const crear = (nombre, tipo) => api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "clave1234", tipo });
const numeros = await crear("Movimiento", "numeros");
for (const nombre of ["quieto", "andando"]) {
  const c = await api("POST", `/api/proyectos/${numeros.id}/clases`, { nombre });
  await api("POST", `/api/proyectos/${numeros.id}/clases/${c.id}/frases`, { texto: readFileSync(new URL(`${nombre}.csv`, CSV), "utf8") });
}
const frases = await crear("Frases", "texto");
const clase = await api("POST", `/api/proyectos/${frases.id}/clases`, { nombre: "animales" });
await api("POST", `/api/proyectos/${frases.id}/clases/${clase.id}/frases`, { texto: "un gato\nun perro\nun pez" });
await crear("Vacío", "imagen");

const abrir = async () => {
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errores.push(e.message));
  p.on("console", (m) => m.type() === "error" && errores.push(m.text()));
  await p.goto(`${url}/#/docente`);
  await p.locator("#lista-grupos button", { hasText: "2º ESO B" }).click();
  await p.locator("td.recursos").first().waitFor();
  return p;
};
const filas = async (p, nombre) => (await p.locator("tr", { hasText: nombre }).locator("td.recursos").innerText()).split("\n");

if (locales) {
  // La versión anterior no tenía el texto; su archivo es antiguo y el navegador lo guarda.
  const archivo = `${locales}/es.json`, nuevo = readFileSync(archivo, "utf8");
  const viejo = JSON.parse(nuevo);
  delete viejo["recursos.numeros_n"];
  writeFileSync(archivo, JSON.stringify(viejo));
  utimesSync(archivo, new Date("2026-01-01"), new Date("2026-01-01"));
  const antes = await abrir();
  comprobar((await filas(antes, "Movimiento"))[0] === "recursos.numeros_n", "con las traducciones anteriores sale la clave");
  await antes.close();
  writeFileSync(archivo, nuevo);
}
const p = await abrir();
for (const [nombre, recuento] of [["Movimiento", /^\d+ filas de números$/], ["Frases", /^3 textos$/], ["Vacío", /^sin datos$/]]) {
  const f = await filas(p, nombre);
  comprobar(f.length === 2 && recuento.test(f[0]) && /^[\d.,]+ (KB|MB)$/.test(f[1]), `${nombre}: ${f.join(" / ")}`);
}
const tapado = await p.locator("td.recursos").evaluateAll((celdas) => celdas.some((c) => c.getBoundingClientRect().right > c.nextElementSibling.getBoundingClientRect().left + 1));
comprobar(!tapado, "las acciones no tapan la columna");
await p.locator(".tabla-desplazable", { has: p.locator("td.recursos") }).screenshot({ path: `${salida}/columna-recursos.png` });
comprobar(!errores.length, `sin errores de consola ${errores.join(" | ")}`);
await b.close();
process.exit(fallos ? 1 : 0);
