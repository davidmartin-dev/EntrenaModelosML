// Menú, panel, listados, paneles separados e iconos de los pasos, algoritmos y descargas.
// Uso: node interfaz.mjs URL DIST CARPETA   (servidor con trabajadores y la base de datos vacía)
// DIST: carpeta con los .zip de modulos-experimentales/empaquetar.py.
import { chromium } from "playwright";
import { mkdirSync, readFileSync, readdirSync } from "node:fs";
const [url, dist, salida] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const CSV = new URL("../../ejemplos/numeros_movimiento/", import.meta.url);
const b = await chromium.launch({ executablePath: process.env.CHROME || undefined });
let fallos = 0;
const errores = [];
const comprobar = (c, texto) => { console.log(`${c ? "✓" : "✗"} ${texto}`); if (!c) fallos++; };
const sesion = async () => {
  const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errores.push(e.message));
  p.on("response", (r) => r.status() === 404 && errores.push(`404 ${r.url()}`));
  p.on("console", (m) => m.type() === "error" && errores.push(m.text()));
  const api = async (metodo, ruta, data, multipart) => {
    const r = await ctx.request.fetch(`${url}${ruta}`, { method: metodo, ...(multipart ? { multipart } : { data }), headers: { "X-EntrenaModelosML": "1" } });
    if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
    return r.status() === 204 ? null : r.json();
  };
  const foto = (n, sel) => (sel ? p.locator(sel).first() : p).screenshot({ path: `${salida}/${n}.png`, ...(sel ? {} : { fullPage: true }) });
  return { p, api, foto };
};

const { p, api, foto } = await sesion();
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
const [centro] = await api("GET", "/api/centros");
await api("POST", "/api/admin/docentes", { usuario: "dira", nombre: "Dirección", clave: "clave-dira", rol: "director", centro_id: centro.id });
for (const z of readdirSync(dist).filter((n) => /^(microbit_makecode|cyberpi_mblock|kit_arduino|kit_microbit|espnn|numeros_kit|numeros_microbit)/.test(n))) {
  await api("POST", "/api/admin/paquetes", null, { archivo: { name: z, mimeType: "application/zip", buffer: readFileSync(`${dist}/${z}`) }, reemplazar: "false" });
}
const g = await api("POST", "/api/grupos", { nombre: "2º ESO B" });
const trabajos = [];
const entrenar = async (pr, modulo_id) => trabajos.push((await api("POST", `/api/proyectos/${pr.id}/entrenar`, { modulo_id, parametros: {} })).id);
const proyecto = async (nombre, tipo, clases) => {
  const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "clave1234", tipo });
  for (const [c, texto] of Object.entries(clases)) {
    const clase = await api("POST", `/api/proyectos/${pr.id}/clases`, { nombre: c });
    await api("POST", `/api/proyectos/${pr.id}/clases/${clase.id}/frases`, { texto });
  }
  return pr;
};
const csv = (n) => readFileSync(new URL(`${n}.csv`, CSV), "utf8");
const numeros = await proyecto("Movimiento", "numeros", { quieto: csv("quieto"), andando: csv("andando") });
await entrenar(numeros, "numeros_arbol");
const frases = (x) => Array.from({ length: 12 }, (_, i) => `${x} número ${i}`).join("\n");
for (let i = 1; i <= 11; i++) await entrenar(await proyecto(`Frases ${i}`, "texto", { hola: frases("hola buenos días"), adios: frases("adiós hasta luego") }), "texto_naive_bayes");
for (let i = 0; i < 60; i++) {
  if ((await api("GET", "/api/cola")).trabajos.filter((x) => x.proyecto_id).every((x) => x.estado === "terminado")) break;
  await p.waitForTimeout(1000);
}

