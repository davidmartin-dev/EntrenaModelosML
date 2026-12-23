// Recorrido de las mejoras de usabilidad previas a la fase 6: progreso al importar y exportar
// .zip y ayuda ampliada «Saber más...» de los algoritmos.
// Uso: node recorrido_usabilidad.mjs URL CARPETA_CAPTURAS imagen_flores.zip
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas, zip] = process.argv.slice(2);
fs.mkdirSync(capturas, { recursive: true });
const navegador = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome" });
const errores = [];
let fallos = 0;
const comprobar = (condicion, texto) => {
  console.log(`${condicion ? "✓" : "✗"} ${texto}`);
  if (!condicion) fallos++;
};
const prep = await navegador.newContext();
const api = async (metodo, ruta, cuerpo) => {
  const r = await prep.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
const g = await api("POST", "/api/grupos", { nombre: "1º ESO A" });
await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Flores", clave: "clave1234", tipo: "imagen" });

const pagina = await (await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 860 }, acceptDownloads: true })).newPage();
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
await pagina.goto(url);
await pagina.locator("#f-entrar").getByLabel("Nombre del proyecto").fill("flores");
await pagina.locator("#f-entrar").getByLabel("Contraseña").fill("clave1234");
await pagina.locator("#f-entrar").getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: "Clases" }).waitFor();

// 1. Importar un .zip: la ventana muestra la subida y luego los ejemplos procesados.
await pagina.locator("#i-importar").setInputFiles(zip);
const ventana = pagina.locator("dialog.progreso-operacion");
await ventana.waitFor();
await ventana.locator(".estado-progreso", { hasText: /Procesando los ejemplos: \d+ de \d+/ }).waitFor({ timeout: 30000 });
const valor = await ventana.locator("progress").getAttribute("value");
comprobar(Number(valor) > 0 && Number(valor) < 1, `importar: la barra avanza mientras se procesan los ejemplos (${Math.round(valor * 100)} %)`);
await pagina.screenshot({ path: `${capturas}/61-importar-progreso.png` });
await ventana.waitFor({ state: "detached", timeout: 120000 });
comprobar(await pagina.locator(".aviso", { hasText: /180/ }).count() > 0, "importar: al terminar se cierra la ventana y se avisa de los 180 ejemplos");

// 2. Exportar: ventana de preparación y descarga.
const [descarga] = await Promise.all([
  pagina.waitForEvent("download", { timeout: 60000 }),
  pagina.getByRole("button", { name: /Exportar/ }).click(),
]);
comprobar((await descarga.suggestedFilename()) === "Flores.zip", "exportar: se descarga Flores.zip");
comprobar(await ventana.count() === 0, "exportar: la ventana de progreso se cierra al terminar");

// 3. «Saber más...» en el paso 2.
await pagina.goto(`${url}/#/proyecto/modelo`);
await pagina.locator(".como-aprende summary").click();
await pagina.getByRole("link", { name: "Saber más..." }).click();
const dialogo = pagina.locator("#dialogo");
await dialogo.locator(".markdown h3").first().waitFor();
comprobar((await dialogo.locator(".markdown h3").allInnerTexts()).some((x) => x.startsWith("Tasa de aprendizaje")),
  "saber más: la ventana explica los parámetros avanzados");
await dialogo.screenshot({ path: `${capturas}/62-saber-mas.png` });
await dialogo.getByRole("button", { name: "Cerrar" }).click();
// En inglés, el texto llega en inglés.
await pagina.locator("#selector-idioma").selectOption("en");
await pagina.locator(".como-aprende summary", { hasText: "How does it learn?" }).click();
await pagina.getByRole("link", { name: "Learn more..." }).click();
await dialogo.locator("#dialogo-titulo", { hasText: "Image recogniser" }).waitFor();
comprobar(true, "saber más: en inglés llega el texto en inglés");
await dialogo.getByRole("button", { name: "Close" }).click();

comprobar(errores.length === 0, errores.length ? `errores en la consola: ${errores.join(" | ")}` : "sin errores en la consola");
await navegador.close();
process.exit(fallos ? 1 : 0);
