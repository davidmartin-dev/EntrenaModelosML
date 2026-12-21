// Recorrido de la fase 6 (sección de Descargas) en un navegador real.
// Uso: node recorrido_fase6.mjs URL CARPETA_CAPTURAS CARPETA_CONJUNTOS
//   CARPETA_CONJUNTOS: los .zip de ejemplos/preparar.py (texto_asistente, imagen_flores, audio_ordenes).
// El servidor debe tener trabajadores y el extra «redes» (TensorFlow). Si además está en marcha
// el servicio de compilación (`entrenamodelosml compilador`) con el núcleo de UNO R4, se comprueba
// también la cola de compilación.
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas, conjuntos] = process.argv.slice(2);
fs.mkdirSync(capturas, { recursive: true });
const navegador = await chromium.launch({ executablePath: process.env.CHROME || undefined });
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
  const p = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "1234", tipo });
  await api("POST", `/api/proyectos/${p.id}/importar`, undefined,
    { multipart: { archivo: { name: `${zip}.zip`, mimeType: "application/zip", buffer: fs.readFileSync(`${conjuntos}/${zip}.zip`) } } });
  proyectos[tipo] = p;
}
const entrenar = async (p, modulo) => {
  const t = await api("POST", `/api/proyectos/${p.id}/entrenar`, { modulo_id: modulo, parametros: {} });
  for (let i = 0; i < 900; i++) {
    const e = await api("GET", `/api/trabajos/${t.id}`);
    if (e.estado === "terminado") return;
    if (["fallido", "cancelado"].includes(e.estado)) throw new Error(`${modulo}: ${e.mensaje}`);
    await new Promise((r) => setTimeout(r, 1000));
  }
  throw new Error(`${modulo}: no termina`);
};
await Promise.all([
  entrenar(proyectos.texto, "texto_naive_bayes").then(() => entrenar(proyectos.texto, "texto_regresion")),
  entrenar(proyectos.imagen, "imagen_mobilenet96"),
  entrenar(proyectos.audio, "audio_cnn"),
]);
console.log("modelos entrenados");

const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, acceptDownloads: true });
const pagina = await contexto.newPage();
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const limpiarAvisos = () => pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
const foto = async (nombre, completa = true) => { await pagina.screenshot({ path: `${capturas}/${nombre}.png`, fullPage: completa }); };
const entrar = async (nombre) => {
  await contexto.clearCookies();
  await pagina.goto(url);
  const f = pagina.locator("#f-entrar");
  await f.getByLabel("Nombre del proyecto").fill(nombre);
  await f.getByLabel("Contraseña").fill("1234");
  await f.getByRole("button", { name: "Entrar" }).click();
  await pagina.getByRole("heading", { name: "Clases" }).waitFor();
};
const tarjeta = (destino) => pagina.locator(`.tarjeta.destino[data-destino="${destino}"]`);
const descargar = async (destino, segundos = 120) => {
  const espera = pagina.waitForEvent("download", { timeout: segundos * 1000 });
  await tarjeta(destino).getByRole("button", { name: /Descargar/ }).click();
  const d = await espera;
  await pagina.locator(".aviso-info").last().waitFor();
  return d;
};

// --- 1. Texto: lista de destinos, instrucciones y descargas ------------------------------
await entrar("asistente");
await pagina.getByRole("link", { name: /4\. Descargas/ }).click();
await pagina.getByRole("heading", { name: "Llevar el modelo a otro sitio" }).waitFor();
await pagina.locator(".tarjeta.destino").first().waitFor();
const nombres = await pagina.locator(".tarjeta.destino h3").evaluateAll((h) => h.map((x) => x.firstChild.textContent.trim()));
comprobar(nombres.join("|") === "TurboWarp|App Inventor|ESP32-S3|ESP32-P4|Arduino UNO R4|Librería Python 3|Página web (HTML)",
  `texto: siete destinos (${nombres.join(", ")})`);
await foto("61-descargas-texto");

await tarjeta("turbowarp").getByRole("button", { name: "Instrucciones" }).click();
await pagina.locator("#dialogo .markdown h3").first().waitFor();
comprobar((await pagina.locator("#dialogo-titulo").innerText()) === "TurboWarp", "instrucciones de TurboWarp en una ventana");
await foto("62-descargas-instrucciones", false);
await pagina.locator("#dialogo").getByRole("button", { name: "Cerrar" }).click();

