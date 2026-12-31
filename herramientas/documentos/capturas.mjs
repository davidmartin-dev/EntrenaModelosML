// Capturas de la guía visual y de los manuales, en todos los idiomas: docs/img/guia/<idioma>/<nombre>.webp
// Uso: node capturas.mjs URL CONJUNTOS PAQUETES TRABAJO [es,en,...] [nombres]
//   URL        servidor con trabajadores, TensorFlow y la base de datos vacía (la primera vez; luego se reutiliza)
//   CONJUNTOS  carpeta con los .zip de ejemplos/preparar.py
//   PAQUETES   carpeta con los .zip de modulos-experimentales/empaquetar.py
//   TRABAJO    carpeta temporal: datos preparados, .png y descargas
//   nombres    opcional: expresión regular de los bloques que se repiten (inicio|datos|placas|modelo|fichas|pruebas|descargas|docente|direccion|admin)
// VIDEO_CAMARA=camara.y4m y AUDIO_MICRO=voz.wav son la cámara y el micrófono simulados. Hacen falta g++, unzip y ffmpeg.
import { chromium } from "playwright";
import { execFileSync, spawn } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { basename, resolve } from "node:path";

const [url, conjuntos, paquetes, carpeta, listaIdiomas = "es", filtro = "."] = process.argv.slice(2);
const trabajo = resolve(carpeta);
const TODOS = ["es", "en", "ca", "eu", "gl", "de", "fr", "it", "pt"];
const idiomas = listaIdiomas === "todos" ? TODOS : listaIdiomas.split(",");
const RAIZ = new URL("../../", import.meta.url).pathname;
const H = { "X-EntrenaModelosML": "1" };
const ESTADO = `${trabajo}/estado.json`;
mkdirSync(trabajo, { recursive: true });

// Un navegador por idioma: los botones de elegir archivo y los calendarios los escribe él, en su propio idioma.
let navegador;
const abrirNavegador = (i) => chromium.launch({ channel: "chromium", env: { ...process.env, LANGUAGE: i === "pt" ? "pt_PT" : i, LANG: "C.UTF-8", LC_ALL: "" }, args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream",
  ...(process.env.VIDEO_CAMARA ? [`--use-file-for-fake-video-capture=${process.env.VIDEO_CAMARA}`] : []),
  ...(process.env.AUDIO_MICRO ? [`--use-file-for-fake-audio-capture=${process.env.AUDIO_MICRO}`] : [])] });
const fallos = [];

async function sesion(idioma, { ancho = 1280, alto = 800, tema = "claro", color = "monocromo" } = {}) {
  const ctx = await navegador.newContext({ locale: { es: "es-ES", en: "en-GB", pt: "pt-PT" }[idioma] ?? idioma, timezoneId: "Europe/Madrid",
    viewport: { width: ancho, height: alto }, deviceScaleFactor: 1.5, permissions: ["camera", "microphone"], reducedMotion: "reduce" });
  await ctx.addInitScript(([i, b, c]) => {
    try { localStorage.setItem("pref.idioma", i); localStorage.setItem("pref.estilo_base", b); localStorage.setItem("pref.estilo_color", c); } catch { /* página sin origen */ }
  }, [idioma, tema, color]);
  const p = await ctx.newPage();
  p.setDefaultTimeout(30000);
  p.on("pageerror", (e) => fallos.push(`${idioma}: ${e.message}`));
  const api = async (metodo, ruta, data, multipart) => {
    const r = await ctx.request.fetch(url + ruta, { method: metodo, headers: H, timeout: 120000, ...(multipart ? { multipart } : { data }) });
    if (!r.ok()) throw new Error(`${metodo} ${ruta}: ${r.status()} ${await r.text()}`);
    return r.status() === 204 ? null : r.json();
  };
  const entrar = async (usuario, clave) => { await api("POST", "/api/sesion/usuario", { usuario, clave }); };
  const entrarProyecto = async (nombre) => {
    await api("POST", "/api/sesion/proyecto", { nombre, clave: CLAVE });
    const { proyecto } = await api("GET", "/api/sesion");
    await p.goto(url);
    await p.evaluate((id) => sessionStorage.setItem(`instrucciones-vistas-${id}`, "1"), proyecto.id);
  };
  const ir = async (ruta) => { await p.goto(`${url}/#/`); await p.goto(`${url}/${ruta}`); await p.waitForTimeout(500); };
  return { ctx, p, api, entrar, entrarProyecto, ir };
}