// Menú y panel, como administrador y como director
const mirarPanel = async (x, quien) => {
  await x.p.goto(`${url}/#/panel`);
  await x.p.locator("#seccion-cola table").waitFor();
  const cab = await x.p.locator("#seccion-cola th").allInnerTexts();
  comprobar(cab.some((c) => c.includes("Centro")) && cab.some((c) => c.includes("Grupo")), `${quien}: la cola tiene centro y grupo`);
  const fila = x.p.locator("#seccion-cola tbody tr:visible", { hasText: "Frases" }).first();
  comprobar((await fila.innerText()).includes(centro.nombre) && (await fila.innerText()).includes("2º ESO B"), `${quien}: con sus nombres`);
  comprobar(await x.p.locator("#seccion-cola tbody tr:visible").count() === 10, `${quien}: diez registros por página`);
  const tile = await x.p.locator(".tile", { hasText: "Recursos" }).innerText();
  comprobar(/80 filas de números/.test(tile) && !/recursos\./.test(tile), `${quien}: tarjeta Recursos: ${tile.replace(/\n/g, " / ")}`);
  await x.foto(`panel-${quien}`);
};
await mirarPanel({ p, api, foto }, "admin");
await p.locator("#seccion-cola [data-pagina='2']").first().click();
await p.waitForTimeout(17000); // al menos una actualización sola
comprobar(await p.locator("#seccion-cola .pagina.actual").innerText() === "2", "la actualización automática no cambia de página");
const d = await sesion();
await d.api("POST", "/api/sesion/usuario", { usuario: "dira", clave: "clave-dira" });
await mirarPanel(d, "director");
const salir = p.getByRole("button", { name: "Salir" });
comprobar(await salir.getAttribute("title") === "Salir" && await salir.locator("svg").count() === 1, "«Salir» es un icono con su título");

// Mis grupos
await p.goto(`${url}/#/docente`);
await p.locator("#lista-grupos button", { hasText: "2º ESO B" }).click();
await p.locator("td.recursos").first().waitFor();
comprobar(await p.locator('#detalle-grupo [data-icono="abrir"]').count() === 0, "sin el icono de abrir");
comprobar(await p.locator("#panel-nuevo-proyecto #f-proyecto").count() === 1 && await p.locator("#panel-nuevo-proyecto #f-importar").count() === 1
  && await p.locator("#detalle-grupo > .tarjeta").count() === 2, "«Nuevo proyecto» e importar en su propio panel");
await foto("mis-grupos");

// Administración
await p.goto(`${url}/#/admin`);
await p.locator("#tabla-docentes table").waitFor();
comprobar(await p.locator("section:has(#f-docente) #tabla-docentes").count() === 0, "«Nueva cuenta» en su propio panel");
await foto("admin-cuentas");
await p.locator("#pestana-centros").click();
await p.locator("#tabla-centros table").waitFor();
comprobar(await p.locator("section:has(#f-centro) #tabla-centros").count() === 0, "«Nuevo centro» en su propio panel");
await foto("admin-centros");
await p.locator("#pestana-auditoria").click();
await p.locator(".tabla-auditoria td").first().waitFor();
comprobar((await p.locator(".tabla-auditoria td").first().innerText()).split("\n").length === 2, "fecha y hora en dos líneas");
await foto("auditoria", ".tabla-auditoria");

// Vista del proyecto: los dibujos se ven (el <use> tiene tamaño)
const vistos = (sel) => p.locator(sel).evaluateAll((xs) => xs.length && xs.every((x) => x.querySelector("svg.dibujo")?.getBBox().width > 5));
await p.goto(`${url}/#/proyecto/${numeros.id}`);
await p.locator("#b-kit-microbit").waitFor();
await p.waitForTimeout(500);
comprobar(await vistos(".pasos li"), "icono en los cuatro pasos");
comprobar(await vistos(".boton-placa"), "icono en los cuatro botones de placas");
comprobar(await p.locator("#b-kit-arduino").innerText() === "+kit" && await p.locator("#b-cyberpi").getAttribute("title") === "Registrar con CyberPi", "textos de los botones");
await foto("datos");
await p.goto(`${url}/#/proyecto/${numeros.id}/modelo`);
await p.locator(".opcion-algoritmo").first().waitFor();
await p.waitForTimeout(500);
comprobar(await vistos(".opcion-algoritmo"), "icono en cada algoritmo");
await foto("modelo");
await p.goto(`${url}/#/proyecto/${numeros.id}/descargas`);
await p.locator(".destino").first().waitFor();
await p.waitForTimeout(500);
comprobar(await vistos(".destino"), `icono en cada descarga (${await p.locator(".destino").count()})`);
comprobar(!(await p.locator(".destino use").evaluateAll((xs) => xs.map((x) => x.getAttribute("href")))).some((h) => h.includes("generico")), "ninguna con el genérico");
await foto("descargas");
await p.setViewportSize({ width: 390, height: 844 });
await p.goto(`${url}/#/proyecto/${numeros.id}`);
await p.locator("#b-kit-microbit").waitFor();
comprobar(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "sin desplazamiento horizontal en el móvil");
await foto("datos-movil");
await salir.click();
await p.locator("#f-entrar").waitFor();
comprobar(true, "el icono cierra la sesión");
comprobar(!errores.length, `sin errores de consola ${errores.join(" | ")}`);
await b.close();
process.exit(fallos ? 1 : 0);
