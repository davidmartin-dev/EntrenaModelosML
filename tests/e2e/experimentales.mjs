// Módulos experimentales (2.0, fase 5): instalar los .zip, marcas «Experimental», instalar PyTorch desde
// el panel, «Entiende frases» y descargas ESP-DL.
// Uso: node experimentales.mjs URL DIST FLORES.zip CARPETA
import { chromium } from "playwright";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
const [url, dist, flores, salida] = process.argv.slice(2);
mkdirSync(`${salida}/zips`, { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 }, acceptDownloads: true });
const p = await ctx.newPage();
const errores = [];
const fallo = (m) => { errores.push(m); console.log("FALLO:", m); };
const comprobar = (c, m) => (c ? console.log("ok:", m) : fallo(m));
p.on("pageerror", (e) => errores.push(e.message));
p.on("console", (m) => m.type() === "error" && !/Failed to load resource/.test(m.text()) && errores.push(m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (metodo, ruta, data, multipart) => {
  const r = await ctx.request.fetch(`${url}${ruta}`, multipart ? { method: metodo, multipart, headers: H, timeout: 600000 } : { method: metodo, data, headers: H, timeout: 600000 });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const esperarTrabajo = async (id) => {
  for (let i = 0; i < 1200; i++) {
    const e = await api("GET", `/api/trabajos/${id}`);
    if (e.estado === "terminado") return e;
    if (e.estado === "error" || e.estado === "cancelado") throw new Error(`trabajo ${id}: ${e.mensaje}`);
    await p.waitForTimeout(1000);
  }
  throw new Error("tiempo agotado");
};

// --- Administración: instalar los dos .zip ---------------------------------------------------
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/admin/docentes", { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" });
for (const z of ["texto_frases-0.1.0.zip", "espdl-0.2.0.zip"]) {
  const r = await api("POST", "/api/admin/paquetes", null, { archivo: { name: z, mimeType: "application/zip", buffer: readFileSync(`${dist}/${z}`) }, reemplazar: "false" });
  console.log("instalado:", JSON.stringify(r));
}
for (let i = 0; i < 600; i++) {
  const m = (await api("GET", "/api/admin/modulos")).modulos.find((x) => x.id === "texto_frases");
  if (m.prueba && !["pendiente", "en_curso", "probando"].includes(m.prueba)) { comprobar(m.prueba === "correcto" && m.habilitado, `prueba de «Entiende frases»: ${m.prueba} ${m.prueba_mensaje ?? ""}`); break; }
  await p.waitForTimeout(1000);
}

await p.goto(`${url}/#/admin`);
await p.locator("#pestana-modulos").click();
await p.locator('tr[data-id="espdl"]').waitFor();
const filaEspdl = p.locator('tr[data-id="espdl"]');
comprobar(await filaEspdl.locator(".etiqueta-experimental").count() === 1, "ESP-DL marcado como experimental");
comprobar(await p.locator('tr[data-id="texto_frases"] .etiqueta-experimental').count() === 1, "«Entiende frases» marcado como experimental");
const faltan = await filaEspdl.locator(".texto-aviso").innerText().catch(() => "");
comprobar(/torch/.test(faltan), `ESP-DL dice qué le falta: ${faltan}`);
await p.locator('input[data-listado="admin-modulos"]').fill("frases");
await p.waitForTimeout(500);
await p.locator('tr[data-id="texto_frases"]').scrollIntoViewIfNeeded();
await p.locator('tr[data-id="texto_frases"]').screenshot({ path: `${salida}/f5-admin-frases.png` });
await p.screenshot({ path: `${salida}/f5-admin-modulos.png`, fullPage: true });
await filaEspdl.scrollIntoViewIfNeeded();
await filaEspdl.screenshot({ path: `${salida}/f5-admin-espdl.png` });

// Instalar PyTorch y esp-ppq con el botón de la fila (pip de verdad).
await filaEspdl.locator('button[data-accion="dependencias"]').click();
const dialogo = p.locator("dialog[open]");
await dialogo.waitFor();
const textoDialogo = await dialogo.innerText();
comprobar(/--ignore-requires-python/.test(textoDialogo) && /download\.pytorch\.org/.test(textoDialogo) && /1,5 GB|1.5 GB/.test(textoDialogo), "el diálogo enseña la orden de pip y el espacio");
await dialogo.screenshot({ path: `${salida}/f5-dialogo-pytorch.png` });
const inicio = Date.now();
await dialogo.locator("button.principal, button[value=aceptar]").first().click();
await p.locator(".avisos, .aviso").filter({ hasText: /instalados|instalado/ }).first().waitFor({ timeout: 1800000 }).catch(() => fallo("no llegó el aviso de paquetes instalados"));
console.log(`pip tardó ${Math.round((Date.now() - inicio) / 1000)} s`);
await p.waitForTimeout(1500);
await p.screenshot({ path: `${salida}/f5-admin-instalado.png` });
const ex = (await api("GET", "/api/admin/exportadores")).exportadores.find((x) => x.id === "espdl");
comprobar(ex.faltan.length === 0, `ESP-DL ya tiene sus paquetes (${ex.instalacion?.estado})`);
await api("DELETE", "/api/sesion");

// --- Docente: «Entiende frases» ------------------------------------------------------------------
await api("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await api("POST", "/api/grupos", { nombre: "1º ESO" });
const pt = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Asistente", clave: "asistente1", tipo: "texto" });
const FRASES = {
  saludos: ["hola", "buenos días", "buenas tardes", "hola qué tal", "hey hola", "buenas noches", "qué pasa", "hola a todos", "muy buenas", "saludos"],
  despedidas: ["adiós", "hasta luego", "nos vemos", "hasta mañana", "chao", "hasta pronto", "me voy ya", "hasta la próxima", "que vaya bien", "un abrazo, adiós"],
  tiempo: ["va a llover", "hace mucho sol", "qué frío hace", "hace calor", "está nublado", "nieva", "hay tormenta", "qué viento", "llueve mucho", "mañana hará buen tiempo"],
};
for (const [nombre, frases] of Object.entries(FRASES)) {
  const c = await api("POST", `/api/proyectos/${pt.id}/clases`, { nombre });
  await api("POST", `/api/proyectos/${pt.id}/clases/${c.id}/frases`, { texto: frases.join("\n") });
}
const tf = await api("POST", `/api/proyectos/${pt.id}/entrenar`, { modulo_id: "texto_frases", parametros: {} });
const ef = await esperarTrabajo(tf.id);
const mf = ef.modelo_id ?? ef.resultado?.modelo_id;
for (const frase of ["hola chicos", "me marcho, hasta otra", "creo que lloverá esta tarde", "good morning", "it is raining"]) {
  const r = await api("POST", `/api/proyectos/${pt.id}/probar`, null, { modelos: String(mf), texto: frase }).catch((e) => ({ error: e.message }));
  console.log(`«${frase}» →`, JSON.stringify(r).slice(0, 220));
}

// --- Docente: imagen con ESP-DL --------------------------------------------------------------
const pi = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Flores", clave: "flores123", tipo: "imagen" });
await api("POST", `/api/proyectos/${pi.id}/importar`, null, { archivo: { name: "imagen_flores.zip", mimeType: "application/zip", buffer: readFileSync(flores) } });
const modelos = {};
for (const modulo of ["imagen_mobilenet96", "imagen_cnn"]) {
  const t = await api("POST", `/api/proyectos/${pi.id}/entrenar`, { modulo_id: modulo, parametros: {} });
  const e = await esperarTrabajo(t.id);
  modelos[modulo] = e.modelo_id ?? e.resultado?.modelo_id;
  console.log("entrenado:", modulo, modelos[modulo]);
}
for (const [modulo, id] of Object.entries(modelos)) {
  const d = await api("GET", `/api/proyectos/${pi.id}/modelos/${id}/descargas`);
  const destinos = d.destinos.map((x) => x.destino);
  comprobar(destinos.includes("esp32s3_espdl") && destinos.includes("esp32p4_espdl"), `${modulo}: destinos ${destinos.join(", ")}`);
  comprobar(d.destinos.find((x) => x.destino === "esp32s3_espdl")?.experimental === true, `${modulo}: ESP-DL va marcado`);
  for (const [destino, opciones] of [["esp32s3_espdl", { entrada: "camara", placa_s3: "xiao_esp32s3" }], ["esp32p4_espdl", {}]]) {
    const inicio = Date.now();
    const r = await ctx.request.get(`${url}/api/proyectos/${pi.id}/modelos/${id}/descargar/${destino}`, { params: { opciones: JSON.stringify(opciones) }, headers: H, timeout: 1800000 });
    comprobar(r.ok(), `descarga ${modulo} ${destino}: ${r.status()} en ${Math.round((Date.now() - inicio) / 1000)} s ${r.ok() ? "" : await r.text()}`);
    if (r.ok()) writeFileSync(`${salida}/zips/${modulo}_${destino}.zip`, await r.body());
  }
}
await api("DELETE", "/api/sesion");

// La elección de algoritmo, como la ve el alumnado.
await p.goto(url);
await p.waitForSelector("#f-entrar");
await p.locator("#f-entrar [name=nombre]").fill("Asistente");
await p.locator("#f-entrar [name=clave]").fill("asistente1");
await p.locator("#f-entrar [type=submit]").click();
await p.waitForTimeout(1500);
await p.getByRole("link", { name: /2\. Generar/ }).click();
await p.locator('input[name=__algoritmo][value="texto_frases"]').waitFor();
await p.locator('input[name=__algoritmo][value="texto_frases"]').check();
await p.waitForTimeout(500);
const opcion = p.locator("label.opcion-algoritmo.elegida");
comprobar(await opcion.locator(".etiqueta-experimental").count() === 1, "la elección de algoritmo marca «Entiende frases»");
comprobar(await opcion.locator(".texto-aviso").count() === 1, "aviso de algoritmo experimental");
const ultimo = await p.locator("label.opcion-algoritmo strong").last().innerText();
comprobar(/frases/i.test(ultimo), `«Entiende frases» va al final de la lista (${ultimo})`);
await p.locator("#f-entrenar").screenshot({ path: `${salida}/f5-algoritmo-frases.png` });
await p.goto(`${url}/#/salir`).catch(() => {});
await ctx.clearCookies();

// La tarjeta de descarga, como la ve el alumnado.
await p.goto(url);
await p.waitForSelector("#f-entrar");
await p.locator("#f-entrar [name=nombre]").fill("Flores");
await p.locator("#f-entrar [name=clave]").fill("flores123");
await p.locator("#f-entrar [type=submit]").click();
await p.waitForTimeout(1500);
await p.getByRole("link", { name: /4\. Descargas/ }).click();
await p.locator('.tarjeta.destino[data-destino="esp32s3_espdl"]').waitFor();
const tarjeta = p.locator('.tarjeta.destino[data-destino="esp32s3_espdl"]');
comprobar(await tarjeta.locator(".etiqueta-experimental").count() === 1, "tarjeta ESP-DL con la etiqueta");
comprobar(await tarjeta.locator(".texto-aviso").count() >= 1, "tarjeta ESP-DL con el aviso");
await tarjeta.scrollIntoViewIfNeeded();
await tarjeta.screenshot({ path: `${salida}/f5-tarjeta-espdl.png` });
await p.screenshot({ path: `${salida}/f5-descargas.png`, fullPage: true });
const espera = p.waitForEvent("download", { timeout: 600000 });
await tarjeta.getByRole("button", { name: /Descargar/ }).click();
const x = await espera;
await x.saveAs(`${salida}/zips/web_${x.suggestedFilename()}`);
comprobar(/esp32s3_espdl\.zip$/.test(x.suggestedFilename()), `descarga desde la web: ${x.suggestedFilename()}`);
const instr = tarjeta.getByRole("button", { name: /Instrucciones/ });
if (await instr.count()) {
  await instr.click();
  await p.locator("dialog[open]").waitFor();
  await p.locator("dialog[open]").screenshot({ path: `${salida}/f5-instrucciones-espdl.png` });
}
console.log(errores.length ? `ERRORES:\n${errores.join("\n")}` : "SIN ERRORES");
await b.close();