const CLAVE = "girasol-2b";
// Captura de la ventana, de la página entera o de un elemento, sin avisos ni el recuadro del foco.
function camara(idioma) {
  const dir = `${trabajo}/png/${idioma}`;
  const final = `${RAIZ}docs/img/guia/${idioma}`;
  mkdirSync(dir, { recursive: true });
  mkdirSync(final, { recursive: true });
  return async (p, nombre, { sel = null, completa = false, avisos = false, tope = 0 } = {}) => {
    await p.evaluate((quitar) => {
      if (quitar) document.getElementById("avisos")?.replaceChildren();
      if (document.activeElement && document.activeElement !== document.body && !document.activeElement.matches("input,textarea,select")) document.activeElement.blur();
    }, !avisos);
    await p.waitForTimeout(250);
    const png = `${dir}/${nombre}.png`;
    if (sel) {
      const l = p.locator(sel).first();
      if (tope) {
        const c = await l.boundingBox();
        const y = c.y + await p.evaluate(() => scrollY);
        await p.screenshot({ path: png, fullPage: true, clip: { x: c.x, y, width: c.width, height: Math.min(c.height, tope) } });
      } else await l.screenshot({ path: png });
    } else await p.screenshot({ path: png, fullPage: completa || !!tope, ...(tope ? { clip: { x: 0, y: 0, width: p.viewportSize().width, height: Math.min(tope, await p.evaluate(() => document.documentElement.scrollHeight)) } } : {}) });
    // Dos versiones, con pérdida y con una paleta de 96 colores sin ella: se queda la que menos ocupa.
    const webp = `${final}/${nombre}.webp`, otra = `${dir}/${nombre}.webp`;
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", png, "-c:v", "libwebp", "-quality", "60", "-compression_level", "6", "-preset", "text", webp]);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", png, "-filter_complex", "[0]split[a][b];[a]palettegen=96:reserve_transparent=0[p];[b][p]paletteuse=dither=none",
      "-c:v", "libwebp", "-lossless", "1", "-compression_level", "6", otra]);
    if (statSync(otra).size < statSync(webp).size) copyFileSync(otra, webp);
    console.log(`✓ ${idioma} ${nombre}`);
  };
}
// Una ventana más alta que la pantalla se captura entera agrandando antes la pantalla.
async function alta(p, alto, hacer) {
  const antes = p.viewportSize();
  await p.setViewportSize({ width: antes.width, height: alto });
  await p.waitForTimeout(300);
  await hacer();
  await p.setViewportSize(antes);
}
const cerrar = async (p) => { await p.keyboard.press("Escape"); await p.locator("dialog[open]").waitFor({ state: "hidden" }).catch(() => {}); };

// --- Preparación: dos centros, cuentas, proyectos de cada tipo y modelos entrenados ----------------------
const zip = (ruta) => ({ name: basename(ruta), mimeType: "application/zip", buffer: readFileSync(ruta) });
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

