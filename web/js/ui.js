// Utilidades de interfaz: plantillas seguras, avisos, diálogos y formularios.
import { t, traducir } from "./i18n.js";

// Crea nodos a partir de HTML. Los valores que vienen del usuario se insertan
// siempre con esc() para evitar inyección de código.
export function html(texto) {
  const plantilla = document.createElement("template");
  plantilla.innerHTML = texto.trim();
  traducir(plantilla.content);
  return plantilla.content;
}

export function esc(valor) {
  return String(valor ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

export function aviso(texto, tipo = "info") {
  const caja = document.getElementById("avisos");
  const el = document.createElement("div");
  el.className = `aviso aviso-${tipo}`;
  el.textContent = texto;
  caja.append(el);
  setTimeout(() => el.remove(), 5000);
}

export function avisoError(e) {
  if (!e?.clave) console.error(e);   // fallo del propio programa, no de la API: que quede en la consola
  aviso(t(e.clave ?? "error.inesperado", e.datos ?? {}), "error");
}

// Diálogo de confirmación o con formulario. Devuelve los datos del formulario o null.
// Con ancho=true el diálogo es amplio (lectura); con cancelar=null solo muestra el botón de aceptar.
export function dialogo({ titulo, cuerpo = "", aceptar = "comun.aceptar", peligro = false, ancho = false, cancelar = "comun.cancelar" }) {
  const d = document.getElementById("dialogo");
  d.classList.toggle("ancho", ancho);
  const botonCancelar = d.querySelector("button[value=cancelar]");
  botonCancelar.hidden = cancelar === null;
  if (cancelar) botonCancelar.textContent = t(cancelar);
  document.getElementById("dialogo-titulo").textContent = titulo;
  const contenedor = document.getElementById("dialogo-cuerpo");
  contenedor.replaceChildren(typeof cuerpo === "string" ? html(cuerpo) : cuerpo);
  const boton = document.getElementById("dialogo-aceptar");
  boton.textContent = t(aceptar);
  boton.classList.toggle("peligro", peligro);
  // Cancelar no envía el formulario: así no exige rellenar los campos obligatorios e Intro acepta.
  botonCancelar.onclick = () => d.close("cancelar");
  // returnValue se conserva de una vez a otra: sin vaciarlo, Escape repetiría un «aceptar» anterior.
  d.returnValue = "";
  d.showModal();
  return new Promise((resolver) => {
    d.addEventListener("close", () => {
      if (d.returnValue !== "aceptar") return resolver(null);
      const campos = {};
      for (const el of contenedor.querySelectorAll("input, select, textarea")) campos[el.name] = el.value;
      resolver(campos);
    }, { once: true });
  });
}

export function datosFormulario(formulario) {
  return Object.fromEntries(new FormData(formulario).entries());
}

// Envía un formulario mostrando los errores y desactivando el botón mientras dura la petición.
export function alEnviar(formulario, accion) {
  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const boton = formulario.querySelector("button[type=submit]");
    if (boton) boton.disabled = true;
    try {
      await accion(datosFormulario(formulario));
    } catch (e) {
      avisoError(e);
    } finally {
      if (boton) boton.disabled = false;
    }
  });
}

export function fecha(iso) {
  return new Date(iso + "Z").toLocaleDateString(document.documentElement.lang, { day: "numeric", month: "short", year: "numeric" });
}

export function fechaHora(iso) {
  return new Date(iso + "Z").toLocaleString(document.documentElement.lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

// Tamaño legible: 1,2 MB
export function tamano(bytes) {
  const unidades = ["B", "KB", "MB", "GB", "TB"];
  let n = bytes, i = 0;
  while (n >= 1024 && i < unidades.length - 1) { n /= 1024; i++; }
  return `${n.toLocaleString(document.documentElement.lang, { maximumFractionDigits: i ? 1 : 0 })} ${unidades[i]}`;
}

// Línea de ayuda con los formatos que acepta un panel de subida: «Formatos admitidos: .jpg, .png… Máximo 20 MB por archivo.»
export function formatosAdmitidos(extensiones, maxArchivo, maxZip = null) {
  let texto = t("subida.formatos", { lista: extensiones.join(", "), max: tamano(maxArchivo) });
  if (maxZip) texto += " " + t("subida.formatos_zip", { max: tamano(maxZip) });
  return `<p class="ayuda formatos">${esc(texto)}</p>`;
}

// Qué guarda un proyecto o docente: «12 imágenes · 3 sonidos»
function recuentoRecursos(r) {
  const partes = [];
  if (r.textos) partes.push(t("recursos.textos_n", { n: r.textos }));
  if (r.imagenes) partes.push(t("recursos.imagenes_n", { n: r.imagenes }));
  if (r.audios) partes.push(t("recursos.audios_n", { n: r.audios }));
  if (r.numeros) partes.push(t("recursos.numeros_n", { n: r.numeros }));
  if (!partes.length) partes.push(t("recursos.ninguno"));
  return partes.join(" · ");
}

// Resumen de recursos en una línea: «12 imágenes · 3 sonidos · 1,2 MB»
export function resumenRecursos(r) {
  return r ? `${recuentoRecursos(r)} · ${tamano(r.bytes)}` : "";
}

// Celda de recursos en dos filas: el recuento y, debajo, el espacio. La unidad menor es el KB,
// y lo que no llega a 0,1 KB se redondea hacia arriba para no decir que no ocupa nada.
export function celdaRecursos(r) {
  if (!r) return "";
  const bytes = r.bytes ? Math.max(r.bytes, 103) : 0;
  const espacio = bytes >= 1024 ? tamano(bytes)
    : `${(bytes / 1024).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 1 })} KB`;
  return `<div>${esc(recuentoRecursos(r))}</div><div class="espacio">${esc(espacio)}</div>`;
}

// Duración aproximada y legible: «unos 40 s», «unos 3 min», «1 h 20 min».
export function duracion(segundos, { aproximada = true } = {}) {
  const s = Math.max(0, Math.round(segundos));
  let texto;
  if (s < 60) texto = t("tiempo.segundos", { n: Math.max(1, s) });
  else if (s < 3600) {
    const m = Math.floor(s / 60), r = s % 60;
    texto = aproximada || !r ? t("tiempo.minutos", { n: aproximada ? Math.round(s / 60) : m }) : t("tiempo.minutos_segundos", { m, s: r });
  } else {
    const h = Math.floor(s / 3600), m = Math.round((s % 3600) / 60);
    texto = t("tiempo.horas_minutos", { h, m });
  }
  return aproximada ? t("tiempo.aproximado", { tiempo: texto }) : texto;
}

// Hora local (HH:MM) de una fecha ISO del servidor (UTC sin zona).
export function hora(iso) {
  return new Date(iso + "Z").toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit" });
}
