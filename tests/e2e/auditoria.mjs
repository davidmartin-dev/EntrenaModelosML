// Auditoría y ajustes de interfaz de la 2.0.0rc3: versión en la cabecera, cancelar con campos vacíos,
// mensajes con color por tipo, tablas que se ordenan por columnas y panel de Auditoría (administración y dirección).
// Uso: node auditoria.mjs URL CARPETA   (servidor con la base de datos vacía)
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const [url, salida] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const b = await chromium.launch();
const errores = [];
const comprobar = (c, m) => { console.log(`${c ? "✓" : "✗"} ${m}`); if (!c) errores.push(m); };
const H = { "X-EntrenaModelosML": "1" };

async function nuevo(opciones = {}) {
  const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1360, height: 900 }, deviceScaleFactor: 2, ...opciones });
  const p = await ctx.newPage();
  p.setDefaultTimeout(15000);
  p.on("pageerror", (e) => errores.push(e.message));
  p.on("console", (m) => m.type() === "error" && !/Failed to load resource/.test(m.text()) && errores.push(m.text()));
  const pedir = (metodo, ruta, data) => ctx.request.fetch(`${url}${ruta}`, { method: metodo, data, headers: H });
  const api = async (metodo, ruta, data) => {
    const r = await pedir(metodo, ruta, data);
    if (!r.ok()) throw new Error(`${metodo} ${ruta}: ${r.status()} ${await r.text()}`);
    return r.status() === 204 ? null : r.json();
  };
  return { ctx, p, api, pedir };
}
const foto = (p, nombre, todo = false) => p.screenshot({ path: `${salida}/${nombre}.png`, fullPage: todo });
const columna = (p, tabla, n) => p.locator(`${tabla} tbody tr:visible td:nth-child(${n})`).allInnerTexts();
const estaOrdenada = (l, desc = false) => {
  const o = [...l].sort((x, y) => x.localeCompare(y, "es", { numeric: true, sensitivity: "base" }));
  return l.length > 1 && JSON.stringify(desc ? o.reverse() : o) === JSON.stringify(l);
};

// --- Datos: dos centros, un director en cada uno, docentes, grupos y proyectos ---------------------
const ad = await nuevo();
await ad.api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Administración", clave: "clave-admin" });
await ad.api("PATCH", "/api/centros/1", { nombre: "CEIP Las Acacias" });
const B = (await ad.api("POST", "/api/centros", { nombre: "IES Bravo Murillo" })).id;
for (const [usuario, nombre, rol, centro_id] of [["marta", "Marta (dirección)", "director", 1], ["jorge", "Jorge (dirección)", "director", B],
  ["ana", "Ana Prieto", "docente", 1], ["luis", "Luis Soler", "docente", B], ["olga", "Olga Díaz", "docente", 1]]) {
  await ad.api("POST", "/api/admin/docentes", { usuario, nombre, rol, centro_id, clave: "clave-inicial" });
}
for (let i = 1; i <= 12; i++) await ad.api("POST", "/api/admin/docentes", { usuario: `docente${i}`, nombre: `Docente ${i}`, rol: "docente", centro_id: 1, clave: "clave-inicial" });
for (const [usuario, clave] of [["ana", "robots-acacias"], ["luis", "robots-bravo"]]) {
  const d = await nuevo();
  await d.api("POST", "/api/sesion/usuario", { usuario, clave: "clave-inicial" });
  const g = await d.api("POST", "/api/grupos", { nombre: usuario === "ana" ? "5.º B" : "1.º ESO A" });
  for (const nombre of ["Robots", "Animales", "Zumos"]) await d.api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave, tipo: "texto" });
  const al = await nuevo();
  await al.api("POST", "/api/sesion/proyecto", { nombre: "Robots", clave });
  const { id } = await al.api("GET", "/api/proyecto");
  const c = await al.api("POST", `/api/proyectos/${id}/clases`, { nombre: "saludos" });
  await al.api("POST", `/api/proyectos/${id}/clases/${c.id}/frases`, { texto: "hola\nbuenos días\nqué tal" });
  await al.pedir("POST", "/api/sesion/proyecto", { nombre: "Robots", clave: "no-es-esta" });
  await d.ctx.close(); await al.ctx.close();
}

