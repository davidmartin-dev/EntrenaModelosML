// Recorrido de la fase 7 (panel de administración) en un navegador real.
// Uso: node recorrido_fase7.mjs URL CARPETA_CAPTURAS ZIP_MODULO [MYSQL_USUARIO MYSQL_CLAVE MYSQL_BASE]
//   ZIP_MODULO: ejemplos/modulos/texto_centroide.zip (python ejemplos/modulos/empaquetar.py).
//   Con los datos de MySQL/MariaDB (base vacía en 127.0.0.1:3306) se prueba también la migración.
// Entregable de la fase: el administrador instala un módulo nuevo desde un .zip y lo deshabilita.
import fs from "node:fs";
import { chromium } from "playwright";

const [url, capturas, zipModulo, myUsuario, myClave, myBase] = process.argv.slice(2);
fs.mkdirSync(capturas, { recursive: true });
const navegador = await chromium.launch({ executablePath: process.env.CHROME || undefined });
const errores = [];
let fallos = 0;
const comprobar = (condicion, texto) => {
  console.log(`${condicion ? "✓" : "✗"} ${texto}`);
  if (!condicion) fallos++;
};

// Preparación: administrador, un grupo y un proyecto de texto con frases.
const prep = await navegador.newContext();
const api = async (metodo, ruta, cuerpo) => {
  const r = await prep.request.fetch(`${url}${ruta}`, { method: metodo, data: cuerpo, headers: { "X-EntrenaModelosML": "1" } });
  if (!r.ok()) throw new Error(`${ruta}: ${r.status()} ${await r.text()}`);
  return r.status() === 204 ? null : r.json();
};
await api("POST", "/api/instalacion/admin", { usuario: "admin", nombre: "Admin", clave: "clave-admin" });
const g = await api("POST", "/api/grupos", { nombre: "1º ESO A" });
const p = await api("POST", `/api/grupos/${g.id}/proyectos`, { nombre: "Saludos", clave: "clave1234", tipo: "texto" });
for (const [nombre, frases] of [["hola", "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola\nbuenas noches"],
  ["adios", "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao adiós\nhasta pronto"]]) {
  const c = await api("POST", `/api/proyectos/${p.id}/clases`, { nombre });
  await api("POST", `/api/proyectos/${p.id}/clases/${c.id}/frases`, { texto: frases });
}

const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1280, height: 900 } });
const pagina = await contexto.newPage();
pagina.on("pageerror", (e) => errores.push(e.message));
// El 409 del paquete repetido es esperado: el resto de errores de consola, no.
pagina.on("console", (m) => m.type() === "error" && !m.text().includes("409") && errores.push(m.text()));
const limpiarAvisos = () => pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren());
const aviso = (texto, segundos = 60) => pagina.locator(".aviso", { hasText: texto }).last().waitFor({ timeout: segundos * 1000 });
const foto = async (nombre) => { await limpiarAvisos(); await pagina.screenshot({ path: `${capturas}/${nombre}.png`, fullPage: true }); };
const pestana = async (nombre) => { await pagina.getByRole("tab", { name: nombre }).click(); };

await pagina.goto(url);
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Contraseña").fill("clave-admin");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.getByRole("tab", { name: "Cuentas y proyectos" }).waitFor();
comprobar(await pagina.getByRole("tab").count() === 8, "el panel tiene ocho pestañas");
await pagina.locator("#tabla-proyectos").getByText("Saludos").waitFor();
await foto("71-admin-cuentas");

// --- 1. Módulos: instalar desde .zip, prueba automática, deshabilitar -------------------------
await pestana("Módulos");
await pagina.locator("#tabla-modulos tr", { hasText: "texto_naive_bayes" }).waitFor({ state: "attached" });
// Con 12 módulos la lista tiene dos páginas: se muestran todos.
await pagina.locator("#tabla-modulos").getByLabel("Mostrar").selectOption("0");
await pagina.locator("#f-paquete input[type=file]").setInputFiles(zipModulo);
await pagina.locator("#f-paquete").getByRole("button", { name: "Instalar" }).click();
await aviso("instalado");
const fila = pagina.locator("#tabla-modulos tr", { hasText: "texto_centroide" });
await fila.waitFor();
comprobar(await fila.getByText("Deshabilitado").count() === 1, "recién instalado, el módulo está deshabilitado mientras se prueba");
await aviso("ya está habilitado", 120);
await fila.locator(".estado", { hasText: "Correcta" }).waitFor();
comprobar(await fila.getByText("Habilitado", { exact: true }).count() === 1, "pasa la prueba con datos de ejemplo y queda habilitado");
await foto("72-admin-modulo-instalado");
let algoritmos = (await api("GET", `/api/proyectos/${p.id}/algoritmos`)).algoritmos.map((a) => a.id);
comprobar(algoritmos.includes("texto_centroide"), "el alumnado ya puede elegirlo para entrenar");
await fila.getByRole("button", { name: "Deshabilitar" }).click();
await aviso("deshabilitado");
await fila.getByText("Deshabilitado").waitFor();
algoritmos = (await api("GET", `/api/proyectos/${p.id}/algoritmos`)).algoritmos.map((a) => a.id);
comprobar(!algoritmos.includes("texto_centroide"), "el administrador lo deshabilita y deja de ofrecerse");
await foto("73-admin-modulo-deshabilitado");

