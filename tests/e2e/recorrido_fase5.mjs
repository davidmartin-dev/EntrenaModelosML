// Recorrido de la fase 5 (sección de Pruebas) en un navegador real.
// Uso: node recorrido_fase5.mjs URL CARPETA_CAPTURAS CARPETA_CONJUNTOS CARPETA_ENTRADAS
//   CARPETA_CONJUNTOS: los .zip de ejemplos/preparar.py (texto_asistente, imagen_flores, audio_ordenes).
//   CARPETA_ENTRADAS: fotos y sonidos que no están en los zip (margarita.jpg, girasol.jpg, tulipan.jpg, si.wav, no.wav).
// El servidor debe tener trabajadores y el extra «redes» (TensorFlow). La cámara y el micrófono
// son los falsos de Chromium (imagen de prueba y pitido).
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas, conjuntos, entradas] = process.argv.slice(2);
fs.mkdirSync(capturas, { recursive: true });
const navegador = await chromium.launch({
  executablePath: process.env.CHROME || "/usr/bin/google-chrome",
  args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
});
const errores = [];
let fallos = 0;
const comprobar = (condicion, texto) => {
  console.log(`${condicion ? "✓" : "✗"} ${texto}`);
  if (!condicion) fallos++;
};

// --- Preparación por la API: proyectos de los tres tipos con sus modelos ------------------
const prep = await navegador.newContext();
const api = async (metodo, ruta, cuerpo, extra = {}) => {
  const r = await prep.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" }, ...extra });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
const g = await api("POST", "/api/grupos", { nombre: "1º ESO A" });
const proyectos = {};
for (const [tipo, nombre, zip] of [["texto", "Asistente", "texto_asistente"], ["imagen", "Flores", "imagen_flores"], ["audio", "Ordenes", "audio_ordenes"]]) {
  const p = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "clave1234", tipo });
  await api("POST", `/api/proyectos/${p.id}/importar`, undefined,
    { multipart: { archivo: { name: `${zip}.zip`, mimeType: "application/zip", buffer: fs.readFileSync(`${conjuntos}/${zip}.zip`) } } });
  proyectos[tipo] = p;
}
const entrenar = async (p, modulo) => {
  const t = await api("POST", `/api/proyectos/${p.id}/entrenar`, { modulo_id: modulo, parametros: {} });
  for (let i = 0; i < 600; i++) {
    const e = await api("GET", `/api/trabajos/${t.id}`);
    if (e.estado === "terminado") return;
    if (["fallido", "cancelado"].includes(e.estado)) throw new Error(`${modulo}: ${e.mensaje}`);
    await new Promise((r) => setTimeout(r, 1000));
  }
  throw new Error(`${modulo}: no termina`);
};
await Promise.all([
  entrenar(proyectos.texto, "texto_naive_bayes").then(() => entrenar(proyectos.texto, "texto_regresion")),
  entrenar(proyectos.imagen, "imagen_knn"),
  entrenar(proyectos.audio, "audio_cnn"),
]);
console.log("modelos entrenados");

const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 } });
const pagina = await contexto.newPage();
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const limpiarAvisos = () => pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
const foto = async (nombre) => { await limpiarAvisos(); await pagina.screenshot({ path: `${capturas}/${nombre}.png`, fullPage: true }); };
const entrar = async (nombre) => {
  await pagina.goto(url);
  const f = pagina.locator("#f-entrar");
  await f.getByLabel("Nombre del proyecto").fill(nombre);
  await f.getByLabel("Contraseña").fill("clave1234");
  await f.getByRole("button", { name: "Entrar" }).click();
  await pagina.getByRole("heading", { name: "Clases" }).waitFor();
};
const tarjetas = pagina.locator(".lista-resultados .resultado-prueba");

// --- 1. Texto: escribir, probar mientras se escribe y comparar dos modelos ---------------
await entrar("asistente");
await pagina.getByRole("link", { name: /3\. Pruebas/ }).click();
await pagina.getByRole("heading", { name: "Probar el modelo" }).waitFor();
comprobar(await pagina.locator("#sin-resultados").isVisible(), "texto: sin resultados al entrar");
await pagina.getByLabel("Escribe una frase").pressSequentially("muchas gracias por todo", { delay: 30 });
await pagina.locator(".resultado-prueba.vivo .veredicto").waitFor();
comprobar((await pagina.locator(".resultado-prueba.vivo .veredicto strong").innerText()) === "dar_gracias",
  "texto: mientras se escribe aparece la tarjeta en vivo («dar_gracias»)");
await pagina.getByLabel("Escribe una frase").fill("hola, ¿qué tal estás?\nnos vemos mañana\n¿me puedes echar una mano?");
await pagina.getByRole("button", { name: "Probar", exact: true }).click();
await tarjetas.nth(2).waitFor();
const veredictos = await pagina.locator(".resultado-prueba .veredicto strong").allInnerTexts();
comprobar(JSON.stringify(veredictos) === JSON.stringify(["saludar", "despedirse", "pedir_ayuda"]),
  `texto: tres frases, tres tarjetas (${veredictos.join(", ")})`);
