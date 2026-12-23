// Capturas del manual del docente y de la guía del alumnado (docs/img/manual/).
// Uso: node capturas_manual.mjs URL CARPETA_CAPTURAS CARPETA_CONJUNTOS FOTO_DE_PRUEBA
// El servidor debe arrancar con una base de datos vacía y con trabajadores.
// CARPETA_CONJUNTOS tiene texto_asistente.zip, imagen_flores.zip y audio_ordenes.zip (ejemplos/preparar.py).
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas, conjuntos, foto_prueba] = process.argv.slice(2);
const navegador = await chromium.launch({ executablePath: process.env.CHROME || undefined,
  args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream",
    // Vídeo de la cámara simulada (opcional): ffmpeg -loop 1 -i foto.jpg -t 2 -r 10 -s 640x480 -pix_fmt yuv420p camara.y4m
    ...(process.env.VIDEO_CAMARA ? [`--use-file-for-fake-video-capture=${process.env.VIDEO_CAMARA}`] : [])] });
const errores = [];
const nuevaPagina = async () => {
  const ctx = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 800 }, permissions: ["camera", "microphone"] });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => errores.push(e.message));
  p.on("console", (m) => m.type() === "error" && errores.push(m.text()));
  return p;
};
const sinAvisos = (p) => p.evaluate(() => document.getElementById("avisos")?.replaceChildren());
const foto = async (p, nombre, { completa = false, elemento = null } = {}) => {
  await sinAvisos(p);
  // Sin el foco en el contenido principal (la web lo enfoca al cambiar de vista y lo recuadra).
  await p.evaluate(() => { if (document.activeElement?.id === "contenido") document.activeElement.blur(); });
  await p.waitForTimeout(300);
  if (elemento) await p.locator(elemento).first().screenshot({ path: `${capturas}/${nombre}.png` });
  else await p.screenshot({ path: `${capturas}/${nombre}.png`, fullPage: completa });
  console.log(`✓ ${nombre}`);
};
const api = (p) => async (metodo, ruta, cuerpo, extra = {}) => {
  const r = await p.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" }, ...extra });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};

// --- Preparación por la API: administrador, docente, grupo y tres proyectos con ejemplos ---------
const admin = await nuevaPagina();
const a = api(admin);
await a("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Administración", clave: "clave-admin" });
await a("POST", "/api/admin/docentes", { usuario: "ana", nombre: "Ana López", clave: "clave-ana-1", rol: "docente" });
const docente = await nuevaPagina();
const d = api(docente);
await d("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await d("POST", "/api/grupos", { nombre: "2º ESO B" });
const instrucciones = {
  texto: "## Reto: un asistente que entiende\n\nEnseña al modelo a reconocer **saludos**, **despedidas**, **peticiones de ayuda** y **gracias**.\n\n1. Escribe al menos 20 frases de cada clase, cada una distinta.\n2. Entrena y prueba con frases nuevas en *Pruebas*.\n3. Descárgalo para TurboWarp y haz que tu personaje conteste.\n\n> Pista: usa frases cortas y largas, formales e informales.",
  imagen: "## Reto: ¿qué flor es?\n\n1. Revisa las fotos de cada clase y borra las que no sirvan.\n2. Entrena con MobileNet.\n3. Prueba con fotos que no estén en las clases.",
  audio: "## Reto: órdenes de voz\n\nGraba cada orden 20 veces, con voces distintas y algo de ruido de fondo.",
};
const proyectos = {};
for (const [tipo, nombre, zip] of [["texto", "Asistente 2B", "texto_asistente"], ["imagen", "Flores 2B", "imagen_flores"], ["audio", "Órdenes 2B", "audio_ordenes"]]) {
  const p = await d("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "girasol-2b", tipo, instrucciones: instrucciones[tipo] });
  await d("POST", `/api/proyectos/${p.id}/importar`, undefined,
    { multipart: { archivo: { name: `${zip}.zip`, mimeType: "application/zip", buffer: fs.readFileSync(`${conjuntos}/${zip}.zip`) } } });
  proyectos[tipo] = p;
}
const entrenar = async (p, modulo) => {
  const t = await d("POST", `/api/proyectos/${p.id}/entrenar`, { modulo_id: modulo, parametros: {} });
  for (let i = 0; i < 600; i++) {
    const e = await d("GET", `/api/trabajos/${t.id}`);
    if (e.estado === "terminado") return;
    if (["fallido", "cancelado"].includes(e.estado)) throw new Error(`${modulo}: ${e.mensaje}`);
    await new Promise((r) => setTimeout(r, 1000));
  }
  throw new Error(`${modulo}: no termina`);
};
await Promise.all([
  entrenar(proyectos.texto, "texto_naive_bayes").then(() => entrenar(proyectos.texto, "texto_regresion")),
  entrenar(proyectos.audio, "audio_mfcc"),
  entrenar(proyectos.imagen, "imagen_knn"),
]);
console.log("✓ datos preparados");

// --- Docente ---------------------------------------------------------------------------------------
const pd = await nuevaPagina();
await pd.goto(url);
await pd.locator("#f-entrar").waitFor();
await foto(pd, "01-portada");
await pd.goto(`${url}/#/docentes`);
await pd.locator("#f-docente").getByLabel("Usuario").fill("ana");
await pd.locator("#f-docente").getByLabel("Contraseña").fill("clave-ana-1");
await foto(pd, "02-acceso-docente");
await pd.locator("#f-docente").getByRole("button", { name: "Entrar" }).click();
await pd.getByRole("heading", { name: "Hola, Ana López" }).waitFor();
await pd.locator("#lista-grupos button").first().click();
await pd.locator(".codigo").first().waitFor();
await pd.locator("#detalle-grupo tbody tr").nth(2).waitFor();
await foto(pd, "03-grupos-y-proyectos", { completa: true });
const fp = pd.locator("#f-proyecto").first();
await fp.getByLabel("Nombre del proyecto").fill("Frutas 2B");
await fp.getByLabel("¿Qué quieres reconocer?").selectOption("imagen");
await fp.getByLabel("Contraseña del proyecto").fill("fresas-2b");
await fp.getByLabel(/Instrucciones para el alumnado/).fill(instrucciones.imagen);
await fp.getByRole("button", { name: "Vista previa" }).click();
await fp.locator(".vista-previa").waitFor();
await foto(pd, "04-nuevo-proyecto", { elemento: "#f-proyecto" });
await pd.goto(`${url}/#/proyecto/${proyectos.texto.id}/modelo`);
await pd.locator("#caja-modelos tbody tr").first().waitFor();
await foto(pd, "06-proyecto-desde-docente");

// --- Alumnado: proyecto de imágenes ------------------------------------------------------------------
const pa = await nuevaPagina();
await pa.goto(url);
const fe = pa.locator("#f-entrar");
await fe.getByLabel("Nombre del proyecto").fill("flores 2b");
await fe.getByLabel("Contraseña").fill("girasol-2b");
await foto(pa, "10-entrar-proyecto");
await fe.getByRole("button", { name: "Entrar" }).click();
await pa.getByRole("heading", { name: /Instrucciones/ }).waitFor();
await foto(pa, "11-instrucciones");
await pa.keyboard.press("Escape");
await pa.getByRole("heading", { name: "Clases" }).waitFor();
await pa.locator("#ejemplos img").first().waitFor();
await foto(pa, "12-clases-imagen");
await pa.locator("[data-captura=camara]").click();
await pa.locator("dialog.captura video").waitFor();
await pa.waitForTimeout(1500);
await foto(pa, "12b-camara", { elemento: "dialog.captura" });
await pa.keyboard.press("Escape");
await pa.goto(`${url}/#/proyecto/modelo`);
await pa.locator("#estimacion", { hasText: "Tardará" }).waitFor();
await foto(pa, "13-generar-modelo", { completa: true });
await pa.getByRole("radio", { name: /MobileNet/ }).first().check();
await pa.getByRole("button", { name: "Entrenar", exact: true }).click();
await pa.waitForFunction(() => Number(document.querySelector("#caja-entrenar [role=progressbar]")?.getAttribute("aria-valuenow")) >= 15, null, { timeout: 120000 });
await foto(pa, "14-entrenando", { elemento: "#caja-entrenar" });
await pa.locator(".aviso", { hasText: "¡Modelo listo!" }).waitFor({ timeout: 300000 });
await pa.locator("#caja-modelos tbody tr").nth(1).waitFor();
await foto(pa, "15-registro-modelos", { elemento: "#caja-modelos" });
await pa.locator("#caja-modelos tbody tr").first().getByRole("button", { name: "Ver la ficha" }).click();
await pa.locator(".ficha-modelo .matriz").waitFor();
await foto(pa, "16-ficha-modelo", { elemento: "#dialogo" });
await pa.keyboard.press("Escape");
await pa.goto(`${url}/#/proyecto/pruebas`);
await pa.locator("#p-archivos").setInputFiles(foto_prueba);
await pa.locator(".veredicto").first().waitFor({ timeout: 120000 });
await foto(pa, "17-pruebas-imagen", { completa: true });
await pa.locator("#b-limpiar").click();
await pa.locator("#p-comparar").check();
await pa.locator("#p-archivos").setInputFiles(foto_prueba);
await pa.waitForFunction(() => document.querySelectorAll(".veredicto").length >= 2, null, { timeout: 120000 });
await foto(pa, "18-comparar-modelos", { completa: true });
await pa.goto(`${url}/#/proyecto/descargas`);
await pa.locator("[data-destino]").first().waitFor();
await foto(pa, "19-descargas", { completa: true });
await pa.locator('[data-destino="turbowarp"] [data-accion="instrucciones"]').click();
await pa.locator("#dialogo").waitFor();
await pa.waitForTimeout(500);
await foto(pa, "20-instrucciones-turbowarp", { elemento: "#dialogo" });
await pa.keyboard.press("Escape");

// --- Alumnado: proyecto de texto y de audio -----------------------------------------------------------
const pt = await nuevaPagina();
const t = api(pt);
await t("POST", "/api/sesion/proyecto", { nombre: "Asistente 2B", clave: "girasol-2b" });
await pt.goto(`${url}/#/proyecto`);
await pt.keyboard.press("Escape").catch(() => {});
await pt.getByRole("heading", { name: "Clases" }).waitFor();
await pt.keyboard.press("Escape");
await pt.waitForTimeout(500);
await foto(pt, "21-clases-texto");
await pt.goto(`${url}/#/proyecto/pruebas`);
await pt.locator("#p-texto").fill("muchísimas gracias por todo");
await pt.locator("#b-probar-texto").click();
await pt.locator(".veredicto").first().waitFor();
await foto(pt, "22-pruebas-texto", { completa: true });
const pau = await nuevaPagina();
await api(pau)("POST", "/api/sesion/proyecto", { nombre: "Órdenes 2B", clave: "girasol-2b" });
await pau.goto(`${url}/#/proyecto`);
await pau.getByRole("heading", { name: "Clases" }).waitFor();
await pau.keyboard.press("Escape");
await pau.waitForTimeout(800);
await foto(pau, "23-clases-audio");

// El panel de seguimiento, ya con actividad del alumnado.
await pd.goto(`${url}/#/panel`);
await pd.getByRole("heading", { name: "Panel de seguimiento" }).waitFor();
await pd.waitForTimeout(1500);
await foto(pd, "05-seguimiento", { completa: true });

console.log(errores.length ? "ERRORES: " + errores.join(" | ") : "sin errores en la consola");
await navegador.close();
