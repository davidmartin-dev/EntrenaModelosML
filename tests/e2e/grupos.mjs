// Cerrar un grupo a proyectos nuevos, volver a abrirlo y mover un proyecto a otro grupo.
// Uso: node grupos.mjs URL CARPETA   (servidor con la base de datos vacía)
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const [url, salida] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const b = await chromium.launch();
const errores = [];
const comprobar = (c, m) => { console.log(`${c ? "✓" : "✗"} ${m}`); if (!c) errores.push(m); };
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1360, height: 900 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.setDefaultTimeout(15000);
p.on("pageerror", (e) => errores.push(e.message));
const pedir = (metodo, ruta, data) => ctx.request.fetch(`${url}${ruta}`, { method: metodo, data, headers: { "X-EntrenaModelosML": "1" } });

await pedir("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
await pedir("POST", "/api/admin/docentes", { usuario: "ana", nombre: "Ana", rol: "docente", centro_id: 1, clave: "clave-inicial" });
await pedir("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-inicial" });
const g1 = await (await pedir("POST", "/api/grupos", { nombre: "1.º A" })).json();
await pedir("POST", `/api/grupos/${g1.id}/proyectos`, { nombre: "Frutas", clave: "clave1234", tipo: "texto" });
const alta = (nombre) => pedir("POST", "/api/proyectos/alta", { codigo_grupo: g1.codigo, nombre, clave: "clave1234", tipo: "texto" });

await p.goto(url);
await p.click("#lista-grupos button");
await p.waitForSelector("tr[data-id]");
comprobar(await p.locator("[data-accion=mover]").count() === 0, "con un solo grupo no hay a dónde mover");
await pedir("POST", "/api/grupos", { nombre: "1.º B" });
await p.reload();
await p.click("#lista-grupos button >> text=1.º A");

await p.click("#b-altas");
await p.waitForSelector("#detalle-grupo .texto-aviso");
await p.screenshot({ path: `${salida}/grupo-cerrado.png` });
comprobar(!(await alta("Cerrado")).ok(), "cerrado, el código no crea proyectos");
await p.click("#b-altas");
await p.waitForSelector("#detalle-grupo .texto-aviso", { state: "detached" });
const r = await alta("Abierto");
comprobar(r.ok(), `abierto, vuelve a crearlos (${r.status()})`);

await pedir("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-inicial" });
await p.reload();
await p.click("#lista-grupos button >> text=1.º A");
await p.click("tr:has-text('Frutas') [data-accion=mover]");
await p.screenshot({ path: `${salida}/mover.png` });
await p.click("#dialogo-aceptar");
await p.waitForSelector("tr:has-text('Frutas')", { state: "detached" });
await p.click("#lista-grupos button >> text=1.º B");
await p.waitForSelector("tr:has-text('Frutas')");
comprobar(true, "el proyecto está en el otro grupo");
await b.close();
if (errores.length) { console.log("ERRORES", errores); process.exit(1); }
