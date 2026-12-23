// Recorrido de la fase 3 (cola de entrenamientos, módulos y registro de modelos) en un navegador real.
// Uso: node recorrido_fase3.mjs http://127.0.0.1:8765 carpeta_capturas
// El servidor debe arrancar con una base de datos vacía y con trabajadores (orden «servir» sin
// --sin-trabajadores). Entregable de la fase: el módulo de prueba entrena, se pausa, se reanuda
// y se cancela desde la web.
import { chromium } from "playwright";

const [url, capturas = "capturas"] = process.argv.slice(2);
const navegador = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome" });
const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 860 } });
const pagina = await contexto.newPage();
const errores = [];
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const foto = async (n, { avisos = false } = {}) => {
  if (!avisos) await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
  await pagina.screenshot({ path: `${capturas}/${n}.png`, fullPage: true });
};
const comprobar = (cond, texto) => { if (!cond) throw new Error(`Falla: ${texto}`); console.log(`✓ ${texto}`); };
const aviso = (texto) => pagina.locator(".aviso", { hasText: texto }).first().waitFor({ timeout: 60_000 });
const progreso = async () => Number(await pagina.locator("#caja-entrenar [role=progressbar]").getAttribute("aria-valuenow"));
const esperarEstado = (texto) => pagina.locator("#caja-entrenar .estado", { hasText: texto }).waitFor({ timeout: 60_000 });

// Preparación por la API: administración, docente, grupo y dos proyectos de textos con frases.
const api = async (c, metodo, ruta, cuerpo) => {
  const r = await c.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const FRASES = {
  saludo: "hola\nbuenos días\nbuenas tardes\nbuenas noches\nhola qué tal\nhey\nqué tal estás\nhola a todos\nbuenos días profe\nholi",
  despedida: "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao\nhasta pronto\nme voy ya\nadiós a todos\nhasta otra\nbuenas noches me voy",
  pregunta: "qué hora es\ncuándo es el examen\ndónde está la clase\npor qué llueve\ncómo se hace\nquién viene\ncuánto cuesta\nqué día es hoy\npuedo salir\nhay deberes",
};
const prep = await navegador.newContext();
await api(prep, "POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
await api(prep, "POST", "/api/admin/docentes", { usuario: "ana", nombre: "Ana López", clave: "clave-ana" });
// El módulo de prueba no se habilita al instalar (fase 4): lo habilita la administración.
await api(prep, "PATCH", "/api/admin/modulos/demo_lineal", { habilitado: true });
await api(prep, "DELETE", "/api/sesion");
await api(prep, "POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana" });
const g = await api(prep, "POST", "/api/grupos", { nombre: "1º ESO A" });
const proyectos = {};
for (const nombre of ["Chatbot", "Chatbot 2"]) {
  const p = await api(prep, "POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "clave1234", tipo: "texto" });
  for (const [clase, texto] of Object.entries(FRASES)) {
    const c = await api(prep, "POST", `/api/proyectos/${p.id}/clases`, { nombre: clase });
    await api(prep, "POST", `/api/proyectos/${p.id}/clases/${c.id}/frases`, { texto });
  }
  proyectos[nombre] = p;
}

// 1. El alumnado entra y va al paso «2. Generar modelo».
await pagina.goto(url);
const f = pagina.locator("#f-entrar");
await f.getByLabel("Nombre del proyecto").fill("chatbot");
await f.getByLabel("Contraseña").fill("clave1234");
await f.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: "Clases" }).waitFor();
await pagina.getByRole("link", { name: /2\. Generar modelo/ }).click();
await pagina.getByRole("heading", { name: "Entrenar un modelo" }).waitFor();
await pagina.getByRole("radio", { name: /Clasificador lineal sencillo/ }).check();
await pagina.locator("#estimacion", { hasText: "Tardará" }).waitFor();
comprobar(await pagina.locator(".chips-clases li").count() === 3, "el paso 2 muestra las tres clases y la estimación de tiempo");
comprobar(await pagina.locator("#param-tasa").isHidden(), "las opciones avanzadas empiezan ocultas");
await foto("31-generar-modelo");

