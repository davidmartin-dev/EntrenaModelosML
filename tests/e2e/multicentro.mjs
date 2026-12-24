// Varios centros (2.0, fase 6): el administrador crea un segundo centro y sus directores; cada director
// gestiona su centro (cuentas, módulos, caducidad, copias) sin ver el otro; el alumnado entra en su
// proyecto aunque otro centro use el mismo nombre.
// Uso: node multicentro.mjs URL CARPETA
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
const [url, salida] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const b = await chromium.launch();
const errores = [];
const fallo = (m) => { errores.push(m); console.log("FALLO:", m); };
const comprobar = (c, m) => (c ? console.log("ok:", m) : fallo(m));
const H = { "X-EntrenaModelosML": "1" };

async function nuevo(locale = "es-ES") {
  const ctx = await b.newContext({ locale, viewport: { width: 1280, height: 900 }, acceptDownloads: true });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errores.push(e.message));
  p.on("console", (m) => m.type() === "error" && !/Failed to load resource/.test(m.text()) && errores.push(m.text()));
  const api = async (metodo, ruta, data) => {
    const r = await ctx.request.fetch(`${url}${ruta}`, { method: metodo, data, headers: H });
    if (!r.ok()) throw new Error(`${metodo} ${ruta}: ${r.status()} ${await r.text()}`);
    return r.status() === 204 ? null : r.json();
  };
  const estado = async (metodo, ruta, data) => (await ctx.request.fetch(`${url}${ruta}`, { method: metodo, data, headers: H })).status();
  return { ctx, p, api, estado };
}
async function entrar(usuario, clave) {
  const c = await nuevo();
  await c.api("POST", "/api/sesion/usuario", { usuario, clave });
  return c;
}
const aviso = async (p) => (await p.locator(".aviso").last().innerText().catch(() => "")).trim();

// --- Administración: segundo centro y directores ------------------------------------------------
const ad = await nuevo();
await ad.api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Administración", clave: "clave-admin" });
await ad.api("PATCH", "/api/centros/1", { nombre: "CEIP Las Acacias" });
await ad.p.goto(`${url}/#/admin`);
await ad.p.locator("#pestana-centros").click();
await ad.p.locator("#f-centro input[name=nombre]").fill("IES Bravo Murillo");
await ad.p.locator("#f-centro button[type=submit]").click();
await ad.p.locator("#tabla-centros tr", { hasText: "IES Bravo Murillo" }).waitFor();
comprobar(/IES Bravo Murillo/.test(await aviso(ad.p)), "aviso al crear el centro");
const centros = await ad.api("GET", "/api/centros");
const A = centros.find((c) => c.nombre === "CEIP Las Acacias").id;
const B = centros.find((c) => c.nombre === "IES Bravo Murillo").id;

// Directores: desde el formulario de cuentas, con rol y centro.
await ad.p.locator("#pestana-docentes").click();
await ad.p.locator("#f-docente select[name=centro_id]").waitFor();
for (const [usuario, nombre, centro] of [["marta", "Marta (dirección)", A], ["jorge", "Jorge (dirección)", B]]) {
  const f = ad.p.locator("#f-docente");
  await f.locator("input[name=usuario]").fill(usuario);
  await f.locator("input[name=nombre]").fill(nombre);
  await f.locator("select[name=rol]").selectOption("director");
  await f.locator("select[name=centro_id]").selectOption(String(centro));
  await f.locator("input[name=clave]").fill("clave-direccion");
  await f.locator("button[type=submit]").click();
  await ad.p.waitForTimeout(600);
  console.log("aviso:", await aviso(ad.p));
  await ad.p.locator("#tabla-docentes tr", { hasText: usuario }).waitFor();
}
for (const [usuario, nombre, centro] of [["ana", "Ana", A], ["luis", "Luis", B]]) {
  await ad.api("POST", "/api/admin/docentes", { usuario, nombre, clave: "clave-docente", centro_id: centro });
}
await ad.p.reload();
await ad.p.locator("#tabla-docentes tr", { hasText: "luis" }).waitFor();
comprobar(await ad.p.locator("#tabla-docentes th", { hasText: "Centro" }).count() === 1, "columna Centro en las cuentas del administrador");
await ad.p.screenshot({ path: `${salida}/f6-admin-cuentas.png`, fullPage: true });

// Grupos y proyectos «Robots» en los dos centros (mismo nombre).
const proyectos = {};
for (const [usuario, centro, clave] of [["ana", A, "robots-acacias"], ["luis", B, "robots-bravo"]]) {
  const d = await entrar(usuario, "clave-docente");
  const g = await d.api("POST", "/api/grupos", { nombre: usuario === "ana" ? "5.º B" : "1.º ESO A" });
  const pr = await d.api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Robots", clave, tipo: "texto" });
  const al = await nuevo();
  await al.api("POST", "/api/sesion/proyecto", { nombre: "robots", clave });
  for (const [n, frases] of [["saludos", "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola"], ["despedidas", "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao"]]) {
    const c = await al.api("POST", `/api/proyectos/${pr.id}/clases`, { nombre: n });
    await al.api("POST", `/api/proyectos/${pr.id}/clases/${c.id}/frases`, { texto: frases });
  }
  proyectos[centro] = { id: pr.id, clave, grupo: g, alumno: al, docente: d };
  await d.ctx.close();
}
comprobar(proyectos[A].id !== proyectos[B].id, "«Robots» existe en los dos centros");

