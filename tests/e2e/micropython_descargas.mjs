// Destino «MicroPython» (2.0, fase 4): tarjeta, opción de motor, instrucciones y descargas de los cuatro algoritmos.
// Uso: node micropython_descargas.mjs URL ZIP CARPETA
import { chromium } from "playwright";
import { readFileSync, mkdirSync } from "node:fs";
const [url, zip, salida] = process.argv.slice(2);
mkdirSync(`${salida}/zips`, { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, acceptDownloads: true });
const p = await ctx.newPage();
const errores = [];
const fallo = (m) => { errores.push(m); console.log("FALLO:", m); };
const comprobar = (c, m) => (c ? console.log("ok:", m) : fallo(m));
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
const modelos = {};
for (const modulo of ["numeros_arbol", "numeros_vecinos", "numeros_red", "numeros_bosque"]) {
  const t = await api("POST", `${base}/entrenar`, { modulo_id: modulo, parametros: {} });
  for (let i = 0; i < 240; i++) {
    const e = await api("GET", `/api/trabajos/${t.id}`);
    if (e.estado === "terminado") { modelos[modulo] = e.modelo_id ?? e.resultado?.modelo_id; break; }
    if (e.estado === "error") throw new Error(e.mensaje);
    await p.waitForTimeout(500);
  }
}
const lista = await api("GET", `${base}/modelos`);
const filas = Array.isArray(lista) ? lista : lista.modelos ?? lista.elementos;
for (const m of filas) {
  for (const [motor, sufijo] of [["python", ""], ["emlearn", "_emlearn"]]) {
    if (motor === "emlearn" && !/arbol|bosque/.test(m.modulo_id ?? m.modulo)) continue;
    const r = await ctx.request.get(`${url}${base}/modelos/${m.id}/descargar/micropython`, { params: { opciones: JSON.stringify({ motor }) }, headers: H });
    comprobar(r.ok(), `descarga ${m.modulo_id ?? m.modulo} ${motor}: ${r.status()}`);
    if (r.ok()) {
      const ruta = `${salida}/zips/${m.modulo_id ?? m.modulo}${sufijo}_micropython.zip`;
      (await import("node:fs")).writeFileSync(ruta, await r.body());
      console.log("descargado:", ruta);
    }
  }
}
await api("DELETE", "/api/sesion");

await p.goto(url);
await p.waitForSelector("#f-entrar");
await p.locator("#f-entrar [name=nombre]").fill("Movimiento");
await p.locator("#f-entrar [name=clave]").fill("movimiento");
await p.locator("#f-entrar [type=submit]").click();
await p.waitForSelector(".fila-numeros");
await p.getByRole("link", { name: /4\. Descargas/ }).click();
await p.locator(".tarjeta.destino").first().waitFor();
const nombres = await p.locator(".tarjeta.destino h3").evaluateAll((h) => h.map((x) => x.firstChild.textContent.trim()));
comprobar(nombres.length === 8 && nombres.includes("MicroPython"), `ocho destinos: ${nombres.join(", ")}`);
const tarjeta = p.locator('.tarjeta.destino[data-destino="micropython"]');
const motores = await tarjeta.locator("select[name=motor] option").allInnerTexts();
comprobar(motores.join("|") === "Python puro (recomendado)|emlearn-micropython (experimental)", `motores: ${motores}`);
await tarjeta.scrollIntoViewIfNeeded();
await tarjeta.screenshot({ path: `${salida}/f4-tarjeta.png` });
await p.screenshot({ path: `${salida}/f4-descargas.png`, fullPage: true });
const espera = p.waitForEvent("download", { timeout: 120000 });
await tarjeta.getByRole("button", { name: /Descargar/ }).click();
const x = await espera;
await x.saveAs(`${salida}/zips/${x.suggestedFilename()}`);
comprobar(/_micropython\.zip$/.test(x.suggestedFilename()), `descarga desde la web: ${x.suggestedFilename()}`);
await p.waitForTimeout(500);
const aviso = await p.locator(".aviso, .avisos *").allInnerTexts().catch(() => []);
console.log("avisos:", aviso.join(" | "));
const boton = tarjeta.getByRole("button", { name: /Instrucciones/ });
if (await boton.count()) {
  await boton.click();
  await p.waitForTimeout(600);
  await p.screenshot({ path: `${salida}/f4-instrucciones.png` });
  const texto = await p.locator("dialog[open]").innerText().catch(() => "");
  comprobar(texto.includes("Thonny"), "instrucciones con Thonny");
}
comprobar(errores.length === 0, `sin errores en la página ${errores.join(" | ")}`);
await b.close();
process.exit(errores.length ? 1 : 0);
