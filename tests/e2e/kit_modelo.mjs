// Kit de Arduino con el modelo: instalar los dos .zip, entrenar, ver la ficha, descargar el programa, ejecutarlo en la
// placa simulada (se compila con g++) unida a lector.html y subir a Pruebas el CSV que sale. Hacen falta g++ y unzip.
// Servidor vacío con trabajadores en el puerto 8060. Uso: SALIDA=capturas node kit_modelo.mjs numeros_kit_arduino.zip kit_arduino.zip
import { chromium } from "playwright";
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, readFileSync, rmSync } from "node:fs";
const url = "http://127.0.0.1:8060";
const salida = process.env.SALIDA ?? "/tmp";
const simulada = process.env.PLACA ?? new URL("../placa_r4", import.meta.url).pathname;
const [, , zipModulo, zipExportador] = process.argv;
const b = await chromium.launch();
const ctx = await b.newContext({ locale: "es-ES", viewport: { width: 1200, height: 950 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.on("pageerror", (e) => console.log("PAGEERROR", e.message, e.stack));
p.on("console", (m) => m.type() === "error" && console.log("CONSOLE", m.text()));
const H = { "X-EntrenaModelosML": "1" };
const api = async (m, r, data) => { const x = await ctx.request.fetch(url + r, { method: m, headers: H, ...data }); return x.status() === 204 ? null : x.json(); };
const zip = (ruta) => ({ multipart: { archivo: { name: ruta.split("/").pop(), mimeType: "application/zip", buffer: readFileSync(ruta) }, reemplazar: "false" } });
await api("POST", "/api/instalacion/admin", { data: { usuario: "admin", clave: "clave-admin" } });
for (const z of [zipModulo, zipExportador]) await api("POST", "/api/admin/paquetes", zip(z));
for (let i = 0; i < 40; i++) {
  const m = (await api("GET", "/api/admin/modulos")).modulos.find((x) => x.id === "numeros_kit_arduino");
  if (m?.habilitado) { console.log("módulo:", m.prueba); break; }
  await p.waitForTimeout(500);
}
await api("POST", "/api/admin/docentes", { data: { usuario: "ana", clave: "clave-ana-1", nombre: "Ana" } });
await api("DELETE", "/api/sesion");
await api("POST", "/api/sesion/usuario", { data: { usuario: "ana", clave: "clave-ana-1" } });
const g = await api("POST", "/api/grupos", { data: { nombre: "G" } });
const pr = await api("POST", `/api/grupos/${g.id}/proyectos`, { data: { nombre: "Cubo", clave: "numeros1", tipo: "numeros" } });
// Filas como las que da la placa simulada: cuánto se agita (0 a 13,7) y cuánta luz hay.
const filas = ["clase," + ["x", "y", "z"].flatMap((e) => ["media", "var", "min", "max"].map((r) => `eje_${e}_${r}`)).join(",") + ",eje_total_media,eje_total_var,brillo_media,brillo_var"];
["quieto", "girar", "agitar"].forEach((c, k) => {
  for (let i = 0; i < 24; i++) {
    const f = [0, 5.5, 11][k] + (i % 9) * 0.31, luz = (i * 137) % 1000;
    filas.push([c, 0, f.toFixed(2), (-f).toFixed(2), f.toFixed(2), 0, 0, 0, 0, 9.81, 0, 9.81, 9.81, Math.hypot(9.81, f).toFixed(2), 0, luz, i % 5].join(","));
  }
});
await api("POST", `/api/proyectos/${pr.id}/importar`, { multipart: { archivo: { name: "m.csv", mimeType: "text/csv", buffer: Buffer.from(filas.join("\n")) } } });
const t = await api("POST", `/api/proyectos/${pr.id}/entrenar`, { data: { modulo_id: "numeros_kit_arduino", parametros: { modelo: "bosque" } } });
for (let i = 0; i < 40; i++) {
  const e = await api("GET", `/api/trabajos/${t.id}`);
  if (["terminado", "fallido"].includes(e.estado)) { console.log("bosque:", e.estado, e.mensaje ?? ""); break; }
  await p.waitForTimeout(500);
}
await api("DELETE", "/api/sesion");
await p.goto(url);
await p.locator("#f-entrar [name=nombre]").fill("Cubo");
await p.locator("#f-entrar [name=clave]").fill("numeros1");
await p.locator("#f-entrar [type=submit]").click();
await p.getByText("2. Generar modelo").click();
await p.locator("tr", { hasText: "Modelo 1" }).locator("[data-accion=ficha]").first().click();
await p.locator("dialog[open] .ficha-modelo").waitFor();
console.log((await p.locator("dialog[open]").innerText()).match(/Cabe en[^\n]*/)?.[0]);
await p.screenshot({ path: `${salida}/kit-ficha.png` });
await p.reload();
await p.getByText("4. Descargas").click();
const tarjeta = p.locator("[data-destino=kit_arduino]");
await tarjeta.scrollIntoViewIfNeeded();
await p.screenshot({ path: `${salida}/kit-descargas.png` });
const bajar = async (pagina, boton) => {
  const [d] = await Promise.all([pagina.waitForEvent("download"), boton.click()]);
  await d.saveAs(`${salida}/${d.suggestedFilename()}`);
  console.log("→", d.suggestedFilename());
  return `${salida}/${d.suggestedFilename()}`;
};
const programa = await bajar(p, tarjeta.locator("[data-accion=descargar]"));

const dir = `${salida}/kit-modelo`;
rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });
execFileSync("unzip", ["-q", programa, "-d", dir]);
execFileSync("g++", ["-std=gnu++17", "-O1", "-w", `-I${simulada}`, `-I${dir}/kit_cubo`, `-DPROGRAMA="${dir}/kit_cubo/kit_cubo.ino"`, `${simulada}/main.cpp`, "-o", `${dir}/placa`]);
const c = await ctx.newPage();
await c.goto(`file://${dir}/conexiones.html`);
await c.screenshot({ path: `${salida}/kit-modelo-conexiones.png`, fullPage: true });
await c.close();
const l = await ctx.newPage();
l.on("pageerror", (e) => console.log("PAGEERROR", e.message));
let placa;
await l.exposeFunction("aPlaca", (x) => placa?.stdin.write(x));
await l.exposeFunction("abrir", () => {
  placa = spawn(`${dir}/placa`, [], { env: { ...process.env, REAL: "1", VARIA: "1", FLASH: `${dir}/flash` } });
  placa.stdout.on("data", (d) => l.evaluate((x) => recibir(x), d.toString()).catch(() => {}));
  placa.on("exit", () => l.evaluate(() => cortar()).catch(() => {}));
});
await l.addInitScript(() => {
  Object.defineProperty(navigator, "serial", { value: { requestPort: async () => {
    let control;
    const readable = new ReadableStream({ start(x) { control = x; } });
    const writable = new WritableStream({ write: (x) => aPlaca(new TextDecoder().decode(x)) });
    window.recibir = (x) => control.enqueue(new TextEncoder().encode(x));
    window.cortar = () => control.close();
    return { readable, writable, open: () => abrir(), close: async () => {} };
  } } });
});
await l.goto(`file://${dir}/lector.html`);
await l.locator("#conectar").click();
await l.locator("#modelo").waitFor();
await l.locator("#medida").selectOption("eje_x_var");
await l.waitForTimeout(14000);
console.log("reconoce:", await l.locator("#reconocida").innerText(), "|", (await l.locator("#reparto").innerText()).replace(/\s+/g, " "), "|", await l.locator("#estado").innerText());
console.log("grabar y borrar, ocultos:", !(await l.locator("#grabar").isVisible()) && !(await l.locator("#limpiar").isVisible()), "| avisos:", await l.locator("#aviso").isVisible());
await l.screenshot({ path: `${salida}/kit-modelo-lector.png`, fullPage: true });
const csv = await bajar(l, l.locator("#guardar"));
await l.setViewportSize({ width: 390, height: 800 });
console.log("el lector cabe en el móvil:", await l.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
placa.kill();

await p.reload();
await p.getByText("3. Pruebas").click();
await p.locator("#p-archivos").setInputFiles(csv);
await p.locator(".resumen-aciertos").waitFor();
console.log("la plataforma y la placa coinciden:", (await p.locator(".resumen-aciertos .fila-total").innerText()).replace(/\s+/g, " "));
await b.close();
