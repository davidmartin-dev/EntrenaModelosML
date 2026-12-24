// Módulos de Espressif (ADR 0016): instalar «Detector de sonidos», ESP-NN y ESP-DL desde el panel,
// entrenar con sonidos y descargar los proyectos de ESP-IDF desde la web.
// Con http, el servidor necesita ENTRENAMODELOSML_COOKIE_SEGURA=0. Capturas y descargas en CARPETA.
// Uso: node sonidos_espressif.mjs URL DIST SONIDOS.zip CARPETA   (servidor recién instalado; el .zip, una carpeta por clase)
import { chromium } from "playwright";
import { readFileSync, mkdirSync } from "node:fs";
const [url, dist, sonidos, salida] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, acceptDownloads: true });
const p = await ctx.newPage();
const errores = [];
const comprobar = (c, m) => { console.log(c ? "ok:" : "FALLO:", m); if (!c) errores.push(m); };
p.on("pageerror", (e) => errores.push(e.message));
p.on("console", (m) => m.type() === "error" && !/Failed to load resource/.test(m.text()) && errores.push(m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (metodo, ruta, data, multipart) => {
  const r = await ctx.request.fetch(`${url}${ruta}`, { method: metodo, headers: H, timeout: 600000, ...(multipart ? { multipart } : { data }) });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const zip = (ruta) => ({ name: ruta.split("/").pop(), mimeType: "application/zip", buffer: readFileSync(ruta) });

await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/admin/docentes", { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" });
for (const z of ["audio_sonidos-0.1.0", "espnn-0.1.0", "espdl-0.2.0"]) {
  await api("POST", "/api/admin/paquetes", null, { archivo: zip(`${dist}/${z}.zip`), reemplazar: "false" });
}
for (let i = 0; i < 300; i++) {
  const m = (await api("GET", "/api/admin/modulos")).modulos.find((x) => x.id === "audio_sonidos");
  if (m.prueba && !["pendiente", "en_curso", "probando"].includes(m.prueba)) { comprobar(m.prueba === "correcto" && m.habilitado, `prueba del módulo: ${m.prueba} ${m.prueba_mensaje ?? ""}`); break; }
  await p.waitForTimeout(1000);
}
await p.goto(`${url}/#/admin`);
await p.locator("#pestana-modulos").click();
await p.locator('tr[data-id="espdl"]').waitFor();
for (const id of ["espnn", "espdl"]) comprobar(await p.locator(`tr[data-id="${id}"] .etiqueta-experimental`).count() === 1, `${id} en el panel`);
await p.locator('tr[data-id="espnn"]').scrollIntoViewIfNeeded();
await p.screenshot({ path: `${salida}/admin-exportadores.png` });
await api("DELETE", "/api/sesion");

await api("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await api("POST", "/api/grupos", { nombre: "1º ESO" });
const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Sonidos", clave: "sonidos12", tipo: "audio" });
await api("POST", `/api/proyectos/${pr.id}/importar`, null, { archivo: zip(sonidos) });
await api("DELETE", "/api/sesion");
await ctx.clearCookies();

await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Sonidos");
await p.locator("#f-entrar [name=clave]").fill("sonidos12");
await p.locator("#f-entrar [type=submit]").click();
await p.getByRole("link", { name: /2\. Generar/ }).click();
await p.locator('input[name=__algoritmo][value="audio_sonidos"]').check();
await p.waitForTimeout(500);
await p.locator("#f-entrenar").screenshot({ path: `${salida}/algoritmo.png` });
const t = await api("POST", `/api/proyectos/${pr.id}/entrenar`, { modulo_id: "audio_sonidos", parametros: {} });
let e;
for (let i = 0; i < 900; i++) {
  e = await api("GET", `/api/trabajos/${t.id}`);
  if (["terminado", "error", "cancelado"].includes(e.estado)) break;
  await p.waitForTimeout(1000);
}
comprobar(e.estado === "terminado", `entrenamiento: ${e.estado} ${e.mensaje ?? ""}`);
const id = e.modelo_id ?? e.resultado?.modelo_id;
const destinos = (await api("GET", `/api/proyectos/${pr.id}/modelos/${id}/descargas`)).destinos.map((x) => x.destino);
console.log("destinos:", destinos.join(", "));
await p.getByRole("link", { name: /4\. Descargas/ }).click();
for (const destino of ["esp32s3_espnn", "esp32s31_espnn", "esp32p4_espnn"]) {
  const tarjeta = p.locator(`.tarjeta.destino[data-destino="${destino}"]`);
  await tarjeta.waitFor();
  comprobar(await tarjeta.locator(".etiqueta-experimental").count() === 1, `${destino}: etiqueta`);
  await tarjeta.scrollIntoViewIfNeeded();
  await tarjeta.screenshot({ path: `${salida}/tarjeta-${destino}.png` });
  const espera = p.waitForEvent("download", { timeout: 120000 });
  await tarjeta.getByRole("button", { name: /Descargar/ }).click();
  const x = await espera;
  await x.saveAs(`${salida}/${x.suggestedFilename()}`);
  comprobar(x.suggestedFilename().endsWith(`${destino}.zip`), `descarga ${x.suggestedFilename()}`);
}
console.log(errores.length ? `ERRORES:\n${errores.join("\n")}` : "SIN ERRORES");
await b.close();