// Volver a subirlo sin marcar «Sustituir» avisa del error.
await pagina.locator("#f-paquete input[type=file]").setInputFiles(zipModulo);
await pagina.locator("#f-paquete").getByRole("button", { name: "Instalar" }).click();
await aviso("ya está instalado");
comprobar(true, "subir otra vez el mismo módulo pide marcar «Sustituir»");

// Exportadores: deshabilitar y habilitar uno.
const filaExp = pagina.locator("#tabla-exportadores tr[data-id=python]");
await filaExp.getByRole("button", { name: "Deshabilitar" }).click();
await aviso("Exportador");
await filaExp.getByRole("button", { name: "Habilitar" }).waitFor();
await pagina.locator("#tabla-exportadores").scrollIntoViewIfNeeded();
await foto("74-admin-exportadores");
await filaExp.getByRole("button", { name: "Habilitar" }).click();
await aviso("habilitado");
comprobar(true, "un exportador se deshabilita y se habilita");

// Eliminar el módulo instalado.
await fila.getByRole("button", { name: "Eliminar el módulo" }).click();
await pagina.locator("#dialogo").getByRole("button", { name: "Borrar" }).click();
await aviso("eliminado");
await fila.waitFor({ state: "detached" });
comprobar(true, "el módulo instalado se elimina");

// --- 2. Servidor: estado y perfil de recursos -------------------------------------------------
await pestana("Servidor");
await pagina.locator(".dato-estado h3", { hasText: "Memoria" }).waitFor();
await pagina.locator("#tabla-trabajadores tbody tr").first().waitFor({ timeout: 30000 });
comprobar(await pagina.locator("#tabla-trabajadores tbody tr").count() === 2, "se ven los dos trabajadores vivos");
await pagina.locator("#f-perfil select[name=perfil]").selectOption("pequeno");
comprobar(await pagina.locator("#f-perfil input[name=max_epocas]").inputValue() === "100", "el perfil pequeño rellena sus valores");
await pagina.locator("#f-perfil").getByRole("button", { name: "Guardar" }).click();
await aviso("Ajustes guardados");
await foto("75-admin-servidor");

// --- 3. Caducidad ------------------------------------------------------------------------------
await pestana("Caducidad");
await pagina.getByLabel("Archivar tras días sin uso").fill("30");
await pagina.getByLabel("Borrar tras días archivado").fill("180");
await pagina.getByRole("button", { name: "Ver a qué proyectos afecta" }).click();
await pagina.getByRole("heading", { name: "Proyectos afectados ahora" }).waitFor();
await pagina.locator("#f-caducidad").getByRole("button", { name: "Guardar" }).click();
await aviso("Caducidad guardada");
comprobar(await pagina.getByText("La caducidad está activada.").count() === 1, "la caducidad se activa con vista previa");
await foto("76-admin-caducidad");
await pagina.getByLabel("Archivar tras días sin uso").fill("0");
await pagina.getByLabel("Borrar tras días archivado").fill("0");
await pagina.locator("#f-caducidad").getByRole("button", { name: "Guardar" }).click();
await aviso("Caducidad guardada");

// --- 4. Copias de seguridad ---------------------------------------------------------------------
await pestana("Copias de seguridad");
await pagina.getByRole("button", { name: "Crear una copia ahora" }).click();
await aviso("Copia creada", 120);
await pagina.locator("#tabla-copias tbody tr").first().waitFor();
const descarga = await pagina.locator("#tabla-copias a[aria-label='Descargar la copia']").first().getAttribute("href");
const r = await pagina.request.get(`${url}${descarga}`);
comprobar(r.ok() && (await r.body()).length > 1000, "la copia se crea y se descarga");
await foto("77-admin-copias");

// --- 5. Base de datos ---------------------------------------------------------------------------
await pestana("Base de datos");
await pagina.getByText(/La plataforma usa SQLite/).waitFor();
if (myUsuario) {
  await pagina.locator("#f-bd").getByLabel("Servidor").fill("127.0.0.1");
  await pagina.locator("#f-bd").getByLabel("Base de datos", { exact: true }).fill(myBase);
  await pagina.locator("#f-bd").getByLabel("Usuario").fill(myUsuario);
  await pagina.locator("#f-bd").getByLabel("Contraseña").fill(myClave);
  await pagina.getByRole("button", { name: "Probar la conexión" }).click();
  await aviso("Conexión correcta");
  await pagina.locator("#f-bd").getByRole("button", { name: "Migrar" }).click();
  await pagina.locator("#dialogo").getByRole("button", { name: "Migrar" }).click();
  await aviso("Base de datos migrada", 120);
  const linea = await pagina.locator("#bd-linea").innerText();
  comprobar(linea.includes("mysql+pymysql://") && linea.includes("[base_datos]"), "migración a MariaDB copiada y comprobada");
  await foto("78-admin-base-datos");
} else {
  await foto("78-admin-base-datos");
}

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
process.exit(fallos ? 1 : 0);
