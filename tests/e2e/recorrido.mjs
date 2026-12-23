// Recorrido completo de la fase 1 en un navegador real (Playwright + Chrome).
// Uso: node recorrido.mjs http://127.0.0.1:8765 carpeta_capturas carpeta_datos_del_servidor
// El servidor debe arrancar con una base de datos vacía.
import { mkdirSync, writeFileSync } from "node:fs";
import { chromium } from "playwright";

const [url, capturas = "capturas", datos = "datos"] = process.argv.slice(2);
const navegador = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome" });
const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1200, height: 800 } });
const pagina = await contexto.newPage();
const errores = [];
pagina.on("pageerror", (e) => errores.push(e.message));
// Los 401 de la clave incorrecta son esperados.
pagina.on("console", (m) => m.type() === "error" && !m.text().includes("status of 401") && errores.push(m.text()));
// Los avisos se quitan antes de cada captura para que no tapen la página.
const foto = async (n) => { await pagina.evaluate(() => document.getElementById("avisos")?.replaceChildren()); await pagina.screenshot({ path: `${capturas}/${n}.png`, fullPage: true }); };
const comprobar = (cond, texto) => { if (!cond) throw new Error(`Falla: ${texto}`); console.log(`✓ ${texto}`); };

// 1. Instalación: crear el administrador.
await pagina.goto(url);
await pagina.getByRole("heading", { name: "Bienvenida a EntrenaModelosML" }).waitFor();
await foto("01-instalacion");
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Nombre").fill("Administración");
await pagina.getByLabel("Contraseña nueva").fill("clave-admin");
await pagina.getByRole("button", { name: "Crear administrador" }).click();
await pagina.getByRole("heading", { name: "Hola, Administración" }).waitFor();
comprobar(true, "instalación y entrada del administrador");

// 2. Alta de una docente desde Administración.
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.getByRole("heading", { name: "Docentes y administradores" }).waitFor();
const fAlta = pagina.locator("#f-docente");
await fAlta.getByLabel("Usuario").fill("ana");
await fAlta.getByLabel("Nombre").fill("Ana López");
await fAlta.getByLabel("Contraseña nueva").fill("clave-ana");
await fAlta.getByRole("button", { name: "Crear" }).click();
await pagina.getByRole("cell", { name: "ana", exact: true }).waitFor();
await foto("02-administracion");
comprobar(true, "el administrador crea la cuenta de una docente");
await pagina.getByRole("button", { name: "Salir" }).click();

// 3. La docente entra, crea un grupo y un proyecto.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("ana");
await pagina.getByLabel("Contraseña").fill("clave-ana");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: "Hola, Ana López" }).waitFor();
await pagina.getByPlaceholder("Nuevo grupo, p. ej. 1º ESO A").fill("1º ESO A");
await pagina.getByRole("button", { name: "Añadir" }).click();
await pagina.getByRole("heading", { name: "1º ESO A" }).waitFor();
const codigo = (await pagina.locator(".codigo").textContent()).trim();
comprobar(/^[A-Z2-9]{6}$/.test(codigo), `la docente crea un grupo con código ${codigo}`);
const fProyecto = pagina.locator("#f-proyecto");
await fProyecto.getByLabel("Nombre del proyecto").fill("Frutas de Ana");
await fProyecto.getByLabel("¿Qué quieres reconocer?").selectOption("imagen");
await fProyecto.getByLabel("Contraseña del proyecto").fill("fresa-ana");
await fProyecto.getByLabel(/Instrucciones para el alumnado/).fill(
  "## Reto\n\nEnseña al modelo a distinguir **fresas**, **plátanos** y *limones*.\n\n1. Haz 20 fotos de cada fruta.\n2. Usa fondos distintos.\n\n- [ ] Clases creadas\n- [ ] Modelo entrenado\n\n> Pista: más variedad es mejor que más fotos iguales.");
await fProyecto.getByRole("button", { name: "Vista previa" }).click();
await fProyecto.locator(".vista-previa strong", { hasText: "fresas" }).waitFor();
await foto("03a-nuevo-proyecto-instrucciones");
comprobar(true, "vista previa del Markdown en el formulario de nuevo proyecto");
await fProyecto.getByRole("button", { name: "Crear" }).click();
await pagina.getByRole("cell", { name: "Frutas de Ana" }).waitFor();
await foto("03-docente");
comprobar(true, "la docente crea un proyecto de imágenes");
await pagina.getByRole("button", { name: "Salir" }).click();

