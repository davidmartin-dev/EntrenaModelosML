// Algoritmo experimental «Árbol para micro:bit V2»: instalar el .zip, importar un CSV, entrenar y ver la ficha.
// Servidor vacío con trabajadores en el puerto 8060. Uso: SALIDA=capturas node microbit_algoritmo.mjs modulo.zip registro.csv [exportador.zip]
import { chromium } from "playwright";
import { readFileSync } from "node:fs";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const [, , zip, csv, zipExportador] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1200, height: 950 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.on("pageerror", (e) => console.log("PAGEERROR", e.message, e.stack));
p.on("console", (m) => m.type() === "error" && console.log("CONSOLE", m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (m, r, data) => { const x = await ctx.request.fetch(url + r, { method: m, headers: H, ...data }); return x.status() === 204 ? null : x.json(); };
const archivo = (ruta, mimeType) => ({ name: ruta.split("/").pop(), mimeType, buffer: readFileSync(ruta) });
await api("POST", "/api/instalacion/admin", { data: { usuario: "admin", clave: "clave-admin" } });
await api("POST", "/api/admin/paquetes", { multipart: { archivo: archivo(zip, "application/zip"), reemplazar: "false" } });
for (let i = 0; i < 40; i++) {
  const m = (await api("GET", "/api/admin/modulos")).modulos.find((x) => x.id === "numeros_microbit");
  if (m?.habilitado) { console.log("módulo:", m.prueba, m.prueba_mensaje); break; }
  await p.waitForTimeout(500);
}
if (zipExportador) await api("POST", "/api/admin/paquetes", { multipart: { archivo: archivo(zipExportador, "application/zip"), reemplazar: "false" } });
await api("POST", "/api/admin/docentes", { data: { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" } });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { data: { usuario: "ana", clave: "clave-ana-1" } });
const g = await api("POST", "/api/grupos", { data: { nombre: "G" } });
const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { data: { nombre: "Gestos", clave: "numeros1", tipo: "numeros" } });
await api("POST", `/api/proyectos/${pr.id}/importar`, { multipart: { archivo: archivo(csv, "text/csv") } });
await api("DELETE", "/api/sesion");
await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Gestos");
await p.locator("#f-entrar [name=clave]").fill("numeros1");
await p.locator("#f-entrar [type=submit]").click();
await p.getByText("2. Generar modelo").click();
await p.getByText("Árbol para micro:bit V2").first().click();
await p.waitForTimeout(700);
const versiones = await p.locator(".opcion-algoritmo .version-modulo").allInnerTexts();
if (versiones.length !== await p.locator(".opcion-algoritmo").count() || !versiones.every((v) => /^v\d+\.\d+\.\d+$/.test(v))) throw new Error(`versiones de los algoritmos: ${versiones}`);
await p.screenshot({ path: `${salida}/algoritmo.png` });
for (const modelo of ["arbol", "bosque"]) {
  const t = await api("POST", `/api/proyectos/${pr.id}/entrenar`, { data: { modulo_id: "numeros_microbit", parametros: { modelo } } });
  for (let i = 0; i < 40; i++) {
    const e = await api("GET", `/api/trabajos/${t.id}`);
    if (["terminado", "fallido"].includes(e.estado)) { console.log(modelo, e.estado, e.mensaje ?? ""); break; }
    await p.waitForTimeout(500);
  }
}
const modelos = await api("GET", `/api/proyectos/${pr.id}/modelos?idioma=es`);
for (const m of modelos) console.log(m.parametros.modelo, m.metricas.exactitud, m.metricas.ejemplos_validacion, m.metricas.avisos_modulo.map((a) => "\n  - " + a.texto).join(""));
await p.reload();
await p.getByText("2. Generar modelo").click();
await p.locator("tr", { hasText: "Modelo 1" }).locator("[data-accion=ficha]").first().click();
await p.locator("dialog[open] .ficha-modelo").waitFor();
await p.screenshot({ path: `${salida}/ficha.png` });
await p.locator("dialog[open] details:has(.arbol) > summary").click();
await p.locator("dialog[open] .arbol").scrollIntoViewIfNeeded();
await p.screenshot({ path: `${salida}/ficha-arbol.png` });
// Pruebas con el CSV de la placa: cuenta los aciertos por clase de los dos modelos.
await p.reload();
await p.getByText("3. Pruebas").click();
await p.locator("#p-comparar").check();
await p.locator("#p-archivos").setInputFiles(csv);
await p.locator(".resumen-aciertos").waitFor();
console.log((await p.locator(".resumen-aciertos .fila-total").innerText()).replace(/\s+/g, " "));
await p.waitForTimeout(500);
await p.screenshot({ path: `${salida}/aciertos.png` });
if (zipExportador) {
  await p.reload();
  await p.getByText("4. Descargas").click();
  const tarjeta = p.locator("[data-destino=microbit]");
  await tarjeta.scrollIntoViewIfNeeded();
  if (await p.locator("[data-destino] .version-modulo").count() !== await p.locator("[data-destino]").count()) throw new Error("falta la versión de algún exportador");
  await p.screenshot({ path: `${salida}/descargas.png` });
  const descarga = p.waitForEvent("download");
  await tarjeta.locator("[data-accion=descargar]").click();
  await (await descarga).saveAs(`${salida}/gestos.mkcd`);
  await tarjeta.locator("[data-accion=instrucciones]").click();
  await p.locator("dialog[open]").waitFor();
  await p.screenshot({ path: `${salida}/instrucciones.png` });
  console.log("proyecto de MakeCode descargado");
}
await b.close();
