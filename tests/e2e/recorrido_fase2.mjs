// Recorrido de la fase 2 (editor de clases y datos) en un navegador real.
// Uso: node recorrido_fase2.mjs http://127.0.0.1:8765 carpeta_capturas carpeta_muestras
// El servidor debe arrancar con una base de datos vacía. La carpeta de muestras debe
// tener fresa_*.jpg, platano_*.jpg, frutas.zip (frutas/limon, frutas/platano),
// palmas.ogg y frases_saludo.txt. Cámara y micrófono se simulan con los dispositivos
// falsos de Chrome.
import { readdirSync } from "node:fs";
import { chromium } from "playwright";

const [url, capturas = "capturas", muestras = "muestras"] = process.argv.slice(2);
const navegador = await chromium.launch({
  executablePath: process.env.CHROME || "/usr/bin/google-chrome",
  args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
});
const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 860 }, permissions: ["camera", "microphone"] });
const pagina = await contexto.newPage();
const errores = [];
pagina.on("pageerror", (e) => errores.push(e.message));
pagina.on("console", (m) => m.type() === "error" && errores.push(m.text()));
const foto = async (n) => {
  await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
  await pagina.screenshot({ path: `${capturas}/${n}.png`, fullPage: true });
};
const comprobar = (cond, texto) => { if (!cond) throw new Error(`Falla: ${texto}`); console.log(`✓ ${texto}`); };
const archivos = (prefijo) => readdirSync(muestras).filter((f) => f.startsWith(prefijo)).map((f) => `${muestras}/${f}`);

