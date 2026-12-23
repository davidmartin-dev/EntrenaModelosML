// Comprobación de una instalación recién hecha (fase 8): entra el administrador creado por el
// instalador, crea un proyecto de imágenes, importa el conjunto de flores, entrena con MobileNet,
// prueba el modelo y descarga la página HTML. Pasa a través de Apache/Caddy con HTTPS.
// Uso: node recorrido_fase8.mjs URL USUARIO CLAVE ZIP_FLORES CARPETA_CAPTURAS
import { chromium } from "playwright";
import fs from "node:fs";
const [url, usuario, clave, zip, capturas] = process.argv.slice(2);
const navegador = await chromium.launch({ executablePath: process.env.CHROME || undefined });
const ctx = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 860 }, ignoreHTTPSErrors: true });
const pagina = await ctx.newPage();
const errores = [];
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const t0 = Date.now();
const api = async (metodo, ruta, cuerpo, extra = {}) => {
  const r = await ctx.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" }, ...extra });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const bien = (m) => console.log(`✓ ${m} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);

await pagina.goto(`${url}/#/docentes`);
const f = pagina.locator("#f-docente");
await f.getByLabel("Usuario").fill(usuario);
await f.getByLabel("Contraseña").fill(clave);
await f.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: /Administración|Panel/ }).first().waitFor();
bien("el administrador del instalador entra");
const estado = await api("GET", "/api/admin/estado");
bien(`servidor: ${estado.base_datos.motor}, ${estado.hilos} hilos, Python ${estado.python}`);

const g = await api("POST", "/api/grupos", { nombre: "Prueba de instalación" });
const p = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Flores instalación", clave: "clave1234", tipo: "imagen" });
await api("POST", `/api/proyectos/${p.id}/importar`, undefined, { multipart: { archivo: { name: "flores.zip", mimeType: "application/zip", buffer: fs.readFileSync(zip) } } });
bien("proyecto creado e importadas las fotos");

await pagina.goto(`${url}/#/salir`).catch(() => {});
await ctx.clearCookies();
await pagina.goto(url);
await pagina.locator("#f-entrar").getByLabel("Nombre del proyecto").fill("flores instalación");
await pagina.locator("#f-entrar").getByLabel("Contraseña").fill("clave1234");
await pagina.locator("#f-entrar").getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: "Clases" }).waitFor();
bien("el alumnado entra en el proyecto");
await pagina.goto(`${url}/#/proyecto/modelo`);
await pagina.locator("#estimacion", { hasText: "Tardará" }).waitFor();
await pagina.getByRole("button", { name: "Entrenar", exact: true }).click();
await pagina.locator(".aviso", { hasText: "¡Modelo listo!" }).waitFor({ timeout: 600000 });
bien("modelo MobileNet entrenado por el servicio de trabajadores");
await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
await pagina.screenshot({ path: `${capturas}/81-modelo-entrenado.png`, fullPage: true });

await pagina.goto(`${url}/#/proyecto/pruebas`);
const foto = fs.readdirSync("/tmp/fase8-foto").find((n) => n.endsWith(".jpg"));
await pagina.locator("#p-archivos").setInputFiles(`/tmp/fase8-foto/${foto}`);
await pagina.locator(".veredicto").first().waitFor({ timeout: 120000 });
await pagina.waitForTimeout(500);
await pagina.screenshot({ path: `${capturas}/82-prueba.png`, fullPage: true });
bien(`prueba con ${foto}: ${await pagina.locator(".veredicto").first().innerText()}`);

console.log(errores.length ? "ERRORES: " + errores.join(" | ") : "sin errores en la consola");
await navegador.close();