// --- Versión en la cabecera y mensajes ---------------------------------------------------------------
const { version } = await ad.api("GET", "/api/estado");
const an = await nuevo();
await an.p.goto(url);
await an.p.locator("#version").waitFor();
comprobar((await an.p.locator("#version").innerText()) === `v${version}`, `versión v${version} en la cabecera antes de entrar`);
await foto(an.p, "01-entrada-version");
await an.ctx.close();

const color = (p, tipo) => p.evaluate(async (x) => {
  const { aviso } = await import("/js/ui.js");
  aviso(`Mensaje de tipo ${x}`, x);
  const a = document.querySelector(".avisos").lastElementChild;
  const r = a.getBoundingClientRect();
  return { fondo: getComputedStyle(a).backgroundColor, texto: getComputedStyle(a).color, arriba: r.top, hueco: document.documentElement.clientWidth - r.right };
}, tipo);
for (const tema of ["light", "dark"]) {
  const x = await nuevo({ colorScheme: tema });
  await x.p.goto(url);
  await x.p.locator("#version").waitFor();
  const c = [];
  for (const tipo of ["ok", "aviso", "error"]) c.push(await color(x.p, tipo));
  comprobar(new Set(c.map((y) => y.fondo)).size === 3, `${tema}: tres fondos distintos (${c.map((y) => y.fondo).join(" · ")})`);
  comprobar(c[0].arriba < 120 && c[0].hueco < 40, `${tema}: mensajes arriba a la derecha`);
  await foto(x.p, `02-mensajes-${tema}`);
  await x.ctx.close();
}

// --- Administración: ordenar columnas ------------------------------------------------------------------
await ad.p.goto(`${url}/#/admin`);
await ad.p.locator("#pestana-docentes").click();
const cabecera = (texto) => ad.p.locator("#tabla-docentes thead .ordenar", { hasText: texto }).first();
await cabecera("Usuario").click();
let pos = await ad.p.locator("#tabla-docentes thead th").evaluateAll((l) => l.findIndex((x) => x.hasAttribute("aria-sort")) + 1);
let nombres = await columna(ad.p, "#tabla-docentes", pos);
comprobar(nombres.length === 10 && estaOrdenada(nombres), `ordenar por usuario: ${nombres.join(", ")}`);
await cabecera("Usuario").click();
nombres = await columna(ad.p, "#tabla-docentes", pos);
comprobar(estaOrdenada(nombres, true) && nombres[0] === "olga", `otra pulsación invierte el orden: ${nombres.join(", ")}`);
await foto(ad.p, "03-cuentas-ordenadas");
await ad.p.reload();
await ad.p.locator('#tabla-docentes th[aria-sort="descending"]').waitFor();
comprobar((await columna(ad.p, "#tabla-docentes", pos))[0] === "olga", "el orden se recuerda al recargar");

// --- Cancelar con los campos obligatorios vacíos ---------------------------------------------------------
await ad.p.locator("#tabla-docentes tbody tr", { hasText: "olga" }).locator('button[title*="ontraseña"]').click();
const dialogo = ad.p.locator("dialog[open]");
await dialogo.waitFor();
await foto(ad.p, "04-cambiar-clave");
await dialogo.getByRole("button", { name: "Cancelar" }).click();
await dialogo.waitFor({ state: "detached" }).catch(() => {});
comprobar(await dialogo.count() === 0, "Cancelar cierra la ventana con la contraseña vacía");