comprobar(await pagina.locator(".resultado-prueba.vivo").count() === 0, "texto: la prueba a propósito sustituye a la de en vivo");
comprobar(await tarjetas.first().locator(".barras-prueba li").count() === 4, "texto: barras para las cuatro clases");
await pagina.getByLabel("Comparar con otro modelo").check();
await pagina.locator("#p-modelo-2").waitFor();
await pagina.locator(".modelos-prueba.comparando").first().waitFor();
comprobar(await tarjetas.first().locator(".modelo-prueba").count() === 2, "texto: al comparar, cada tarjeta tiene dos modelos");
comprobar(await pagina.locator(".coincidencia").first().isVisible(), "texto: se indica si los dos modelos coinciden");
await foto("51-pruebas-texto-comparar");
await pagina.getByRole("button", { name: "Borrar resultados" }).click();
comprobar(await tarjetas.count() === 0, "texto: borrar resultados");

// --- 2. Imagen (docente): archivos, foto de la cámara y en vivo ---------------------------
await pagina.getByRole("button", { name: "Salir" }).click();
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Contraseña").fill("clave-admin");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.waitForURL(/#\/docente$/);
await pagina.goto(`${url}/#/proyecto/${proyectos.imagen.id}/modelo`);
await pagina.locator("#caja-modelos tbody tr").first().waitFor();
await pagina.locator("#caja-modelos tbody tr").first().getByRole("button", { name: "Probar este modelo" }).click();
await pagina.getByRole("heading", { name: "Probar el modelo" }).waitFor();
comprobar(pagina.url().endsWith(`/proyecto/${proyectos.imagen.id}/pruebas`), "imagen: el botón del registro abre Pruebas");
await pagina.locator("#p-archivos").setInputFiles(["margarita", "girasol", "tulipan"].map((n) => `${entradas}/${n}.jpg`));
await tarjetas.nth(2).waitFor({ timeout: 60000 });
const flores = await pagina.locator(".resultado-prueba .veredicto strong").allInnerTexts();
comprobar(flores.length === 3 && (await pagina.locator(".miniatura-prueba").count()) === 3, `imagen: tres fotos con miniatura (${flores.join(", ")})`);
// Los modelos aciertan un 80-90 % con fotos nuevas: se pide que acierte al menos dos de tres.
comprobar(flores.filter((x, i) => x === ["margarita", "girasol", "tulipan"][i]).length >= 2, "imagen: reconoce al menos dos de las tres flores nuevas");
await foto("52-pruebas-imagen-archivos");
await pagina.getByRole("button", { name: "Cámara" }).click();
await pagina.locator(".camara-viva video").waitFor();
await pagina.waitForFunction(() => document.querySelector(".camara-viva video")?.videoWidth > 0);
await pagina.getByRole("button", { name: "Foto" }).click();
await tarjetas.nth(3).waitFor();
comprobar(true, "imagen: la foto de la cámara se prueba");
await pagina.getByRole("button", { name: "En vivo" }).click();
await pagina.locator(".resultado-prueba.vivo").waitFor();
const primera = await pagina.locator(".resultado-prueba.vivo img").getAttribute("src");
await pagina.waitForFunction((a) => document.querySelector(".resultado-prueba.vivo img")?.getAttribute("src") !== a, primera, { timeout: 15000 });
comprobar(true, "imagen: en vivo la tarjeta se actualiza con fotos nuevas");
await foto("53-pruebas-imagen-camara-en-vivo");
await pagina.getByRole("button", { name: "Parar" }).click();
await pagina.getByRole("button", { name: "Apagar la cámara" }).click();
comprobar(await pagina.locator(".camara-viva").count() === 0, "imagen: se apaga la cámara");

// --- 3. Audio (alumnado): archivos y micrófono ------------------------------------------
await pagina.getByRole("button", { name: "Salir" }).click();
await entrar("ordenes");
await pagina.goto(`${url}/#/proyecto/pruebas`);
await pagina.getByRole("heading", { name: "Probar el modelo" }).waitFor();
await pagina.locator("#p-archivos").setInputFiles(["si", "no", "izquierda"].map((n) => `${entradas}/${n}.wav`));
await tarjetas.nth(2).waitFor({ timeout: 60000 });
const ordenes = await pagina.locator(".resultado-prueba .veredicto strong").allInnerTexts();
comprobar(await pagina.locator(".resultado-prueba audio").count() === 3, `audio: tres sonidos con reproductor (${ordenes.join(", ")})`);
comprobar(await tarjetas.first().locator(".barras-prueba li").count() === 4, "audio: barras para las cuatro órdenes");
await pagina.getByRole("button", { name: "Micrófono" }).click();
await pagina.locator(".microfono-vivo").waitFor();
await pagina.getByRole("button", { name: "Grabar 1 segundo" }).click();
await tarjetas.nth(3).waitFor({ timeout: 15000 });
comprobar(true, "audio: se graba y se prueba un segundo del micrófono");
await pagina.getByRole("button", { name: "Escuchar en continuo" }).click();
await pagina.locator(".resultado-prueba.vivo .veredicto").waitFor({ timeout: 15000 });
comprobar(true, "audio: escuchar en continuo actualiza la tarjeta en vivo");
await foto("54-pruebas-audio-microfono");
await pagina.getByRole("button", { name: "Parar" }).click();
await pagina.getByRole("button", { name: "Apagar el micrófono" }).click();
const clases = (await api("GET", `/api/proyectos/${proyectos.audio.id}/clases`)).clases;
comprobar(clases.reduce((a, c) => a + c.num_ejemplos, 0) === 240, "probar no añade ejemplos al proyecto");

comprobar(errores.length === 0, errores.length ? `errores en la consola: ${errores.join(" | ")}` : "sin errores en la consola");
await navegador.close();
process.exit(fallos ? 1 : 0);
