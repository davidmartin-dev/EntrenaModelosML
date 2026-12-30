// Proyecto de números: editor, columnas, entrenamiento, ficha con árbol y Pruebas. Uso: node numeros.mjs URL ZIP CARPETA
import { chromium } from "playwright";
import { readFileSync } from "node:fs";
const [url, zip, salida] = process.argv.slice(2);
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 } });
const p = await ctx.newPage();
const errores = [];
p.on("pageerror", (e) => errores.push(e.message));
p.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (metodo, ruta, data, multipart) => {
  const r = await ctx.request.fetch(`${url}${ruta}`, multipart ? { method: metodo, multipart, headers: H } : { method: metodo, data, headers: H });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/admin/docentes", { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await api("POST", "/api/grupos", { nombre: "4º ESO Tecnología" });
const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Movimiento", clave: "movimiento", tipo: "numeros" });
const base = `/api/proyectos/${pr.id}`;
await api("POST", `${base}/importar`, null, { archivo: { name: "numeros_movimiento.zip", mimeType: "application/zip", buffer: readFileSync(zip) } });
for (const [modulo, parametros] of [["numeros_arbol", { profundidad: 3 }], ["numeros_bosque", {}]]) {
  const t = await api("POST", `${base}/entrenar`, { modulo_id: modulo, parametros });
  for (let i = 0; i < 60; i++) {
    const e = await api("GET", `/api/trabajos/${t.id}`);
    if (e.estado === "terminado") break;
    if (e.estado === "error") throw new Error(e.mensaje);
    await p.waitForTimeout(500);
  }
}
await api("DELETE", "/api/sesion");
// Alumnado
await p.goto(url);
await p.waitForSelector("#f-entrar");
await p.locator("#f-entrar [name=nombre]").fill("Movimiento");
await p.locator("#f-entrar [name=clave]").fill("movimiento");
await p.locator("#f-entrar [type=submit]").click();
await p.waitForSelector(".fila-numeros");
await p.screenshot({ path: `${salida}/n-editor.png`, fullPage: true });
await p.locator("[data-accion=columnas]").click();
await p.waitForSelector("dialog[open] input[name=nombres]");
await p.screenshot({ path: `${salida}/n-columnas.png` });
await p.keyboard.press("Escape");
await p.goto(`${url}/#/proyecto/modelo`);
await p.waitForSelector("[data-accion=ficha]");
await p.locator("tr", { hasText: "Árbol" }).locator("[data-accion=ficha]").first().click();
await p.locator("dialog[open] details:has(.arbol) > summary").click();
await p.locator("dialog[open] .arbol").scrollIntoViewIfNeeded();
await p.screenshot({ path: `${salida}/n-ficha-arbol.png` });
await p.locator("dialog[open] #dialogo-aceptar").click();
await p.goto(`${url}/#/proyecto/pruebas`);
await p.waitForSelector("#p-texto");
await p.locator("#p-comparar").check();
await p.locator("#p-texto").fill("0,02; 0,1; 9,8; 0,15; 10,2\n1,1; 0,3; 9,9; 4,2; 16,8");
await p.locator("#b-probar-texto").click();
await p.waitForSelector(".lista-resultados > *:nth-child(2)");
await p.screenshot({ path: `${salida}/n-pruebas.png`, fullPage: true });
console.log("errores:", errores);
await b.close();
