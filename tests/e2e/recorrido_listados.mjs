// Listados con búsqueda y paginación, y botones con icono (petición de David, 2026-12-22).
// Uso: node recorrido_listados.mjs URL CARPETA_CAPTURAS   (servidor con la base de datos vacía)
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas] = process.argv.slice(2);
fs.mkdirSync(capturas, { recursive: true });
const navegador = await chromium.launch({ executablePath: process.env.CHROME || undefined });
const errores = [];
let fallos = 0;
const comprobar = (condicion, texto) => {
  console.log(`${condicion ? "✓" : "✗"} ${texto}`);
  if (!condicion) fallos++;
};

// Preparación: 24 cuentas, un grupo con 13 proyectos y un proyecto con 35 frases en una clase.
const prep = await navegador.newContext();
const api = async (metodo, ruta, cuerpo) => {
  const r = await prep.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
for (let i = 1; i <= 23; i++) {
  await api("POST", "/api/admin/docentes", { usuario: `docente${String(i).padStart(2, "0")}`, nombre: i === 7 ? "Lucía Ñúñez" : `Docente ${i}`, clave: "clave-docente", rol: "docente" });
}
const g = await api("POST", "/api/grupos", { nombre: "2º ESO B" });
let proyecto;
for (let i = 1; i <= 13; i++) {
  const p = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: `Proyecto ${String(i).padStart(2, "0")}`, clave: "clave1234", tipo: "texto" });
  if (i === 1) proyecto = p;
}
const c1 = await api("POST", `/api/proyectos/${proyecto.id}/clases`, { nombre: "animales" });
await api("POST", `/api/proyectos/${proyecto.id}/clases`, { nombre: "plantas" });
const frases = Array.from({ length: 35 }, (_, i) => (i % 5 === 0 ? `el gato número ${i}` : `un perro distinto ${i}`));
await api("POST", `/api/proyectos/${proyecto.id}/clases/${c1.id}/frases`, { texto: frases.join("\n") });

const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 } });
const pagina = await contexto.newPage();
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const foto = async (nombre) => {
  await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
  await pagina.screenshot({ path: `${capturas}/${nombre}.png`, fullPage: true });
};
const visibles = (selector) => pagina.locator(`${selector}:visible`).count();
const entrarAdmin = async () => {
  await pagina.goto(url);
  await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
  await pagina.getByLabel("Usuario").fill("admin");
  await pagina.getByLabel("Contraseña").fill("clave-admin");
  await pagina.getByRole("button", { name: "Entrar" }).click();
  await pagina.getByRole("link", { name: "Administración" }).waitFor();
};

// --- 1. Cuentas: 10 por página, cambiar a 20, navegador de páginas y búsqueda -------------------
await entrarAdmin();
await pagina.getByRole("link", { name: "Administración" }).click();
const cuentas = "#tabla-docentes table.listado > tbody > tr";
await pagina.locator(`${cuentas}:visible`).first().waitFor();
comprobar(await pagina.locator(cuentas).count() === 24 && await visibles(cuentas) === 10, "cuentas: se cargan las 24 y se ven 10");
const barraCuentas = pagina.locator("#tabla-docentes .listado-barra");
const navCuentas = pagina.locator("#tabla-docentes .listado-nav");
comprobar((await navCuentas.locator(".listado-resumen").innerText()) === "1–10 de 24", "resumen «1–10 de 24»");
await navCuentas.getByRole("button", { name: "Página 3" }).click();
comprobar(await visibles(cuentas) === 4 && (await navCuentas.locator(".listado-resumen").innerText()) === "21–24 de 24", "el navegador lleva a la página 3");
const bandas = await pagina.locator(`${cuentas}.banda:visible`).count();
comprobar(bandas === 2, "las filas visibles alternan bandas");
await barraCuentas.getByLabel("Mostrar").selectOption("20");
comprobar(await visibles(cuentas) === 20, "mostrar 20 por página");
await barraCuentas.getByPlaceholder("Buscar en la lista").fill("nunez");
await pagina.waitForTimeout(400);
comprobar(await visibles(cuentas) === 1 && (await pagina.locator(`${cuentas}:visible`).innerText()).includes("Lucía Ñúñez"),
  "la búsqueda encuentra «Lucía Ñúñez» escribiendo «nunez» (sin tildes ni mayúsculas)");
await pagina.locator(`${cuentas}:visible`).hover();
await foto("81-listado-busqueda");
await barraCuentas.getByPlaceholder("Buscar en la lista").fill("");
await pagina.waitForTimeout(400);
await barraCuentas.getByLabel("Mostrar").selectOption("0");
comprobar(await visibles(cuentas) === 24, "mostrar «Todos»");
await barraCuentas.getByLabel("Mostrar").selectOption("10");
await navCuentas.getByRole("button", { name: "Página 2" }).click();
await pagina.locator(`${cuentas}:visible`).nth(3).hover();
await foto("82-listado-cuentas");