// Preparación por la API: administrador, docente, grupo y tres proyectos.
const api = async (c, metodo, ruta, cuerpo) => {
  const r = await c.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
const prep = await navegador.newContext();
await api(prep, "POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
await api(prep, "POST", "/api/admin/docentes", { usuario: "ana", nombre: "Ana López", clave: "clave-ana" });
await api(prep, "DELETE", "/api/sesion");
await api(prep, "POST", "/api/sesion/usuario", { usuario: "ana", clave: "clave-ana" });
const g = await api(prep, "POST", "/api/grupos", { nombre: "1º ESO A" });
for (const [nombre, tipo] of [["Frutas", "imagen"], ["Sonidos", "audio"], ["Saludos", "texto"]]) {
  await api(prep, "POST", `/api/grupos/${g.id}/proyectos`, { nombre, clave: "clave1234", tipo,
    instrucciones: tipo === "imagen" ? "## Reto\n\nCrea las clases **fresa**, **plátano** y **limón**." : "" });
}
await prep.close();

async function entrarProyecto(nombre) {
  await pagina.goto(url);
  const f = pagina.locator("#f-entrar");
  await f.getByLabel("Nombre del proyecto").fill(nombre);
  await f.getByLabel("Contraseña").fill("clave1234");
  await f.getByRole("button", { name: "Entrar" }).click();
  await pagina.getByRole("heading", { name: "Clases" }).waitFor();
}
const crearClase = async (nombre) => {
  await pagina.locator("#nueva-clase").fill(nombre);
  await pagina.locator("#f-clase").getByRole("button", { name: "Añadir" }).click();
  await pagina.getByRole("heading", { level: 2, name: new RegExp(`^${nombre}`) }).waitFor();
  await pagina.locator(".aviso", { hasText: `Clase «${nombre}» creada.` }).waitFor();
};
const claseEnLista = (nombre) => pagina.locator(".lista-clases li", { hasText: nombre });
const cuenta = async (nombre) => Number((await claseEnLista(nombre).locator(".contador").textContent()).trim());

// 1. Proyecto de imágenes: instrucciones, clases, subida de archivos y .zip.
await entrarProyecto("frutas");
await pagina.getByRole("button", { name: "Cerrar" }).click();
await foto("11-editor-vacio");
await crearClase("fresa");
await pagina.locator("#i-archivos").setInputFiles(archivos("fresa_"));
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.imagen").length === 12);
comprobar(await cuenta("fresa") === 12, "sube 12 fotos a la clase fresa");
await crearClase("plátano");
await pagina.locator("#i-archivos").setInputFiles(archivos("platano_"));
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.imagen").length === 6);
await pagina.locator("#b-importar").click();
await pagina.locator("#i-importar").setInputFiles(`${muestras}/frutas.zip`);
await claseEnLista("limon").waitFor();
comprobar(await cuenta("limon") === 6 && await cuenta("plátano") === 6 && await pagina.locator(".lista-clases li").count() === 3, "el .zip crea la clase limon, reconoce «platano» como «plátano» y no repite fotos");

// 2. Cámara (simulada): ráfaga de fotos en una clase «fondo».
await crearClase("fondo");
await pagina.getByRole("button", { name: /Cámara/ }).click();
await pagina.locator("dialog.captura video").waitFor();
await pagina.waitForFunction(() => document.querySelector("dialog.captura video").videoWidth > 0);
const rafaga = pagina.getByRole("button", { name: /Ráfaga/ });
await rafaga.hover();
await pagina.mouse.down();
await pagina.waitForTimeout(1600);
await pagina.mouse.up();
await pagina.getByRole("button", { name: "Hacer foto" }).click();
await pagina.waitForTimeout(300);
await foto("12-camara");
await pagina.locator("dialog.captura").getByRole("button", { name: "Cerrar" }).click();
await pagina.waitForFunction(() => Number(document.querySelector(".lista-clases li:last-child .contador").textContent) >= 5);
comprobar(await cuenta("fondo") >= 5, `la cámara añade ${await cuenta("fondo")} fotos en ráfaga`);

// 3. Mover con selección múltiple y arrastrar; papelera y restaurar.
await claseEnLista("fresa").locator("button").first().click();
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.imagen").length === 12);
const casillas = pagina.locator(".ejemplo.imagen input");
for (let i = 0; i < 3; i++) await casillas.nth(i).check();
await pagina.locator(".mover-a select").selectOption({ label: "limon" });
await pagina.getByRole("button", { name: /^Mover los seleccionados/ }).click();
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.imagen").length === 9);
comprobar(await cuenta("limon") === 9, "mueve 3 fotos seleccionadas a otra clase");
await pagina.locator(".ejemplo.imagen").first().dragTo(claseEnLista("plátano"));
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.imagen").length === 8);
comprobar(await cuenta("plátano") === 7, "arrastra una foto a otra clase");
await casillas.nth(0).check();
await casillas.nth(1).check();
await pagina.getByRole("button", { name: "A la papelera" }).click();
await pagina.getByRole("button", { name: "Papelera (2)" }).waitFor();
await foto("13-editor-imagenes");
await pagina.getByRole("button", { name: "Papelera (2)" }).click();
await pagina.getByRole("button", { name: "Seleccionar todos" }).click();
await pagina.getByRole("button", { name: "Restaurar" }).click();
await pagina.getByRole("button", { name: "Papelera (0)" }).waitFor();
await pagina.locator(".aviso", { hasText: "2 ejemplos restaurados." }).waitFor();
comprobar(await cuenta("fresa") === 8, "restaura desde la papelera");

// 4. Renombrar, reordenar y borrar una clase.
await claseEnLista("limon").locator("button").first().click();
await pagina.getByRole("button", { name: "Cambiar el nombre de la clase" }).click();
await pagina.locator("#dialogo input[name=nombre]").fill("limón");
await pagina.locator("#dialogo").getByRole("button", { name: "Aceptar" }).click();
await claseEnLista("limón").waitFor();
await pagina.locator(".aviso", { hasText: "La clase «limon» ahora se llama «limón»." }).waitFor();
await pagina.getByRole("button", { name: "Subir la clase fondo" }).click();
await pagina.locator(".aviso", { hasText: "Orden de las clases guardado." }).waitFor();
await pagina.waitForFunction(() => document.querySelector(".lista-clases li:nth-child(3) .nombre-clase").textContent === "fondo");
comprobar(true, "renombra y reordena clases");
const exportacion = pagina.waitForEvent("download");
await pagina.getByRole("button", { name: "Exportar .zip" }).click();
const descarga = await exportacion;
await pagina.locator(".aviso", { hasText: /Proyecto exportado/ }).waitFor();
comprobar((await descarga.suggestedFilename()) === "Frutas.zip", "exporta el proyecto en .zip");
await pagina.getByRole("button", { name: "Salir" }).click();

// 5. Proyecto de sonidos: archivo troceado en segundos y micrófono simulado.
await entrarProyecto("sonidos");
await crearClase("pitido");
await pagina.locator("#i-archivos").setInputFiles(`${muestras}/palmas.ogg`);
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.sonido").length === 4);
comprobar(true, "un sonido de 4 s se convierte en 4 ejemplos de 1 s");
await crearClase("fondo");
await pagina.getByRole("button", { name: /Micrófono/ }).click();
await pagina.getByRole("button", { name: /Grabar$/ }).click();
await pagina.waitForTimeout(2300);
await foto("14-microfono");
await pagina.getByRole("button", { name: /Parar/ }).click();
await pagina.getByRole("button", { name: "Grabar 1 segundo" }).click();
await pagina.waitForTimeout(1600);
await pagina.locator("dialog.captura").getByRole("button", { name: "Cerrar" }).click();
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.sonido").length >= 3);
comprobar(await cuenta("fondo") >= 3, `el micrófono añade ${await cuenta("fondo")} segundos de sonido`);
await foto("15-editor-sonidos");
await pagina.getByRole("button", { name: "Salir" }).click();

// 6. Proyecto de textos: frases pegadas y archivo .txt.
await entrarProyecto("saludos");
await crearClase("saludo");
await pagina.getByLabel("Escribe o pega frases, una por línea").fill("hola\nhola\nqué pasa\nbuenas");
await pagina.getByRole("button", { name: "Añadir frases" }).click();
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.frase").length === 3);
await pagina.locator("#i-archivos").setInputFiles(`${muestras}/frases_saludo.txt`);
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.frase").length === 7);
comprobar(await cuenta("saludo") === 7, "frases pegadas y desde .txt, sin repetidas");
await crearClase("despedida");
await pagina.getByLabel("Escribe o pega frases, una por línea").fill("adiós\nhasta luego\nnos vemos");
await pagina.getByRole("button", { name: "Añadir frases" }).click();
await pagina.waitForFunction(() => document.querySelectorAll(".ejemplo.frase").length === 3);
await foto("16-editor-textos");
await pagina.getByRole("button", { name: "Salir" }).click();

// 7. La docente abre el proyecto de su alumnado desde su lista.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("ana");
await pagina.getByLabel("Contraseña").fill("clave-ana");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("button", { name: /1º ESO A/ }).click();
await pagina.getByRole("cell", { name: "Frutas" }).waitFor();
await foto("18-docente-iconos");
// Renombrar un proyecto desde la lista.
await pagina.getByRole("row", { name: /Saludos/ }).getByRole("button", { name: "Cambiar el nombre del proyecto" }).click();
await pagina.locator("#dialogo input[name=nombre]").fill("Saludos y despedidas");
await pagina.locator("#dialogo").getByRole("button", { name: "Aceptar" }).click();
await pagina.locator(".aviso", { hasText: "El proyecto «Saludos» ahora se llama «Saludos y despedidas»." }).waitFor();
await pagina.getByRole("cell", { name: "Saludos y despedidas" }).waitFor();
comprobar(true, "la docente renombra un proyecto y la lista se actualiza");
await pagina.getByRole("row", { name: /Frutas/ }).getByRole("link", { name: "Abrir el proyecto (clases y ejemplos)" }).click();
await pagina.getByRole("heading", { name: "Clases" }).waitFor();
await claseEnLista("limón").waitFor();
await foto("17-docente-editor");
comprobar(await pagina.locator(".lista-clases li").count() === 4, "la docente abre el editor del proyecto de su alumnado");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