// 2. Opciones avanzadas: más épocas y una espera por época para que dé tiempo a pausar.
await pagina.getByLabel("Mostrar opciones avanzadas").check();
await pagina.locator("#param-epocas").fill("80");
await pagina.getByLabel("Espera por época (ms)").fill("150");
await pagina.locator("#estimacion", { hasText: /Tardará unos (1[0-9]|[2-9][0-9]) s/ }).waitFor();
comprobar(true, "la estimación cambia con los parámetros (80 épocas × 150 ms)");
await foto("32-opciones-avanzadas");

// 3. Entrenar, pausar, reanudar y cancelar.
await pagina.getByRole("button", { name: "Entrenar", exact: true }).click();
await aviso("en la cola");
await esperarEstado("Entrenando");
await pagina.waitForFunction(() => Number(document.querySelector("#caja-entrenar [role=progressbar]")?.getAttribute("aria-valuenow")) >= 25, null, { timeout: 60_000 });
comprobar(true, "el progreso avanza en vivo");
await foto("33-entrenando");
await pagina.getByRole("button", { name: "Pausar" }).click();
await esperarEstado("En pausa");
const enPausa = await progreso();
await pagina.waitForTimeout(2500);
comprobar(await progreso() === enPausa && enPausa > 0 && enPausa < 100, `en pausa el progreso se queda en ${enPausa} %`);
await foto("34-en-pausa");
await pagina.getByRole("button", { name: "Reanudar" }).click();
await aviso("Entrenamiento reanudado");
await esperarEstado("Entrenando");
await pagina.waitForFunction((p) => Number(document.querySelector("#caja-entrenar [role=progressbar]")?.getAttribute("aria-valuenow")) > p, enPausa, { timeout: 60_000 });
comprobar(true, "al reanudar sigue desde donde se pausó");
await pagina.getByRole("button", { name: "Cancelar entrenamiento" }).click();
await pagina.locator("#dialogo").getByRole("button", { name: "Cancelar entrenamiento" }).click();
await aviso("cancelado");
await pagina.getByRole("heading", { name: "Entrenar un modelo" }).waitFor();
await pagina.locator("#caja-historial summary").click();
comprobar(await pagina.locator("#caja-historial .estado", { hasText: "Cancelado" }).count() === 1, "cancelado: vuelve el formulario y queda en el historial");
comprobar(await pagina.locator("#caja-modelos .vacio").count() === 1, "un entrenamiento cancelado no deja modelo");

// 4. Entrenamiento completo y ficha del modelo.
await pagina.getByRole("button", { name: "Valores por defecto" }).click();
await pagina.getByRole("button", { name: "Entrenar", exact: true }).click();
await aviso("¡Modelo listo!");
await pagina.locator("#caja-modelos tbody tr").first().waitFor();
comprobar(await pagina.locator("#caja-modelos tbody tr").count() === 1, "al terminar aparece el modelo en el registro");
await foto("35-registro-modelos", { avisos: true });
await pagina.getByRole("button", { name: "Ver la ficha" }).click();
await pagina.locator(".ficha-modelo .matriz").waitFor();
comprobar(await pagina.locator(".matriz tbody tr").count() === 3 && await pagina.locator(".barras-clase li").count() === 3,
  "la ficha muestra aciertos por clase y la matriz de confusión 3×3");