// Las preferencias se mantienen al cambiar de vista y volver.
await pagina.getByRole("link", { name: "Panel" }).click();
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.locator(`${cuentas}:visible`).first().waitFor();
comprobar((await navCuentas.locator(".listado-resumen").innerText()) === "11–20 de 24", "al volver sigue en la página 2 con 10 por página");

// Proyectos del centro (13).
const proyectos = "#tabla-proyectos table.listado > tbody > tr";
comprobar(await pagina.locator(proyectos).count() === 13 && await visibles(proyectos) === 10, "proyectos: 13 cargados, 10 visibles");

// Módulos y exportadores también paginan.
await pagina.getByRole("tab", { name: "Módulos" }).click();
await pagina.locator("#tabla-modulos .listado-nav").waitFor();
comprobar(await visibles("#tabla-modulos table.listado > tbody > tr") === 10, "módulos: 10 por página (hay 11)");
comprobar(await pagina.locator("#tabla-exportadores .listado-barra").count() === 1, "exportadores con búsqueda y paginación");
await pagina.getByRole("tab", { name: "Copias de seguridad" }).click();
await pagina.getByRole("button", { name: "Crear una copia ahora" }).click();
await pagina.locator("#tabla-copias .listado-nav").waitFor({ timeout: 60000 });
comprobar(true, "copias de seguridad con búsqueda y paginación");
await pagina.getByRole("tab", { name: "Cuentas y proyectos" }).click();

// Botón «Crear» con icono y título emergente.
const crear = pagina.locator("#f-docente button[type=submit]");
comprobar((await crear.getAttribute("title")) === "Crear la cuenta" && await crear.locator("svg").count() === 1, "«Crear» es un icono con título emergente");

// Al salir se olvidan las preferencias.
await pagina.getByRole("button", { name: "Salir" }).click();
await entrarAdmin();
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.locator(`${cuentas}:visible`).first().waitFor();
comprobar((await navCuentas.locator(".listado-resumen").innerText()) === "1–10 de 24", "tras cerrar la sesión vuelve a 10 por página y a la página 1");
await pagina.getByRole("button", { name: "Salir" }).click();

// --- 2. Docente: grupos y proyectos -----------------------------------------------------------------
await pagina.goto(url);
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Contraseña").fill("clave-admin");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("link", { name: "Mis grupos" }).click();
await pagina.getByRole("button", { name: /2º ESO B/ }).click();
const filasDocente = "#detalle-grupo table.listado > tbody > tr";
await pagina.locator(filasDocente).first().waitFor();
comprobar(await visibles(filasDocente) === 10, "docente: proyectos del grupo, 10 por página");
for (const [selector, titulo] of [["#f-grupo button[type=submit]", "Añadir el grupo"], ["#f-proyecto button[type=submit]", "Crear el proyecto"], ["#f-importar button[type=submit]", "Importar el proyecto"]]) {
  comprobar((await pagina.locator(selector).getAttribute("title")) === titulo, `icono «${titulo}» con título emergente`);
}
await foto("83-docente-proyectos");

// --- 3. Editor: frases paginadas, búsqueda y selección de lo encontrado -----------------------------
await pagina.goto(`${url}/#/proyecto/${proyecto.id}`);
const ejemplos = "#ejemplos ul.listado > li";
await pagina.locator(ejemplos).first().waitFor();
comprobar(await pagina.locator(ejemplos).count() === 35 && await visibles(ejemplos) === 10, "editor: 35 frases cargadas, 10 visibles");
const barraEj = pagina.locator("#panel-clase .listado-barra");
await barraEj.getByPlaceholder("Buscar en la lista").fill("gato");
await pagina.waitForTimeout(400);
comprobar(await visibles(ejemplos) === 7, "la búsqueda «gato» deja 7 frases");
await pagina.getByRole("button", { name: "Seleccionar todos" }).click();
comprobar((await pagina.locator("#barra-seleccion .ayuda").innerText()).startsWith("7"), "«Seleccionar todos» marca solo las 7 encontradas");
for (const [accion, titulo] of [["importar", "Importar .zip"], ["mover", "Mover los seleccionados a la clase elegida"], ["papelera", "A la papelera"], ["anadir", "Añadir la clase"], ["anadir-frases", "Añadir frases"]]) {
  const b = pagina.locator(`[data-accion="${accion}"]`).first();
  comprobar((await b.getAttribute("title")) === titulo && await b.locator("svg").count() === 1, `icono «${titulo}»`);
}
await foto("84-editor-frases");
await pagina.locator('[data-accion="mover"]').click();
await pagina.locator(".aviso").first().waitFor();
await pagina.locator("#panel-clase .listado-resumen", { hasText: "Nada coincide con «gato»" }).waitFor();
comprobar(await pagina.locator(ejemplos).count() === 28, "se mueven las 7 seleccionadas a la otra clase (la búsqueda se conserva y ya no encuentra nada)");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
process.exit(fallos ? 1 : 0);