// 4. Un alumno entra en ese proyecto con su clave (sin tildes ni mayúsculas en el nombre).
await pagina.getByRole("heading", { name: "Entrar en mi proyecto" }).waitFor();
const fEntrar = pagina.locator("#f-entrar");
await fEntrar.getByLabel("Nombre del proyecto").fill("frutas de ana");
await fEntrar.getByLabel("Contraseña").fill("mal");
await fEntrar.getByRole("button", { name: "Entrar" }).click();
await pagina.getByText("Nombre o contraseña incorrectos.").waitFor();
comprobar(true, "clave incorrecta rechazada con mensaje traducido");
await fEntrar.getByLabel("Contraseña").fill("fresa-ana");
await fEntrar.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("heading", { name: "Instrucciones: Frutas de Ana" }).waitFor();
await pagina.locator("#dialogo .markdown :is(h2, h3)", { hasText: "Reto" }).waitFor();
await foto("04a-instrucciones-alumno");
comprobar(true, "al entrar, el alumno ve las instrucciones en una ventana");
await pagina.getByRole("button", { name: "Cerrar" }).click();
await pagina.getByRole("heading", { name: "Frutas de Ana" }).waitFor();
await foto("04-proyecto-alumno");
comprobar(true, "el alumno entra en su proyecto");
await pagina.getByRole("button", { name: "Salir" }).click();

// 5. Otra alumna crea su propio proyecto con el código del grupo.
const fNuevo = pagina.locator("#f-alta");
await fNuevo.getByLabel("Código del grupo").fill(codigo.toLowerCase());
await fNuevo.getByLabel("Nombre del proyecto").fill("Sonidos de Lucía");
await fNuevo.getByLabel("¿Qué quieres reconocer?").selectOption("audio");
await fNuevo.getByLabel("Contraseña del proyecto").fill("guitarra");
await foto("05-inicio-alumnado");
await fNuevo.getByRole("button", { name: "Crear proyecto" }).click();
await pagina.getByRole("heading", { name: "Sonidos de Lucía" }).waitFor();
comprobar(true, "una alumna crea su proyecto con el código del grupo");

// 6. Cambio de idioma.
await pagina.locator("#selector-idioma").selectOption("en");
await pagina.getByText("Create the classes and add examples of each one.").waitFor();
await foto("06-ingles");
comprobar(true, "la interfaz cambia a inglés");
await pagina.locator("#selector-idioma").selectOption("es");
await pagina.getByRole("button", { name: "Salir" }).click();

// Datos de ejemplo en disco (el editor de clases llega en la fase 2).
const poner = (id, ruta, bytes) => {
  const f = `${datos}/proyectos/${id}/datos/${ruta}`;
  mkdirSync(f.slice(0, f.lastIndexOf("/")), { recursive: true });
  writeFileSync(f, Buffer.alloc(bytes));
};
for (let i = 0; i < 24; i++) poner(1, `fresa/${i}.jpg`, 35_000);
for (let i = 0; i < 18; i++) poner(1, `platano/${i}.jpg`, 41_000);
for (let i = 0; i < 9; i++) poner(2, `guitarra/${i}.wav`, 88_000);

// 7. La docente ve los dos proyectos en su grupo.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("ana");
await pagina.getByLabel("Contraseña").fill("clave-ana");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("button", { name: /1º ESO A/ }).click();
await pagina.getByRole("cell", { name: "Sonidos de Lucía" }).waitFor();
comprobar(await pagina.getByRole("cell", { name: "Alumnado" }).count() === 1, "la docente ve el proyecto creado por la alumna");
await foto("07-docente-dos-proyectos");
comprobar(await pagina.getByRole("cell", { name: /42 imágenes/ }).count() === 1, "la lista muestra los recursos de cada proyecto");

// 8. La docente edita las instrucciones desde su lista.
await pagina.getByRole("row", { name: /Frutas de Ana/ }).getByRole("button", { name: "Instrucciones" }).click();
await pagina.getByRole("button", { name: "Editar" }).click();
await pagina.locator("#dialogo textarea").fill("## Reto actualizado\n\nAñade también **naranjas**.");
await pagina.getByRole("button", { name: "Guardar" }).click();
await pagina.getByText("Instrucciones guardadas.").waitFor();
comprobar(true, "la docente edita las instrucciones desde su lista de proyectos");

// 9. Panel de la docente.
await pagina.getByRole("link", { name: "Panel" }).click();
await pagina.getByRole("heading", { name: "Panel de seguimiento" }).waitFor();
await pagina.getByRole("heading", { name: "Proyectos que más ocupan" }).waitFor();
await foto("08-panel-docente");
comprobar(await pagina.locator(".tile").count() === 4, "panel de la docente con sus indicadores");
await pagina.getByRole("button", { name: "Salir" }).click();

// 10. El administrador ve los recursos por docente y su panel.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("admin");
await pagina.getByLabel("Contraseña").fill("clave-admin");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("link", { name: "Administración" }).click();
await pagina.getByRole("button", { name: "Ver proyectos" }).click();
await pagina.locator("tr.fila-detalle").getByRole("cell", { name: "Sonidos de Lucía", exact: true }).waitFor();
await foto("09-admin-recursos");
comprobar(true, "el administrador ve recursos y espacio por docente y por proyecto");
await pagina.getByRole("link", { name: "Panel" }).click();
await pagina.getByRole("heading", { name: "Disco del servidor" }).or(pagina.getByText("Disco del servidor")).first().waitFor();
await foto("10-panel-admin");
comprobar(await pagina.locator(".tile").count() === 6, "panel del administrador con disco y accesos fallidos");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