// --- Panel de Auditoría: administración --------------------------------------------------------------------
await ad.p.locator("#pestana-auditoria").click();
const filas = (p) => p.locator(".tabla-auditoria tbody tr");
await filas(ad.p).first().waitFor();
const total = await filas(ad.p).count();
comprobar(total > 25, `el panel muestra ${total} registros`);
await foto(ad.p, "05-auditoria-admin");
const f = ad.p.locator("#f-auditoria");
const buscar = async (p) => {
  const r = p.waitForResponse((x) => /\/api\/auditoria\?/.test(x.url()));
  await p.locator("#f-auditoria button[type=submit]").click();
  await r;
  await p.waitForTimeout(250);
};
const texto = async (p) => (await filas(p).allInnerTexts());
await f.locator("[name=perfil]").selectOption("alumnado"); await buscar(ad.p);
let l = await texto(ad.p);
comprobar(l.length >= 6 && l.every((x) => /Alumnado/.test(x)), `perfil alumnado: ${l.length}`);
await f.locator("[name=centro_id]").selectOption(String(B)); await buscar(ad.p);
l = await texto(ad.p);
comprobar(l.length >= 3 && l.every((x) => /Bravo Murillo/.test(x)), `y además un centro: ${l.length}`);
await foto(ad.p, "06-auditoria-filtros");
await f.locator("[data-quitar]").click(); await ad.p.waitForTimeout(400);
comprobar(await filas(ad.p).count() >= total, "quitar los filtros");
await f.locator("[name=tipo]").selectOption("proyectos"); await buscar(ad.p);
comprobar(await filas(ad.p).count() >= 6, "categoría entera de actividad");
await f.locator("[name=tipo]").selectOption("grupo_creado"); await f.locator("[name=grupo]").fill("ESO"); await buscar(ad.p);
comprobar(await filas(ad.p).count() === 1, "tipo de actividad y grupo");
await f.locator("[data-quitar]").click(); await ad.p.waitForTimeout(400);
const hoy = await ad.p.evaluate(() => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); });
await f.locator("[name=desde]").fill(hoy); await f.locator("[name=hasta]").fill(hoy); await buscar(ad.p);
comprobar(await filas(ad.p).count() >= total, "fechas: hoy");
await f.locator("[name=desde]").fill("2020-01-01"); await f.locator("[name=hasta]").fill("2020-01-02"); await buscar(ad.p);
comprobar(await ad.p.locator("#auditoria-tabla .vacio").count() === 1, "fechas sin actividad");
await f.locator("[name=desde]").fill("2020-02-01"); await f.locator("button[type=submit]").click();
await ad.p.locator(".aviso-aviso").waitFor();
comprobar(true, "avisa si las fechas están al revés");
await f.locator("[data-quitar]").click(); await ad.p.waitForTimeout(400);
await f.locator("[name=limite]").selectOption("10"); await buscar(ad.p);
comprobar(await filas(ad.p).count() === 10 && /Hay más/.test(await ad.p.locator("#auditoria-resumen").innerText()), "máximo de registros");
comprobar((await f.locator("[name=limite] option").allInnerTexts()).join() === "10,20,50,100,200,500,1000", "opciones del máximo");
await ad.p.locator(".tabla-auditoria .ordenar", { hasText: "Actividad" }).click();
comprobar(estaOrdenada(await columna(ad.p, ".tabla-auditoria", 7)), "ordenar los registros por actividad");
await ad.p.reload();
await ad.p.locator(".tabla-auditoria th[aria-sort]").waitFor();
comprobar(await filas(ad.p).count() === 10, "los filtros se recuerdan al recargar");

// Otras tablas del panel: todas llevan sus títulos ordenables y ninguna da error.
for (const id of await ad.p.locator("[role=tab]").evaluateAll((x) => x.map((y) => y.id))) {
  await ad.p.locator(`#${id}`).click(); await ad.p.waitForTimeout(500);
  const t = await ad.p.locator("main table:visible").evaluateAll((x) => x.map((y) => `${y.querySelectorAll(".ordenar").length}/${y.tHead?.rows[0].cells.length}`));
  console.log(`  ${id}: títulos ordenables ${t.join(" ") || "sin tablas"}`);
}

// --- Dirección: solo su centro -------------------------------------------------------------------------------
const di = await nuevo();
await di.api("POST", "/api/sesion/usuario", { usuario: "marta", clave: "clave-inicial" });
await di.p.goto(`${url}/#/centro`);
await di.p.locator("#pestana-c-auditoria").click();
await filas(di.p).first().waitFor();
l = await texto(di.p);
comprobar(l.length > 5 && !l.some((x) => /Bravo|ESO|luis|jorge/i.test(x)), `la dirección solo ve su centro (${l.length})`);
comprobar(await di.p.locator("#f-auditoria [name=centro_id]").count() === 0, "la dirección no elige centro");
await foto(di.p, "07-auditoria-direccion");
await di.p.setViewportSize({ width: 390, height: 800 });
comprobar(await di.p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "en un móvil no se desborda la página");
await foto(di.p, "08-auditoria-movil");
await di.p.setViewportSize({ width: 1360, height: 900 });
await di.p.locator("#salir, button:has-text('Salir')").first().click();
await di.p.waitForTimeout(600);
comprobar(await di.p.evaluate(() => !Object.keys(sessionStorage).some((k) => k.startsWith("emml-"))), "al salir se olvidan el orden y los filtros");

await b.close();
console.log(errores.length ? `\nERRORES:\n${errores.join("\n")}` : "\nSin errores");
process.exit(errores.length ? 1 : 0);