let d = await descargar("turbowarp");
comprobar(d.suggestedFilename() === "asistente_turbowarp.zip", `TurboWarp: ${d.suggestedFilename()}`);
d = await descargar("python");
comprobar(d.suggestedFilename() === "asistente_python.zip", `Python: ${d.suggestedFilename()}`);
d = await descargar("html");
comprobar(d.suggestedFilename() === "asistente.html", `HTML: ${d.suggestedFilename()}`);

// UNO R4 con la comprobación de compilación. Solo se puede marcar si el servicio de compilación
// (`entrenamodelosml compilador`) está en marcha con arduino-cli y el núcleo de la placa.
const uno = tarjeta("unor4");
const casilla = uno.getByLabel(/Comprobar que compila/);
const conCompilacion = await casilla.isEnabled();
if (!conCompilacion) comprobar((await uno.innerText()).includes("servicio de compilación"), "UNO R4: explica por qué no se puede comprobar");
await uno.getByLabel("Placa", { exact: true }).selectOption({ label: "Arduino UNO R4 WiFi" });
comprobar(await uno.getByLabel("Qué reconoce la placa").count() === 0, "UNO R4: sin elección de entrada (solo el ordenador por USB)");
if (conCompilacion) await casilla.check();
await limpiarAvisos();
d = await descargar("unor4");
const contenido = fs.readFileSync(await d.path());
comprobar(d.suggestedFilename() === "asistente_unor4.zip" && contenido.includes("asistente/asistente.ino"),
  `UNO R4: ${d.suggestedFilename()} con el sketch (se descarga sin esperar a compilar)`);
if (conCompilacion) {
  const fila = pagina.locator(".compilaciones tbody tr").first();
  await fila.waitFor();
  comprobar(/En cola|Compilando/.test(await fila.innerText()), "UNO R4: la comprobación aparece en la cola de compilación");
  await foto("63-descargas-compilacion-en-cola");
  await fila.locator(".estado-compilacion-correcta, .estado-compilacion-fallida").waitFor({ timeout: 600_000 });
  comprobar(await fila.locator(".estado-compilacion-correcta").count() === 1, "UNO R4: el servicio de compilación dice que compila");
  await foto("63b-descargas-compilacion-terminada");
}

// --- 2. Imágenes: placa ESP32-S3 con cámara -----------------------------------------------
await entrar("flores");
await pagina.getByRole("link", { name: /4\. Descargas/ }).click();
await tarjeta("esp32s3").waitFor();
const s3 = tarjeta("esp32s3");
await s3.getByLabel("Placa", { exact: true }).selectOption({ label: "XIAO ESP32S3 Sense (Seeed Studio)" });
await s3.getByLabel("Qué reconoce la placa").selectOption({ label: "La cámara de la placa" });
await foto("64-descargas-imagen-placa");
d = await descargar("esp32s3");
comprobar(d.suggestedFilename() === "flores_esp32s3.zip" && fs.readFileSync(await d.path()).includes("flores/camara.h"),
  `ESP32-S3 con cámara: ${d.suggestedFilename()} con camara.h`);

// --- 3. Audio: desde el registro de modelos, con el modelo ya elegido ---------------------
await entrar("ordenes");
await pagina.getByRole("link", { name: /2\. Generar modelo/ }).click();
await pagina.locator("table.tabla tbody tr").first().waitFor();
await foto("65-registro-con-descargar");
await pagina.locator("table.tabla tbody tr").first().getByRole("button", { name: "Descargar este modelo" }).click();
await pagina.getByRole("heading", { name: "Llevar el modelo a otro sitio" }).waitFor();
await tarjeta("appinventor").waitFor();
comprobar((await pagina.evaluate(() => location.hash)) === "#/proyecto/descargas", "registro → Descargas");
d = await descargar("appinventor");
comprobar(d.suggestedFilename() === "ordenes_appinventor.zip", `App Inventor: ${d.suggestedFilename()}`);
await foto("66-descargas-audio");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
process.exit(fallos ? 1 : 0);
