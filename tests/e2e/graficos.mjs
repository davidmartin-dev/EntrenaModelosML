// Gráficos de los modelos (ADR 0027): dibujos en la ficha, recorrido de una fila, «¿Por qué?» y descarga del SVG.
// Servidor vacío con trabajadores en el puerto 8060 y las muestras de generar_muestras.py.
// Uso: LC_ALL=C.UTF-8 SALIDA=capturas node graficos.mjs filas.csv muestras   (filas.csv: columna «clase» y las medidas)
import { chromium } from "playwright";
import { readFileSync, readdirSync } from "node:fs";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const [, , csv, muestras] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1250, height: 1000 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
const errores = [];
p.on("pageerror", (e) => errores.push(e.message));
p.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (metodo, ruta, data, multipart) => {
  const r = await ctx.request.fetch(url + ruta, { method: metodo, headers: H, ...(multipart ? { multipart } : { data }) });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const comprobar = (condicion, texto) => { if (!condicion) throw new Error(texto); console.log("ok:", texto); };
const archivo = (ruta, mimeType) => ({ name: ruta.split("/").pop(), mimeType, buffer: readFileSync(ruta) });
await api("POST", "/api/instalacion/admin", { usuario: "admin", clave: "clave-admin" });
await api("POST", "/api/admin/docentes", { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana-1" });
const g = await api("POST", "/api/grupos", { nombre: "4º ESO" });

function tono(f) {   // medio segundo de silencio y medio de tono, .wav a 16 kHz
  const n = 16000, d = Buffer.alloc(44 + 2 * n);
  d.write("RIFF", 0); d.writeUInt32LE(36 + 2 * n, 4); d.write("WAVEfmt ", 8); d.writeUInt32LE(16, 16); d.writeUInt16LE(1, 20); d.writeUInt16LE(1, 22);
  d.writeUInt32LE(n, 24); d.writeUInt32LE(2 * n, 28); d.writeUInt16LE(2, 32); d.writeUInt16LE(16, 34); d.write("data", 36); d.writeUInt32LE(2 * n, 40);
  for (let i = n / 2; i < n; i++) d.writeInt16LE(Math.round(9000 * Math.sin(2 * Math.PI * f * i / n)), 44 + 2 * i);
  return d;
}

async function proyecto(tipo, clases, modulos) {
  const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: `Dibujos ${tipo}`, clave: "clave1234", tipo });
  const base = `/api/proyectos/${pr.id}`;
  if (typeof clases === "string") await api("POST", `${base}/importar`, null, { archivo: archivo(clases, "text/csv") });
  else for (const [nombre, contenido] of Object.entries(clases)) {
    const c = await api("POST", `${base}/clases`, { nombre });
    if (tipo === "texto") await api("POST", `${base}/clases/${c.id}/frases`, { texto: contenido });
    else for (const a of contenido) await api("POST", `${base}/clases/${c.id}/ejemplos`, null, { archivos: a });
  }
  const ids = [];
  for (const [modulo_id, parametros] of modulos) {
    const tr = await api("POST", `${base}/entrenar`, { modulo_id, parametros });
    for (let i = 0; ; i++) {
      const e = await api("GET", `/api/trabajos/${tr.id}`);
      if (e.estado === "terminado") break;
      if (e.estado === "fallido" || i > 200) throw new Error(`${modulo_id}: ${e.estado} ${e.mensaje}`);
      await p.waitForTimeout(400);
    }
    ids.push((await api("GET", `${base}/modelos`)).find((m) => m.trabajo_id === tr.id).nombre);
  }
  return { ...pr, modelos: ids };
}
const abrir = async (pr, paso) => { await p.goto(`${url}/#/`); await p.goto(`${url}/#/proyecto/${pr.id}/${paso}`); await p.waitForTimeout(400); };
const ficha = async (pr, nombre) => {
  await abrir(pr, "modelo");
  await p.locator("tr", { hasText: nombre }).locator("[data-accion=ficha]").first().click();
  await p.locator("dialog[open] .ficha-modelo").waitFor();
};
const cerrar = async () => { await p.keyboard.press("Escape"); await p.locator("dialog[open]").waitFor({ state: "hidden" }); };
const lienzo = p.locator("dialog[open] .grafico-lienzo");
const foto = async (nombre) => { await p.setViewportSize({ width: 1250, height: 1500 }); await p.waitForTimeout(300); await p.locator("dialog[open] .graficos").screenshot({ path: `${salida}/${nombre}.png` }); };
const pulsar = async (selector) => { await p.locator(`dialog[open] ${selector}`).first().click(); await p.waitForTimeout(2600); };

const parametros = { validacion: "0" };
const num = await proyecto("numeros", csv, [["numeros_arbol", parametros], ["numeros_bosque", parametros], ["numeros_red", parametros], ["numeros_vecinos", parametros]]);
await ficha(num, num.modelos[0]);
await lienzo.locator("svg").waitFor();
await pulsar("[data-ejemplo='1']");
comprobar(await p.locator("dialog[open] .pasos-arbol li").count() > 0, "el recorrido del árbol se explica paso a paso");
comprobar(await lienzo.locator("[data-nodo] > rect[stroke-width='4']").count() >= 2, "y se señala en el dibujo");
await foto("arbol");
const espera = p.waitForEvent("download");
await p.locator("dialog[open] [data-descargar]").click();
const bajado = await espera;
await bajado.saveAs(`${salida}/arbol.svg`);
comprobar(/^<svg[^>]*xmlns=/.test(readFileSync(`${salida}/arbol.svg`, "utf8")), `se descarga el SVG`)
comprobar(bajado.suggestedFilename() === `${num.modelos[0]} - Árbol.svg`, `con su nombre: ${bajado.suggestedFilename()}`);
await pulsar("[data-tipo=mapa]");
await foto("mapa");
await cerrar();
await ficha(num, num.modelos[1]);
await lienzo.locator("svg").waitFor();
await pulsar("[data-ejemplo='0']");
await foto("bosque");
await pulsar("[data-arbol='2']");
comprobar(await lienzo.locator("[data-nodo]").count() > 0, "al pulsar un árbol del bosque se ve grande");
await cerrar();
await ficha(num, num.modelos[2]);
await lienzo.locator("svg").waitFor();
await pulsar("[data-ejemplo='0']");
await p.locator("dialog[open] [data-opcion=detalle]").check();
await p.waitForTimeout(500);
await foto("red");
await cerrar();
await ficha(num, num.modelos[3]);
await lienzo.locator("svg").waitFor();
await pulsar("[data-ejemplo='2']");
comprobar(await lienzo.locator(".g-nuevo").count() === 1, "el mapa de vecinos enseña la fila nueva");
await foto("vecinos");
await cerrar();
// «¿Por qué?» de una fila, escribiendo en Pruebas.
await abrir(num, "pruebas");
const fila = readFileSync(csv, "utf8").trim().split("\n").at(-1).split(",").slice(1).join(",");
await p.locator("#p-al-escribir").uncheck();
await p.locator("#p-texto").fill(fila);
await p.locator("#b-probar-texto").click();
await p.locator("[data-porque]").first().click();
await lienzo.locator("svg").waitFor();
await p.waitForTimeout(700);
comprobar(await p.locator("dialog[open] .grafico-texto .veredicto").count() === 1, "«¿Por qué?» sigue la fila probada");
await cerrar();

const txt = await proyecto("texto", { saludos: "hola\nhola a todos\nbuenos días\nhola amiga\nbuenas tardes a todos", despedidas: "adiós\nhasta luego\nhasta mañana amiga\nadiós a todos\nnos vemos luego" }, [["texto_regresion", parametros]]);
await ficha(txt, txt.modelos[0]);
await p.locator("dialog[open] .hueco-graficos button").click();
await lienzo.locator("svg").waitFor();
await foto("palabras");
await cerrar();
await abrir(txt, "pruebas");
await p.locator("#p-al-escribir").uncheck();
await p.locator("#p-texto").fill("hola amiga, hasta luego");
await p.locator("#b-probar-texto").click();
await p.locator("[data-porque]").first().click();
await lienzo.locator("svg").waitFor();
await foto("frase");
await cerrar();

const wav = (f, i) => ({ name: `${f}-${i}.wav`, mimeType: "audio/wav", buffer: tono(f + 12 * i) });
const son = await proyecto("audio", { grave: [0, 1, 2, 3, 4, 5].map((i) => wav(250, i)), agudo: [0, 1, 2, 3, 4, 5].map((i) => wav(2500, i)) }, [["audio_mfcc", parametros]]);
await ficha(son, son.modelos[0]);
await p.locator("dialog[open] .hueco-graficos button").click();
await lienzo.locator("svg").waitFor();
await foto("sonidos");
await cerrar();
await abrir(son, "pruebas");
await p.locator("#p-archivos").setInputFiles(wav(2600, 0));
await p.locator("[data-porque]").first().click();
await lienzo.locator("svg").waitFor();
await foto("sonido");
await cerrar();

const fotos = (n) => readdirSync(muestras).filter((x) => x.startsWith(n)).map((x) => archivo(`${muestras}/${x}`, "image/jpeg"));
const img = await proyecto("imagen", { fresa: fotos("fresa_"), "plátano": fotos("platano_") }, [[process.env.IMAGEN ?? "imagen_cnn", parametros]]);
await abrir(img, "pruebas");
await p.locator("#p-archivos").setInputFiles(archivo(`${muestras}/fresa_3.jpg`, "image/jpeg"));
await p.locator("[data-porque]").first().click();
const antes = Date.now();
await lienzo.locator("svg image").waitFor({ timeout: 60000 });
console.log("foto explicada en", Date.now() - antes, "ms");
await foto("foto");
await cerrar();
// Tema oscuro.
await p.evaluate(() => { document.documentElement.dataset.base = "oscuro"; });
await ficha(num, num.modelos[3]);
await p.evaluate(() => { document.documentElement.dataset.base = "oscuro"; });
await lienzo.locator("svg").waitFor();
await foto("oscuro");
comprobar(!errores.length, `sin errores en la consola ${errores.join(" | ")}`);
await b.close();
