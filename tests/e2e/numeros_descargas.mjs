// «Números» en Descargas (2.0, fase 2): tarjetas, opción de sensores, página HTML y extensión de TurboWarp.
// Uso: node numeros_descargas.mjs URL ZIP CARPETA
import { chromium } from "playwright";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { execSync } from "node:child_process";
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
const t = await api("POST", `${base}/entrenar`, { modulo_id: "numeros_bosque", parametros: {} });
for (let i = 0; i < 120; i++) {
  const e = await api("GET", `/api/trabajos/${t.id}`);
  if (e.estado === "terminado") break;
  if (e.estado === "error") throw new Error(e.mensaje);
  await p.waitForTimeout(500);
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
comprobar(nombres.length === 7, `siete destinos: ${nombres.join(", ")}`);
const tarjeta = (d) => p.locator(`.tarjeta.destino[data-destino="${d}"]`);
const opciones = await tarjeta("esp32s3").locator("select[name=entrada] option").allInnerTexts();
comprobar(opciones.join("|") === "Lo que envía el ordenador por USB|Los sensores de la placa (lo programas tú)", `opciones de entrada: ${opciones}`);
await tarjeta("esp32s3").locator("select[name=entrada]").selectOption("sensores");
await p.screenshot({ path: `${salida}/n2-descargas.png`, fullPage: true });
const descargar = async (d) => {
  const espera = p.waitForEvent("download", { timeout: 120000 });
  await tarjeta(d).getByRole("button", { name: /Descargar/ }).click();
  const x = await espera;
  const ruta = `${salida}/zips/${x.suggestedFilename()}`;
  await x.saveAs(ruta);
  return ruta;
};
for (const d of ["turbowarp", "appinventor", "esp32s3", "unor4", "python", "html"]) console.log("descargado:", await descargar(d));

// Página HTML: casillas por columna, fila pegada y CSV.
const html = `${salida}/zips/movimiento.html`;
const q = await ctx.newPage();
q.on("pageerror", (e) => errores.push("html: " + e.message));
await q.goto("file://" + html);
const casillas = q.locator("#columnas input");
comprobar(await casillas.count() === 5, "html: cinco casillas");
const etiquetas = await q.locator("#columnas label").allInnerTexts();
comprobar(etiquetas.join("|") === "media_x|media_y|media_z|variacion|pico", `html: columnas ${etiquetas}`);
await q.locator("#fila").fill("0,02; 0,1; 9,8; 0,15; 10,2");
await q.waitForTimeout(100);
const g1 = (await q.locator("#ganadora").evaluate((e) => e.firstChild.textContent));
comprobar(g1 === "quieto", `html: fila quieta -> ${g1}`);
await casillas.nth(3).fill("6.5");
await casillas.nth(4).fill("30");
await q.waitForTimeout(100);
const g2 = (await q.locator("#ganadora").evaluate((e) => e.firstChild.textContent));
comprobar(g2 !== "quieto", `html: al cambiar las casillas -> ${g2}`);
await q.screenshot({ path: `${salida}/n2-html.png`, fullPage: true });
writeFileSync(`${salida}/filas.csv`, "media_x,media_y,media_z,variacion,pico\n0.02,0.1,9.8,0.15,10.2\n1.1,0.3,9.9,4.2,16.8\n0.5,0.2,9.7,9,28\nhola\n");
await q.locator("#archivo-csv").setInputFiles(`${salida}/filas.csv`);
await q.locator("#tabla-csv tbody tr").nth(2).waitFor();
const filas = await q.locator("#tabla-csv tbody tr").count();
comprobar(filas === 4, `html: CSV con cabecera -> ${filas} filas en la tabla (3 buenas + 1 mala)`);
comprobar((await q.locator("#aviso").innerText()).includes(": 1."), "html: aviso de la fila mala");
await q.screenshot({ path: `${salida}/n2-html-csv.png`, fullPage: true });

// Extensión de TurboWarp con un Scratch de pega: bloques, lista y texto.
execSync(`cd ${salida}/zips && rm -rf tw && mkdir tw && cd tw && unzip -q ../movimiento_turbowarp.zip`);
const js = readFileSync(`${salida}/zips/tw/movimiento_turbowarp/movimiento.js`, "utf8");
const r = await q.evaluate((codigo) => {
  let ext = null;
  const lista = { name: "medidas", type: "list", value: ["0,02", "0.1", "9.8", "0.15", "10.2"] };
  const target = { variables: { a: lista }, lookupVariableByNameAndType: (n, t) => (n === "medidas" && t === "list" ? lista : null) };
  window.Scratch = {
    extensions: { unsandboxed: true, register: (e) => { ext = e; } },
    ArgumentType: { STRING: "string", NUMBER: "number" }, BlockType: { COMMAND: "c", REPORTER: "r", BOOLEAN: "b", HAT: "h" },
    vm: { editingTarget: target, runtime: { getTargetForStage: () => null, ioDevices: {} } },
  };
  new Function(codigo)();
  const info = ext.getInfo();
  ext.reconocerLista({ LISTA: "medidas" }, { target });
  const deLista = ext.clase();
  const deTexto = ext.claseDeNumeros({ NUMEROS: "1.1, 0.3, 9.9, 4.2, 16.8" });
  const malo = ext.claseDeNumeros({ NUMEROS: "1, 2" });
  return { bloques: info.blocks.filter((x) => x.opcode).map((x) => x.opcode), listas: ext.menuListas(), deLista, deTexto, malo,
           columnas: ext.columnas() };
}, js);
console.log("turbowarp:", JSON.stringify(r));
comprobar(r.bloques.slice(0, 4).join() === "reconocerLista,claseDeNumeros,reconocerNumeros,columnas", "turbowarp: bloques de números");
comprobar(r.deLista === "quieto" && r.listas[0] === "medidas", "turbowarp: reconocer la lista");
comprobar(r.malo === "" && r.columnas === "media_x, media_y, media_z, variacion, pico", "turbowarp: fila mala y columnas");
console.log("errores:", JSON.stringify(errores));
await b.close();