// Cuotas del centro B (administrador) y lista de centros.
await ad.p.goto(`${url}/#/admin`);
await ad.p.locator("#pestana-centros").click();
await ad.p.locator(`#tabla-centros tr[data-id="${B}"] [data-accion=cuota]`).click();
await ad.p.locator("#dialogo input[name=cuota_centro_mb]").fill("2048");
await ad.p.locator("#dialogo input[name=cuota_proyecto_mb]").fill("100");
await ad.p.locator("#dialogo-aceptar").click();
await ad.p.waitForTimeout(500);
comprobar(/Cuotas guardadas/.test(await aviso(ad.p)), "aviso al guardar las cuotas");
await ad.p.locator(`#tabla-centros tr[data-id="${B}"] .medidor`).waitFor();
await ad.p.screenshot({ path: `${salida}/f6-admin-centros.png`, fullPage: true });

// Panel del administrador con selector de centro.
await ad.p.goto(`${url}/#/panel`);
await ad.p.locator(".selector-centro select").waitFor();
await ad.p.locator(".selector-centro select").selectOption(String(B));
await ad.p.locator(".medidor-texto", { hasText: "IES Bravo Murillo" }).waitFor();
await ad.p.screenshot({ path: `${salida}/f6-admin-panel-centro.png`, fullPage: true });
await ad.p.locator(".selector-centro select").selectOption("");

// --- Dirección del centro A ---------------------------------------------------------------------
const dir = await entrar("marta", "clave-direccion");
await dir.p.goto(`${url}/#/panel`);
await dir.p.locator("#menu a", { hasText: "Mi centro" }).waitFor();
comprobar(await dir.p.locator("#menu a", { hasText: "Administración" }).count() === 0, "la dirección no ve Administración");
await dir.p.locator(".medidor-texto", { hasText: "CEIP Las Acacias" }).waitFor();
const panelTexto = await dir.p.locator("#panel-cuerpo").innerText();
comprobar(!/Bravo|1\.º ESO/.test(panelTexto), "el panel de la dirección no enseña nada del otro centro");
await dir.p.screenshot({ path: `${salida}/f6-director-panel.png`, fullPage: true });

await dir.p.locator("#menu a", { hasText: "Mi centro" }).click();
await dir.p.locator("#tabla-docentes tr", { hasText: "ana" }).waitFor();
const cuentas = await dir.p.locator("#tabla-docentes tbody").innerText();
comprobar(/marta/.test(cuentas) && /ana/.test(cuentas) && !/luis|jorge|admin/.test(cuentas), "la dirección ve solo las cuentas de su centro");
comprobar(await dir.p.locator("#f-docente select[name=rol]").count() === 0, "la dirección solo crea docentes (sin selector de rol)");
const f = dir.p.locator("#f-docente");
await f.locator("input[name=usuario]").fill("pablo");
await f.locator("input[name=nombre]").fill("Pablo");
await f.locator("input[name=clave]").fill("clave-pablo");
await f.locator("button[type=submit]").click();
await dir.p.locator("#tabla-docentes tr", { hasText: "pablo" }).waitFor();
comprobar(/pablo/.test(await aviso(dir.p)), "aviso al crear un docente");
const proyectosCentro = await dir.p.locator("#tabla-proyectos tbody").innerText();
comprobar(/Robots/.test(proyectosCentro) && /5\.º B/.test(proyectosCentro) && !/1\.º ESO/.test(proyectosCentro), "proyectos del centro, solo los suyos");
await dir.p.screenshot({ path: `${salida}/f6-director-cuentas.png`, fullPage: true });

