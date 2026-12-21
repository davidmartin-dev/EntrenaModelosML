// Recorrido completo de la fase 1 en un navegador real (Playwright + Chrome).
// Uso: node recorrido.mjs http://127.0.0.1:8765 carpeta_capturas
// El servidor debe arrancar con una base de datos vacía.
import { chromium } from "playwright";

const [url, capturas = "capturas"] = process.argv.slice(2);
const navegador = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome" });
const contexto = await navegador.newContext({ locale: "es-ES", viewport: { width: 1200, height: 800 } });
const pagina = await contexto.newPage();
const errores = [];
pagina.on("pageerror", (e) => errores.push(e.message));
// Los 401 de la clave incorrecta son esperados.
pagina.on("console", (m) => m.type() === "error" && !m.text().includes("status of 401") && errores.push(m.text()));
const foto = (n) => pagina.screenshot({ path: `${capturas}/${n}.png`, fullPage: true });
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
await fProyecto.getByLabel("Contraseña del proyecto").fill("fresa");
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
await fEntrar.getByLabel("Contraseña").fill("fresa");
await fEntrar.getByRole("button", { name: "Entrar" }).click();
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

// 7. La docente ve los dos proyectos en su grupo.
await pagina.getByRole("link", { name: "Acceso para docentes" }).click();
await pagina.getByLabel("Usuario").fill("ana");
await pagina.getByLabel("Contraseña").fill("clave-ana");
await pagina.getByRole("button", { name: "Entrar" }).click();
await pagina.getByRole("button", { name: /1º ESO A/ }).click();
await pagina.getByRole("cell", { name: "Sonidos de Lucía" }).waitFor();
comprobar(await pagina.getByRole("cell", { name: "Alumnado" }).count() === 1, "la docente ve el proyecto creado por la alumna");
await foto("07-docente-dos-proyectos");

comprobar(errores.length === 0, `sin errores en la consola${errores.length ? ": " + errores.join(" | ") : ""}`);
await navegador.close();
