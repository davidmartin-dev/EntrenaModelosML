// Idiomas (2.0, fase 7): la web en alemán, francés, italiano y portugués. Comprueba que no se ven
// claves sin traducir, que las páginas del pie avisan de la traducción automática y que el selector
// lo indica. El idioma se elige en el selector del pie. Necesita un servidor con la base de datos vacía.
// Uso: node idiomas.mjs URL CARPETA [IDIOMAS]   (IDIOMAS: «de,fr,it,pt» por defecto)
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
const [url, salida, lista = "de,fr,it,pt"] = process.argv.slice(2);
mkdirSync(salida, { recursive: true });
const b = await chromium.launch();
const errores = [];
const comprobar = (c, m) => (c ? console.log("ok:", m) : (errores.push(m), console.log("FALLO:", m)));
const H = { "X-EntrenaModelosML": "1" };
// Una clave sin traducir se ve como «seccion.clave».
const CLAVE = /(^|\s)[a-z_]+\.[a-z_]+(\.[a-z_]+)*($|\s)/m;

const ad = await b.newContext();
await ad.request.post(`${url}/api/instalacion/admin`, { data: { usuario: "admin", nombre: "Admin", clave: "clave-admin" }, headers: H });
await ad.close();

for (const idioma of lista.split(",")) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 860 } });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errores.push(`${idioma}: ${e.message}`));
  await p.goto(url);
  await p.locator("#selector-idioma option").nth(1).waitFor({ state: "attached" });
  await p.locator("#selector-idioma").selectOption(idioma);
  await p.waitForFunction((i) => document.documentElement.lang === i, idioma);
  await p.waitForTimeout(300);
  comprobar(true, `${idioma}: elegido en el pie`);
  comprobar((await p.locator("#selector-idioma").getAttribute("title"))?.length > 10, `${idioma}: el selector avisa de la traducción automática`);
  await p.screenshot({ path: `${salida}/${idioma}-1-entrada.png` });
  comprobar(!CLAVE.test(await p.locator("body").innerText()), `${idioma}: entrada sin claves a la vista`);

  await p.locator("[data-pagina=acerca]").click();
  await p.locator(".aviso-traduccion").waitFor();
  comprobar(true, `${idioma}: «Acerca de» con aviso de traducción`);
  await p.screenshot({ path: `${salida}/${idioma}-2-acerca.png` });
  await p.keyboard.press("Escape");

  await ctx.request.post(`${url}/api/sesion/usuario`, { data: { usuario: "admin", clave: "clave-admin" }, headers: H });
  for (const [n, ruta] of [["3-panel", "#/panel"], ["4-proyectos", "#/proyectos"], ["5-admin", "#/admin"]]) {
    await p.goto(`${url}/${ruta}`);
    await p.reload();  // el cambio de # no recarga, y la sesión se abrió fuera de la página
    await p.waitForLoadState("networkidle");
    comprobar(await p.locator("#selector-idioma").inputValue() === idioma, `${idioma}: ${ruta} sigue en el idioma elegido`);
    await p.waitForTimeout(500);
    const texto = await p.locator("main").innerText();
    const mal = texto.split("\n").filter((l) => CLAVE.test(l.trim()) && !/\d/.test(l));
    comprobar(mal.length === 0, `${idioma}: ${ruta} sin claves a la vista${mal.length ? " " + mal.slice(0, 3).join(" | ") : ""}`);
    await p.screenshot({ path: `${salida}/${idioma}-${n}.png` });
  }
  await ctx.request.delete(`${url}/api/sesion`, { headers: H }).catch(() => {});
  await ctx.close();
}
await b.close();
console.log(errores.length ? `${errores.length} fallos` : "sin fallos");
process.exit(errores.length ? 1 : 0);