await pagina.locator("#dialogo textarea[name=notas]").fill("Con 40 épocas acierta casi todo. Probar con más frases de preguntas.");
await pagina.evaluate(() => { document.getElementById("dialogo-cuerpo").scrollTop = 0; });
await pagina.locator("#dialogo").screenshot({ path: `${capturas}/36-ficha-modelo.png` });
await pagina.locator("#dialogo").getByRole("button", { name: "Guardar" }).click();
await aviso("Notas guardadas.");
await pagina.getByRole("button", { name: "Cambiar el nombre" }).click();
await pagina.locator("#dialogo input[name=nombre]").fill("Primer chatbot");
await pagina.locator("#dialogo").getByRole("button", { name: "Aceptar" }).click();
await aviso("Modelo renombrado");
await pagina.getByRole("cell", { name: /Primer chatbot/ }).waitFor();
comprobar(true, "notas y nombre del modelo guardados");
await pagina.getByRole("button", { name: "Salir" }).click();

// 5. La docente ve la cola en su panel y pausa un trabajo desde allí.
const prep2 = await navegador.newContext();
await api(prep2, "POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana" });
await api(prep2, "POST", `/api/proyectos/${proyectos["Chatbot 2"].id}/entrenar`, { modulo_id: "demo_lineal", parametros: { epocas: 200, espera_ms: 150 } });
await prep2.close();
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("ana");
await pagina.getByLabel("Contraseña").fill("clave-ana");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("link", { name: "Panel" }).click();
await pagina.locator("#seccion-cola .estado", { hasText: "Entrenando" }).waitFor({ timeout: 30_000 });
await pagina.waitForFunction(() => Number(document.querySelector("#seccion-cola [role=progressbar]")?.getAttribute("aria-valuenow")) >= 10, null, { timeout: 60_000 });
comprobar(await pagina.locator("#seccion-cola tr", { hasText: "Chatbot 2" }).count() === 1, "la cola del panel muestra el entrenamiento en marcha");
await foto("37-panel-cola");
await pagina.locator("#seccion-cola tr", { hasText: "Chatbot 2" }).getByRole("button", { name: "Pausar" }).click();
await aviso("Pausando");
await pagina.locator("#seccion-cola .estado", { hasText: "En pausa" }).waitFor({ timeout: 30_000 });
comprobar(true, "la docente pausa el entrenamiento desde el panel");
await pagina.locator("#seccion-cola tr", { hasText: "Chatbot 2" }).getByRole("button", { name: "Cancelar entrenamiento" }).click();
await pagina.locator("#dialogo").getByRole("button", { name: "Cancelar entrenamiento" }).click();
await pagina.locator("#seccion-cola .estado", { hasText: "Cancelado" }).waitFor({ timeout: 30_000 });
comprobar(true, "y lo cancela");
// La docente abre el paso 2 del proyecto de su alumnado.
await pagina.goto(`${url}/#/proyecto/${proyectos.Chatbot.id}/modelo`);
await pagina.getByRole("cell", { name: /Primer chatbot/ }).waitFor();
comprobar(true, "la docente ve el registro de modelos del proyecto");
await pagina.getByRole("button", { name: "Salir" }).click();

// 6. Administración: módulos de algoritmos y su prueba.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Contraseña").fill("clave-admin");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.getByRole("tab", { name: "Módulos" }).click();
const fila = pagina.locator("#tabla-modulos tr", { hasText: "demo_lineal" });
await fila.waitFor();
await fila.getByRole("button", { name: "Probar el módulo" }).click();
await aviso("ha pasado la prueba");
comprobar(await fila.locator(".estado", { hasText: "Correcta" }).count() === 1, "la prueba del módulo se ejecuta en la cola y pasa");
await pagina.locator("#panel-modulos").scrollIntoViewIfNeeded();
await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
await pagina.locator("#panel-modulos").screenshot({ path: `${capturas}/38-admin-modulos.png` });
await fila.getByRole("button", { name: "Deshabilitar" }).click();
await aviso("deshabilitado");
await fila.getByRole("button", { name: "Habilitar" }).click();
await aviso("habilitado");
comprobar(true, "el administrador deshabilita y habilita el módulo");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