async function preparar() {
  const ad = await sesion("es");
  for (const i of TODOS) {                       // la pantalla de instalación solo se ve con la base de datos vacía
    const s = await sesion(i);
    await s.p.goto(url);
    await s.p.locator("#f-instalacion").waitFor();
    await s.p.locator("#f-instalacion [name=usuario]").fill("admin");
    await camara(i)(s.p, "90-instalacion");
    await s.ctx.close();
  }
  await ad.api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Administración", clave: "clave-admin" });
  await ad.api("PATCH", "/api/centros/1", { nombre: "CEIP Las Acacias" });
  const B = (await ad.api("POST", "/api/centros", { nombre: "IES Bravo Murillo" })).id;
  await ad.api("PATCH", "/api/centros/1/ajustes", { cuota_centro_mb: 2000, cuota_proyecto_mb: null });
  for (const [usuario, nombre, rol, centro_id] of [["marta", "Marta Gil", "director", 1], ["jorge", "Jorge Rey", "director", B],
    ["ana", "Ana López", "docente", 1], ["olga", "Olga Díaz", "docente", 1], ["luis", "Luis Soler", "docente", B]]) {
    await ad.api("POST", "/api/admin/docentes", { usuario, nombre, rol, centro_id, clave: "clave-inicial" });
  }
  // «Entiende frases» y ESP-DL quedan sin sus paquetes: así se ve cómo los pide el panel.
  for (const n of ["numeros_microbit-0.1.0", "numeros_kit_arduino-0.2.0", "numeros_kit_microbit-0.1.0", "microbit_makecode-0.2.1", "cyberpi_mblock-0.2.0",
    "kit_arduino-0.2.0", "kit_microbit-0.2.0", "espnn-0.1.0", "espdl-0.2.1"]) {
    await ad.api("POST", "/api/admin/paquetes", null, { archivo: zip(`${paquetes}/${n}.zip`), reemplazar: "false" });
  }
  for (let i = 0; i < 180; i++) {
    const { modulos } = await ad.api("GET", "/api/admin/modulos");
    if (modulos.filter((m) => /^numeros_(kit|micro)/.test(m.id)).every((m) => m.prueba === "correcto" || m.habilitado)) break;
    await espera(1000);
  }
  const luis = await sesion("es");
  await luis.entrar("luis", "clave-inicial");
  const gl = await luis.api("POST", "/api/grupos", { nombre: "1º ESO A" });
  await luis.api("POST", `/api/grupos/${gl.id}/proyectos`, { nombre: "Robots", clave: CLAVE, tipo: "texto" });

  const d = await sesion("es");
  await d.entrar("ana", "clave-inicial");
  const g = await d.api("POST", "/api/grupos", { nombre: "2º ESO B" });
  await d.api("POST", "/api/grupos", { nombre: "Robótica 4º" });
  const instrucciones = "## Reto: ¿qué flor es?\n\nVas a enseñar a un ordenador a distinguir **margaritas**, **girasoles** y **tulipanes**.\n\n1. Revisa las fotos de cada clase y borra las que no sirvan.\n2. Entrena un modelo con *MobileNet*.\n3. Pruébalo con fotos que no estén en las clases.\n4. Descárgalo para TurboWarp.\n\n> Pista: busca fotos con fondos y luces distintas.";
  const crear = async (nombre, tipo, extra = {}) => d.api("POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: CLAVE, tipo, ...extra });
  const importar = (pr, archivo) => d.api("POST", `/api/proyectos/${pr.id}/importar`, null, { archivo });
  const P = {
    flores: await crear("Flores 2B", "imagen", { instrucciones }),
    asistente: await crear("Asistente 2B", "texto", { instrucciones: "## Reto: un asistente que entiende\n\nEnseña al modelo a reconocer saludos, despedidas, peticiones de ayuda y agradecimientos." }),
    ordenes: await crear("Órdenes 2B", "audio"),
    movimiento: await crear("Movimiento 2B", "numeros"),
    gestos: await crear("Gestos 2B", "numeros"),
    cubo: await crear("Cubo 2B", "numeros"),
    baile: await crear("Baile 2B", "numeros"),
  };
  await importar(P.flores, zip(`${conjuntos}/imagen_flores.zip`));
  await importar(P.asistente, zip(`${conjuntos}/texto_asistente.zip`));
  await importar(P.ordenes, zip(`${conjuntos}/audio_ordenes.zip`));
  await importar(P.movimiento, zip(`${conjuntos}/numeros_movimiento.zip`));
  for (const nombre of ["quieto", "agitar", "girar"]) await d.api("POST", `/api/proyectos/${P.gestos.id}/clases`, { nombre });
  // Filas como las del registro del kit de Arduino (acelerómetro y luz).
  const filas = ["clase," + ["x", "y", "z"].flatMap((e) => ["media", "var", "min", "max"].map((r) => `eje_${e}_${r}`)).join(",") + ",eje_total_media,eje_total_var,brillo_media,brillo_var"];
  ["quieto", "girar", "agitar"].forEach((c, k) => {
    for (let i = 0; i < 24; i++) {
      const f = [0, 5.5, 11][k] + (i % 9) * 0.31, luz = (i * 137) % 1000;
      filas.push([c, 0, f.toFixed(2), (-f).toFixed(2), f.toFixed(2), 0, 0, 0, 0, 9.81, 0, 9.81, 9.81, Math.hypot(9.81, f).toFixed(2), 0, luz, i % 5].join(","));
    }
  });
  await importar(P.cubo, { name: "cubo.csv", mimeType: "text/csv", buffer: Buffer.from(filas.join("\n")) });

  // Y como las de la micro:bit con el acelerómetro.
  const mb = ["clase," + ["x", "y", "z"].flatMap((e) => ["media", "var", "min", "max"].map((r) => `${r}_${e}`)).join(",") + ",fuerza_media,fuerza_var"];
  ["quieto", "saltar", "girar"].forEach((c, k) => {
    for (let i = 0; i < 24; i++) {
      const a = [12, 900, 380][k] + i * 7;
      mb.push([c, i - 12, a, -a, a, 2 * i, a >> 1, -a, a, -1000 + i, a >> 1, -1000 - a, -1000 + a, 1010 + (a >> 2), a >> 1].join(","));
    }
  });
  await importar(P.baile, { name: "baile.csv", mimeType: "text/csv", buffer: Buffer.from(mb.join("\n")) });

  const entrenar = async (pr, modulo_id, parametros = {}) => {
    const t = await d.api("POST", `/api/proyectos/${pr.id}/entrenar`, { modulo_id, parametros });
    for (let i = 0; i < 900; i++) {
      const e = await d.api("GET", `/api/trabajos/${t.id}`);
      if (e.estado === "terminado") return console.log(`  ${pr.nombre}: ${modulo_id}`);
      if (e.estado === "fallido") throw new Error(`${modulo_id}: ${e.mensaje}`);
      await espera(500);
    }
  };
  const serie = async (pr, lista) => { for (const [m, x] of lista) await entrenar(pr, m, x); };
  await Promise.all([
    serie(P.flores, [["imagen_knn"], ["imagen_mobilenet"], ["imagen_mobilenet96"]]),
    serie(P.asistente, [["texto_red"], ["texto_naive_bayes"], ["texto_regresion"]]),
    serie(P.ordenes, [["audio_mfcc"], ["audio_cnn"]]),
    serie(P.movimiento, [["numeros_vecinos"], ["numeros_red"], ["numeros_bosque"], ["numeros_arbol"]]),
    serie(P.cubo, [["numeros_kit_arduino", { modelo: "bosque" }]]),
    serie(P.baile, [["numeros_microbit"]]),
  ]);
  // Papelera con unos ejemplos.
  const { clases } = await d.api("GET", `/api/proyectos/${P.flores.id}/clases`);
  for (const [c, n] of [[clases[0], 4], [clases[1], 3]]) {
    const ids = (await d.api("GET", `/api/proyectos/${P.flores.id}/clases/${c.id}/ejemplos`)).slice(0, n).map((x) => x.id);
    await d.api("POST", `/api/proyectos/${P.flores.id}/ejemplos/papelera`, { ids });
  }
  const vieja = await crear("Prueba del curso pasado", "texto");
  await d.api("PATCH", `/api/proyectos/${vieja.id}`, { archivado: true });
  const m = await sesion("es");
  await m.entrar("marta", "clave-inicial");
  await ad.ctx.request.fetch(`${url}/api/sesion/usuario`, { method: "POST", headers: H, data: { usuario: "olga", clave: "no-es-esta" } });
  await ad.api("POST", "/api/admin/copias").catch((e) => console.log("copia:", e.message));
  writeFileSync(ESTADO, JSON.stringify({ P, g: g.id, B, codigo: g.codigo }));
  for (const s of [ad, luis, d, m]) await s.ctx.close();
}

if (!existsSync(ESTADO)) { navegador = await abrirNavegador("es"); await preparar(); await navegador.close(); }
const { P, g: grupo, B, codigo } = JSON.parse(readFileSync(ESTADO, "utf8"));
const FOTO = `${trabajo}/foto.jpg`, VOZ = `${trabajo}/voz.wav`;

const BLOQUES = {
  async inicio(i, foto) {
    const s = await sesion(i);
    const { p } = s;
    await s.ir("#/");
    await p.locator("#f-entrar").waitFor();
    await foto(p, "01-portada");
    const alta = p.locator("#f-alta");
    await alta.locator("[name=codigo_grupo]").fill(codigo);
    await alta.locator("[name=nombre]").fill("Frutas 2B");
    await alta.locator("[name=tipo]").selectOption("imagen");
    await alta.locator("[name=clave]").fill("frutas-2b");
    await foto(p, "05-crear-proyecto", { sel: "#tarjeta-alta" });
    await foto(p, "02-pie", { sel: "footer" });
    for (const [pagina, nombre] of [["acerca", "03-acerca"], ["terminos", "04-terminos"]]) {
      await p.locator(`[data-pagina=${pagina}]`).click();
      await p.locator("#dialogo .markdown").waitFor();
      await foto(p, nombre);
      await cerrar(p);
    }
    await s.ir("#/docentes");
    await p.locator("#f-docente [name=usuario]").fill("ana");
    await p.locator("#f-docente [name=clave]").fill("clave-inicial");
    await foto(p, "70-acceso-docentes");
    await s.ctx.close();
    for (const [nombre, x] of [["06-estilo-color", { color: "color" }], ["07-estilo-oscuro", { tema: "oscuro", color: "color" }]]) {
      const c = await sesion(i, x);
      await c.entrarProyecto("Flores 2B");
      await c.ir("#/proyecto");
      await c.p.locator("#ejemplos img").first().waitFor();
      await c.p.waitForTimeout(600);
      await foto(c.p, nombre);
      await c.ctx.close();
    }
  },

  async datos(i, foto) {
    const s = await sesion(i);
    const { p } = s;
    await s.api("POST", "/api/sesion/proyecto", { nombre: "Flores 2B", clave: CLAVE });
    await s.ir("#/proyecto");
    await p.locator("#dialogo[open]").waitFor();
    await foto(p, "10-instrucciones");
    await cerrar(p);
    await p.locator("#ejemplos img").first().waitFor();
    await p.waitForTimeout(800);
    await foto(p, "11-datos-imagen", { tope: 1000 });
    for (const n of [0, 1, 2]) await p.locator("#ejemplos li input").nth(n).check();
    await foto(p, "12-seleccionar-mover", { sel: "#panel-clase", tope: 720 });
    await p.locator("[data-captura=camara]").click();
    await p.locator("dialog.captura video").waitFor();
    await p.waitForTimeout(1200);
    await foto(p, "13-camara", { sel: "dialog.captura" });
    await p.locator("dialog.captura [data-cerrar]").click();
    await p.locator("#b-papelera").click();
    await p.locator("#ejemplos .de-clase").first().waitFor();
    await p.locator("#ejemplos li input").first().check();
    await p.waitForTimeout(600);
    await foto(p, "19-papelera");
    await s.ctx.close();

    const a = await sesion(i);
    await a.entrarProyecto("Órdenes 2B");
    await a.ir("#/proyecto");
    await a.p.locator("#ejemplos li").first().waitFor();
    await foto(a.p, "14-datos-sonido", { tope: 1000 });
    await a.p.locator("[data-captura=microfono]").click();
    await a.p.locator("dialog.captura [data-grabar]").waitFor();
    await a.p.waitForTimeout(900);
    await foto(a.p, "15-microfono", { sel: "dialog.captura" });
    await a.p.locator("dialog.captura [data-cerrar]").click();
    await a.ctx.close();

    const t = await sesion(i);
    await t.entrarProyecto("Asistente 2B");
    await t.ir("#/proyecto");
    await t.p.locator("#ejemplos li").first().waitFor();
    await foto(t.p, "16-datos-texto", { tope: 1000 });
    await t.ctx.close();

    const n = await sesion(i);
    await n.entrarProyecto("Movimiento 2B");
    await n.ir("#/proyecto");
    await n.p.locator("#ejemplos li").first().waitFor();
    await foto(n.p, "17-datos-numeros", { tope: 1000 });
    await n.p.locator("[data-accion=columnas]").click();
    await n.p.locator("#dialogo[open]").waitFor();
    await foto(n.p, "18-columnas", { sel: "#dialogo" });
    await n.ctx.close();
  },

  async placas(i, foto) {
    const s = await sesion(i, { ancho: 1100, alto: 1250 });
    const { p, ctx } = s;
    await s.entrarProyecto("Gestos 2B");
    await s.ir("#/proyecto");
    await p.locator("#lista-clases li").nth(2).waitFor();
    await foto(p, "20-botones-placas", { sel: "#contenido .barra-titulo" });
    const abrir = async (boton) => { await p.locator(boton).click(); await p.locator("dialog[open] .microbit").waitFor(); await p.waitForTimeout(300); };
    await abrir("#b-microbit");
    for (const x of ["microfono", "logo"]) await p.locator(`[name=sensor][value=${x}]`).check();
    await foto(p, "21-microbit-una-placa", { sel: "#dialogo" });
    await p.locator("[name=modo]").selectOption("dos");
    await p.locator("[value=botones]").check();
    await p.locator("[name=radio]").fill("42");
    await foto(p, "22-microbit-dos-placas", { sel: "#dialogo" });
    await cerrar(p);
    await abrir("#b-cyberpi");
    for (const x of ["distancia", "luz"]) await p.locator(`[name=sensor][value=${x}]`).check();
    await alta(p, 1800, () => foto(p, "23-cyberpi", { sel: "#dialogo" }));
    await cerrar(p);
    await abrir("#b-kit-microbit");
    await alta(p, 1500, () => foto(p, "26-kit-microbit", { sel: "#dialogo" }));
    await cerrar(p);
    await abrir("#b-kit-arduino");
    for (const x of ["acelerometro", "sonido", "luz"]) await p.locator(`[name=pieza][value=${x}]`).check();
    await foto(p, "24-kit-arduino", { sel: "#dialogo" });
    const [d] = await Promise.all([p.waitForEvent("download"), p.locator("[data-descarga]").click()]);
    const dir = `${trabajo}/kit-${i}`;
    rmSync(dir, { recursive: true, force: true });
    mkdirSync(dir, { recursive: true });
    await d.saveAs(`${dir}/kit.zip`);
    execFileSync("unzip", ["-q", `${dir}/kit.zip`, "-d", dir]);
    await lector(ctx, dir, "datos_kit_arduino", async (l) => {
      await l.locator("#clase option").nth(1).waitFor({ state: "attached" });
      await l.locator("#clase").selectOption({ index: 1 });
      await l.locator("#grabar").click();
      await l.waitForFunction(() => /10/.test(document.getElementById("estado").textContent), null, { timeout: 25000 }).catch(() => {});
      await l.waitForTimeout(1500);
      await foto(l, "25-lector-placa", { completa: true });
    }, async (c) => foto(c, "27-conexiones", { completa: true }));
    await s.ctx.close();
  },

  async modelo(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p } = s;
    await s.entrarProyecto("Flores 2B");
    await s.ir("#/proyecto/modelo");
    const listo = () => p.waitForFunction(() => document.getElementById("estimacion")?.textContent.length > 5);
    await listo();
    await foto(p, "30-generar-modelo", { completa: true });
    await p.locator("details.como-aprende summary").click();
    await foto(p, "31-como-aprende", { sel: ".opcion-algoritmo.elegida" });
    await p.locator("[data-saber-mas]").click();
    await p.locator("#dialogo[open]").waitFor();
    await alta(p, 1500, () => foto(p, "32-saber-mas", { sel: "#dialogo" }));
    await cerrar(p);
    await p.locator("#f-entrenar input[value=imagen_cnn]").check();
    await p.locator("#c-avanzadas").check();
    await listo();
    await p.waitForTimeout(500);
    await foto(p, "33-opciones-avanzadas", { sel: "#f-entrenar" });
    await p.locator("#f-entrenar [name=epocas]").fill("200");
    await p.locator("#f-entrenar button[type=submit]").click();
    await p.waitForFunction(() => Number(document.querySelector("#caja-entrenar [role=progressbar]")?.getAttribute("aria-valuenow")) >= 8, null, { timeout: 180000 });
    await foto(p, "34-entrenando", { sel: "#caja-entrenar" });
    // Mientras entrena se ven los tres paneles, con la cola en marcha.
    for (const [usuario, clave, nombre] of [["ana", "clave-inicial", "78-panel-docente"], ["marta", "clave-inicial", "80-direccion-panel"], ["admin", "clave-admin", "91-admin-panel"]]) {
      const x = await sesion(i, { alto: 900 });
      await x.entrar(usuario, clave);
      await x.ir("#/panel");
      await x.p.locator("#seccion-cola table").waitFor();
      await x.p.locator(".tiles").waitFor();
      await x.p.waitForTimeout(500);
      await foto(x.p, nombre, { completa: true });
      await x.ctx.close();
    }
    await p.locator(".acciones-trabajo [data-accion=pausar]").click();
    await p.locator(".acciones-trabajo [data-accion=reanudar]").waitFor({ timeout: 60000 });
    await foto(p, "35-en-pausa", { sel: "#caja-entrenar" });
    const { proyecto } = await s.api("GET", "/api/sesion");
    const [tr] = await s.api("GET", `/api/proyectos/${proyecto.id}/trabajos`);
    await s.api("POST", `/api/trabajos/${tr.id}/cancelar`);
    await p.waitForTimeout(1500);
    await p.reload();
    await p.locator("#caja-modelos tbody tr").first().waitFor();
    await foto(p, "36-modelos", { sel: "#caja-modelos" });
    await p.locator("#caja-historial summary").click();
    await foto(p, "37-historial", { sel: "#caja-historial" });
    await s.ctx.close();
  },

  async fichas(i, foto) {
    const s = await sesion(i, { ancho: 1250, alto: 1000 });
    const { p } = s;
    await s.entrar("ana", "clave-inicial");
    const modelos = async (pr) => Object.fromEntries((await s.api("GET", `/api/proyectos/${pr.id}/modelos`)).map((m) => [m.modulo_id, m.id]));
    const lienzo = p.locator("dialog[open] .grafico-lienzo svg").first();
    const ficha = async (pr, modulo) => {
      await cerrar(p);
      await s.ir(`#/proyecto/${pr.id}/modelo`);
      await p.locator(`#caja-modelos tr[data-id="${(await modelos(pr))[modulo]}"] [data-accion=ficha]`).click();
      await p.locator("dialog[open] .ficha-modelo").waitFor();
      const boton = p.locator("dialog[open] .hueco-graficos > button");
      if (await boton.count()) await boton.click();
      await lienzo.waitFor({ timeout: 120000 });
      await p.waitForTimeout(400);
    };
    const tipo = async (x) => { await p.locator(`dialog[open] [data-tipo=${x}]`).click(); await p.waitForTimeout(1500); };
    const fila = async (n) => { await p.locator(`dialog[open] [data-ejemplo="${n}"]`).click(); await p.waitForTimeout(2600); };
    const grafico = (nombre) => alta(p, 2300, () => foto(p, nombre, { sel: "dialog[open] .graficos" }));
    await ficha(P.flores, "imagen_mobilenet");
    await alta(p, 1000, () => foto(p, "40-ficha-modelo", { sel: "#dialogo" }));
    await grafico("48-como-esta-hecho");
    await ficha(P.movimiento, "numeros_arbol");
    await fila(1);
    // El árbol se desplaza a lo ancho dentro de la ventana: aquí se ensancha para que se vea entero.
    const ancha = await p.addStyleTag({ content: "#dialogo { width: 1230px !important; max-width: 1230px !important; }" });
    await grafico("41-ficha-arbol");
    await ancha.evaluate((x) => x.remove());
    await p.locator("dialog[open] .ficha-modelo .barras-clase").last().scrollIntoViewIfNeeded();
    await foto(p, "49-importancia-columnas", { sel: "#dialogo" });
    await tipo("mapa");
    await grafico("44-mapa-zonas");
    await ficha(P.movimiento, "numeros_bosque");
    await fila(0);
    await grafico("42-ficha-bosque");
    await ficha(P.movimiento, "numeros_red");
    await fila(0);
    await p.locator("dialog[open] [data-opcion=detalle]").check();
    await p.waitForTimeout(900);
    await grafico("43-red-neuronal");
    await ficha(P.movimiento, "numeros_vecinos");
    await fila(2);
    await grafico("45-vecinos");
    await ficha(P.asistente, "texto_regresion");
    await grafico("46-palabras");
    await ficha(P.ordenes, "audio_cnn");
    await grafico("47-sonido-medio");
    await s.ctx.close();
  },

  async pruebas(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p } = s;
    const veredicto = (n = 1) => p.waitForFunction((x) => document.querySelectorAll("#caja-resultados .veredicto").length >= x, n, { timeout: 120000 });
    const abrir = async (nombre) => { await s.api("DELETE", "/api/sesion").catch(() => {}); await s.entrarProyecto(nombre); await s.ir("#/proyecto/pruebas"); await p.locator("#caja-probar").waitFor(); };
    await abrir("Asistente 2B");
    await p.locator("#p-al-escribir").uncheck();
    await p.locator("#p-texto").fill("muchísimas gracias por todo\n¿me puedes echar una mano?");
    await p.locator("#b-probar-texto").click();
    await veredicto(2);
    await foto(p, "50-pruebas-texto", { completa: true });
    await p.locator("[data-porque]").first().click();
    await p.locator("dialog[open] .grafico-lienzo svg").first().waitFor({ timeout: 60000 });
    await p.waitForTimeout(700);
    await foto(p, "55-porque-texto", { sel: "dialog[open]" });
    await cerrar(p);
    await abrir("Flores 2B");
    await p.locator("#p-archivos").setInputFiles(FOTO);
    await veredicto();
    await p.waitForTimeout(400);
    await foto(p, "51-pruebas-imagen", { completa: true });
    await p.locator("[data-porque]").first().click();
    await p.locator("dialog[open] .grafico-lienzo svg image").first().waitFor({ timeout: 120000 });
    await p.waitForTimeout(700);
    await alta(p, 1100, () => foto(p, "56-porque-imagen", { sel: "dialog[open]" }));
    await cerrar(p);
    await p.locator("#p-comparar").check();
    await veredicto(2);
    await p.waitForTimeout(400);
    await foto(p, "54-comparar-modelos", { completa: true });
    await p.locator("#p-comparar").uncheck();
    await p.locator("#b-limpiar").click();
    await p.locator("#b-camara").click();
    await p.locator("#captura-viva video").waitFor();
    await p.waitForTimeout(800);
    await p.locator("#captura-viva [data-vivo]").click();
    await veredicto();
    await p.waitForTimeout(1500);
    await foto(p, "52-camara-en-vivo", { completa: true });
    await p.locator("#captura-viva [data-vivo]").click();
    await abrir("Órdenes 2B");
    await p.locator("#b-microfono").click();
    await p.locator("#captura-viva [data-grabar]").waitFor();
    await p.locator("#p-archivos").setInputFiles(VOZ);
    await veredicto();
    await p.waitForTimeout(500);
    await foto(p, "53-pruebas-sonido", { completa: true });
    await abrir("Movimiento 2B");
    const csv = ["clase,media_x,media_y,media_z,variacion,pico"];
    for (const c of ["quieto", "andando", "corriendo", "saltando"]) {
      csv.push(...readFileSync(`${RAIZ}ejemplos/numeros_movimiento/${c}.csv`, "utf8").trim().split(/\r?\n/).slice(1, 5).map((x) => `${c},${x}`));
    }
    csv.push("saltando,0.665,-0.073,9.961,2.721,13.684");      // una fila mal puesta, para que se vea un fallo
    await p.locator("#p-archivos").setInputFiles({ name: "medidas.csv", mimeType: "text/csv", buffer: Buffer.from(csv.join("\n")) });
    await p.locator(".resumen-aciertos").waitFor();
    await p.waitForTimeout(400);
    await foto(p, "57-pruebas-csv", { tope: 1300 });
    await s.ctx.close();
  },

  // Página de la descarga del kit, con la placa simulada respondiendo.
  async placa(i, foto) {
    const s = await sesion(i, { alto: 900 });
    await s.entrarProyecto("Cubo 2B");
    await s.ir("#/proyecto/descargas");
    const [d] = await Promise.all([s.p.waitForEvent("download", { timeout: 60000 }), s.p.locator("[data-destino=kit_arduino] [data-accion=descargar]").click()]);
    const dir = `${trabajo}/kit-modelo-${i}`;
    rmSync(dir, { recursive: true, force: true });
    mkdirSync(dir, { recursive: true });
    await d.saveAs(`${dir}/kit.zip`);
    execFileSync("unzip", ["-q", `${dir}/kit.zip`, "-d", dir]);
    const programa = readdirSync(dir).find((x) => existsSync(`${dir}/${x}/${x}.ino`));
    await lector(s.ctx, dir, programa, async (l) => {
      await l.waitForFunction(() => /[5-9]/.test(document.getElementById("estado").textContent), null, { timeout: 25000 });
      await foto(l, "65-placa-reconoce", { tope: 1000 });
    }, async () => {});
    await s.ctx.close();
  },

  async descargas(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p, ctx } = s;
    await s.entrarProyecto("Asistente 2B");
    await s.ir("#/proyecto/descargas");
    await p.locator("[data-destino=html]").waitFor();
    await foto(p, "60-descargas", { completa: true });
    await p.locator("[data-destino=turbowarp] [data-accion=instrucciones]").click();
    await p.locator("#dialogo[open]").waitFor();
    await foto(p, "61-descargas-instrucciones", { sel: "#dialogo" });
    await cerrar(p);
    const [d] = await Promise.all([p.waitForEvent("download"), p.locator("[data-destino=html] [data-accion=descargar]").click()]);
    const pagina = `${trabajo}/pagina-${i}.html`;
    await d.saveAs(pagina);
    const h = await ctx.newPage();
    await h.goto(`file://${pagina}`);
    await h.waitForTimeout(500);
    await h.locator("textarea, input[type=text]").first().fill("buenas tardes, ¿qué tal?");
    await h.waitForTimeout(1200);
    await foto(h, "63-pagina-html", { tope: 1000 });
    await h.close();
    const n = await sesion(i, { alto: 900 });
    await n.entrarProyecto("Cubo 2B");
    await n.ir("#/proyecto/descargas");
    await n.p.locator("[data-destino]").first().waitFor();
    await foto(n.p, "62-descargas-placas", { completa: true });
    await n.api("DELETE", "/api/sesion");
    await n.entrarProyecto("Baile 2B");
    await n.ir("#/proyecto/descargas");
    await n.p.locator("[data-destino=microbit]").waitFor();
    await foto(n.p, "64-descarga-microbit", { sel: "[data-destino=microbit]" });
    await n.ctx.close();
    await s.ctx.close();
  },

  async docente(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p } = s;
    await s.entrar("ana", "clave-inicial");
    await s.ir("#/docente");
    await p.locator("#lista-grupos button").filter({ hasText: "2º ESO B" }).click();
    await p.locator("#detalle-grupo tbody tr").nth(3).waitFor();
    await foto(p, "71-mis-grupos", { completa: true });
    const f = p.locator("#f-proyecto");
    await f.locator("[name=nombre]").fill("Frutas 2B");
    await f.locator("[name=tipo]").selectOption("imagen");
    await f.locator("[name=clave]").fill("frutas-2b");
    await f.locator("textarea").fill("## Reto: ¿qué fruta es?\n\n1. Haz **20 fotos** de cada fruta.\n2. Cambia el fondo y la luz.\n3. Entrena y prueba con otra fruta.");
    await foto(p, "72-nuevo-proyecto", { sel: "#f-proyecto" });
    await f.locator("[name=nombre]").fill("");
    await p.locator("details.importar-proyecto summary").click();
    await foto(p, "73-importar-proyecto", { sel: "details.importar-proyecto" });
    const accion = async (a, nombre) => {
      await p.locator("#detalle-grupo tbody tr", { hasText: "Flores 2B" }).locator(`[data-accion=${a}]`).click();
      await p.locator("#dialogo[open]").waitFor();
      await foto(p, nombre, { sel: "#dialogo" });
      await cerrar(p);
    };
    await accion("instrucciones", "74-editar-instrucciones");
    await accion("mover", "75-mover-proyecto");
    await accion("cuota", "76-cuota-proyecto");
    await p.locator("#b-perfil").click();
    await p.locator("#dialogo[open]").waitFor();
    await foto(p, "77-perfil", { sel: "#dialogo" });
    await cerrar(p);
    await s.ir(`#/proyecto/${P.asistente.id}/modelo`);
    await p.locator("#caja-modelos tbody tr").first().waitFor();
    await p.waitForTimeout(500);
    await foto(p, "79-proyecto-docente");
    await s.ctx.close();
  },

  async direccion(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p } = s;
    await s.entrar("marta", "clave-inicial");
    await s.ir("#/centro");
    await p.locator("#tabla-docentes tbody tr").nth(1).waitFor();
    await foto(p, "81-centro-cuentas", { completa: true });
    for (const [x, listo, nombre] of [["modulos", "#c-modulos tbody tr", "82-centro-modulos"], ["ajustes", "#f-c-caducidad", "83-centro-caducidad"],
      ["copias", "#b-c-copia", "84-centro-copias"], ["auditoria", "#panel-c-auditoria .tabla-auditoria tbody tr", "85-centro-auditoria"]]) {
      await p.locator(`#pestana-c-${x}`).click();
      await p.locator(listo).first().waitFor();
      if (x === "copias" && !(await p.locator("#c-copias tr[data-nombre]").count())) {
        await p.locator("#b-c-copia").click();
        await p.locator("#c-copias tr[data-nombre]").first().waitFor({ timeout: 90000 });
      }
      await p.waitForTimeout(500);
      await foto(p, nombre, { tope: 1150 });
    }
    await s.ctx.close();
  },

  async admin(i, foto) {
    const s = await sesion(i, { alto: 900 });
    const { p } = s;
    await s.entrar("admin", "clave-admin");
    await s.ir("#/admin");
    await p.locator("#tabla-docentes tbody tr").nth(1).waitFor();
    await foto(p, "92-admin-cuentas", { completa: true });
    const ver = async (x, listo) => { await p.locator(`#pestana-${x}`).click(); await p.locator(listo).first().waitFor(); await p.waitForTimeout(700); };
    await ver("centros", "#tabla-centros tbody tr");
    await foto(p, "93-admin-centros", { completa: true });
    await p.locator("#tabla-centros tr[data-id='1'] [data-accion=cuota]").click();
    await p.locator("#dialogo[open]").waitFor();
    await foto(p, "94-admin-cuotas", { sel: "#dialogo" });
    await cerrar(p);
    await ver("modulos", "#tabla-exportadores tbody tr");
    await foto(p, "95-admin-modulos", { tope: 1300 });
    await foto(p, "96-admin-exportadores", { sel: "#panel-modulos section:last-of-type" });
    await ver("servidor", "#panel-servidor .tarjeta");
    await p.waitForTimeout(1200);
    await foto(p, "97-admin-servidor", { completa: true });
    await ver("caducidad", "#f-caducidad");
    await p.locator("#f-caducidad input[type=number]").first().fill("180");
    await p.locator("#b-vista").click();
    await p.waitForTimeout(700);
    await foto(p, "98-admin-caducidad", { completa: true });
    await ver("copias", "#tabla-copias tr");
    await foto(p, "99-admin-copias", { completa: true });
    await ver("bd", "#f-bd");
    await foto(p, "100-admin-bd", { completa: true });
    await ver("auditoria", "#panel-auditoria .tabla-auditoria tbody tr");
    await foto(p, "101-admin-auditoria", { tope: 1150 });
    await s.ctx.close();
  },
};