// Módulos: deshabilitar un algoritmo de texto en el centro A.
await dir.p.locator("#pestana-c-modulos").click();
await dir.p.locator('input[data-listado="centro-modulo"]').fill("regresión");
await dir.p.locator("#c-modulos tr[data-id=texto_regresion]").waitFor();
await dir.p.locator("#c-modulos tr[data-id=texto_regresion] [data-accion=modulo]").click();
await dir.p.locator('input[data-listado="centro-modulo"]').fill("regresión");
await dir.p.locator("#c-modulos tr[data-id=texto_regresion].archivado").waitFor();
comprobar(/deshabilitado en el centro/.test(await aviso(dir.p)), "aviso al deshabilitar el módulo");
const algA = (await proyectos[A].alumno.api("GET", `/api/proyectos/${proyectos[A].id}/algoritmos`)).algoritmos.map((x) => x.id);
const algB = (await proyectos[B].alumno.api("GET", `/api/proyectos/${proyectos[B].id}/algoritmos`)).algoritmos.map((x) => x.id);
comprobar(!algA.includes("texto_regresion") && algB.includes("texto_regresion"), "el módulo desaparece solo en el centro A");
await dir.p.locator('input[data-listado="centro-exportador"]').fill("micropython");
await dir.p.locator("#c-exportadores tr[data-id=micropython] [data-accion=exportador]").click();
await dir.p.locator('input[data-listado="centro-exportador"]').fill("micropython");
await dir.p.locator("#c-exportadores tr[data-id=micropython].archivado").waitFor();
await dir.p.locator('input[data-listado="centro-modulo"]').fill("regresión");
await dir.p.screenshot({ path: `${salida}/f6-director-modulos.png`, fullPage: true });

// Caducidad propia.
await dir.p.locator("#pestana-c-ajustes").click();
await dir.p.locator("#f-c-caducidad input[name=propia]").check();
await dir.p.locator("#f-c-caducidad input[name=caducidad_archivar_dias]").fill("180");
await dir.p.locator("#f-c-caducidad input[name=caducidad_borrar_dias]").fill("365");
await dir.p.locator("#f-c-caducidad button[type=submit]").click();
await dir.p.locator("#c-caducidad-estado", { hasText: "180" }).waitFor();
comprobar(await dir.p.locator("#c-cuotas [data-accion=cuota]").count() === 0, "la dirección no cambia las cuotas");
await dir.p.screenshot({ path: `${salida}/f6-director-caducidad.png`, fullPage: true });

// Copia del centro.
await dir.p.locator("#pestana-c-copias").click();
await dir.p.locator("#b-c-copia").click();
await dir.p.locator("#c-copias tr[data-nombre]").waitFor({ timeout: 60000 });
const nombreCopia = await dir.p.locator("#c-copias tr[data-nombre]").first().getAttribute("data-nombre");
comprobar(/copia-centro1-/.test(nombreCopia), `copia del centro creada: ${nombreCopia}`);
const [descarga] = await Promise.all([dir.p.waitForEvent("download"), dir.p.locator("#c-copias [data-icono=descargar]").first().click()]);
await descarga.saveAs(`${salida}/${nombreCopia}`);
await dir.p.screenshot({ path: `${salida}/f6-director-copias.png`, fullPage: true });

// Nada del centro B.
comprobar(await dir.estado("GET", `/api/centros/${B}`) === 404, "centro B: 404 para la dirección del A");
comprobar(await dir.estado("GET", `/api/proyectos/${proyectos[B].id}`) === 404, "proyecto del B: 404 para la dirección del A");
comprobar(await dir.estado("GET", `/api/grupos/${proyectos[B].grupo.id}/proyectos`) === 404, "grupo del B: 404 para la dirección del A");

// --- Docente: sin «Mi centro» ---------------------------------------------------------------------
const ana = await entrar("ana", "clave-docente");
await ana.p.goto(`${url}/#/panel`);
await ana.p.locator("#menu a", { hasText: "Panel" }).waitFor();
comprobar(await ana.p.locator("#menu a", { hasText: "Mi centro" }).count() === 0, "la docente no ve «Mi centro»");

// --- Alumnado: mismo nombre, cada uno a su proyecto ----------------------------------------------
for (const centro of [A, B]) {
  const al = await nuevo();
  await al.p.goto(`${url}/#/`);
  await al.p.locator("input[name=nombre]").first().fill("Robots");
  await al.p.locator("input[name=clave]").first().fill(proyectos[centro].clave);
  await al.p.locator("input[name=clave]").first().press("Enter");
  await al.p.locator("#menu a", { hasText: "Mi proyecto" }).waitFor();
  const yo = await al.api("GET", "/api/proyecto");
  comprobar(yo.id === proyectos[centro].id, `el alumnado del centro ${centro} entra en su «Robots»`);
  await al.ctx.close();
}

// --- En inglés --------------------------------------------------------------------------------------
const en = await nuevo("en-GB");
await en.api("POST", "/api/sesion/usuario", { usuario: "jorge", clave: "clave-direccion" });
await en.p.goto(`${url}/#/centro`);
await en.p.locator("#selector-idioma").selectOption("en");
await en.p.locator("#pestana-c-modulos").click();
await en.p.locator("#c-modulos tr").first().waitFor();
const textoEn = await en.p.locator("#contenido").innerText();
comprobar(/Algorithms/.test(textoEn) && !/centros\.|campo\./.test(textoEn), "«Mi centro» traducido al inglés");
await en.p.screenshot({ path: `${salida}/f6-director-en.png`, fullPage: true });

console.log(errores.length ? `ERRORES (${errores.length}):\n${errores.join("\n")}` : "SIN ERRORES");
await b.close();
process.exit(errores.length ? 1 : 0);