// Lector del kit de Arduino unido a la placa simulada de tests/placa_r4 (el programa descargado, compilado con g++).
async function lector(ctx, dir, programa, usar, conexiones) {
  const placaR4 = `${RAIZ}tests/placa_r4`;
  execFileSync("g++", ["-std=gnu++17", "-O1", "-w", `-I${placaR4}`, `-I${dir}/${programa}`, `-DPROGRAMA="${dir}/${programa}/${programa}.ino"`, `${placaR4}/main.cpp`, "-o", `${dir}/placa`]);
  const c = await ctx.newPage();
  await c.goto(`file://${dir}/conexiones.html`);
  await conexiones(c);
  await c.close();
  const l = await ctx.newPage();
  await l.setViewportSize({ width: 1000, height: 900 });
  let placa;
  await l.exposeFunction("aPlaca", (t) => placa?.stdin.write(t));
  await l.exposeFunction("abrirPlaca", () => {
    placa = spawn(`${dir}/placa`, ["0", "pote=100"], { env: { ...process.env, REAL: "1", FLASH: `${dir}/flash` } });
    placa.stdout.on("data", (d) => l.evaluate((x) => recibir(x), d.toString()).catch(() => {}));
  });
  await l.addInitScript(() => {
    Object.defineProperty(navigator, "serial", { value: { requestPort: async () => {
      let control;
      const readable = new ReadableStream({ start(x) { control = x; } });
      const writable = new WritableStream({ write: (x) => aPlaca(new TextDecoder().decode(x)) });
      window.recibir = (t) => control.enqueue(new TextEncoder().encode(t));
      return { readable, writable, open: () => abrirPlaca(), close: async () => {} };
    } } });
  });
  await l.goto(`file://${dir}/lector.html`);
  await l.locator("#conectar").click();
  await l.locator("#placa").waitFor();
  await usar(l);
  placa?.kill();
  await l.close();
}

for (const i of idiomas) {
  navegador = await abrirNavegador(i);
  for (const [nombre, hacer] of Object.entries(BLOQUES)) {
    if (!new RegExp(filtro).test(nombre)) continue;
    try { await hacer(i, camara(i)); } catch (e) { fallos.push(`${i} ${nombre}: ${e.message.split("\n").slice(0, 4).join(" ")}`); console.log("✗", fallos.at(-1)); }
  }
  await navegador.close();
}
console.log(fallos.length ? `FALLOS:\n${fallos.join("\n")}` : "sin fallos");
process.exit(fallos.length ? 1 : 0);
