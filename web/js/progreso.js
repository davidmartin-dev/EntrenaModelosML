// Ventana de progreso para las operaciones largas (importar y exportar .zip): subida, trabajo
// en el servidor y descarga. El servidor informa de su parte en /api/operaciones/{op}.
import { api } from "./api.js";
import { t } from "./i18n.js";
import { esc, html, tamano } from "./ui.js";

const SONDEO = 400; // ms entre dos consultas del progreso del servidor

// Identificador aleatorio de la operación (crypto.randomUUID solo existe con HTTPS).
export function nuevaOperacion() {
  return [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Abre una ventana modal con una barra. paso(texto, fraccion) la actualiza; con fraccion null la
// barra queda indeterminada (se mueve sin porcentaje). La ventana no se cierra con Escape.
export function ventanaProgreso(titulo) {
  const d = document.createElement("dialog");
  d.className = "dialogo progreso-operacion";
  d.setAttribute("aria-busy", "true");
  d.append(html(`<h2>${esc(titulo)}</h2>
    <progress max="1"></progress>
    <p class="estado-progreso" aria-live="polite"></p>
    <p class="ayuda">${esc(t("progreso.no_cierres"))}</p>`));
  document.body.append(d);
  d.addEventListener("cancel", (e) => e.preventDefault());
  const barra = d.querySelector("progress");
  const texto = d.querySelector(".estado-progreso");
  d.showModal();
  return {
    paso(mensaje, fraccion = null) {
      texto.textContent = mensaje;
      if (fraccion == null) barra.removeAttribute("value");
      else barra.value = Math.max(0, Math.min(1, fraccion));
    },
    cerrar() { d.close(); d.remove(); },
  };
}

// Consulta el progreso del servidor hasta que se llama a la función devuelta.
export function seguirServidor(op, ventana, textos) {
  let activo = true;
  const vuelta = async () => {
    if (!activo) return;
    try {
      const p = await api.get(`/api/operaciones/${op}`);
      if (activo && p.total) ventana.paso(t(textos[p.fase] ?? textos.procesando, { hechos: p.hechos, total: p.total }), p.hechos / p.total);
    } catch { /* aún no ha empezado o ya ha terminado */ }
    if (activo) setTimeout(vuelta, SONDEO);
  };
  setTimeout(vuelta, SONDEO);
  return () => { activo = false; };
}

const pct = (x) => Math.round(x * 100);

// Sube un formulario con un .zip mostrando el progreso de la subida y del proceso en el servidor.
export async function subirConProgreso(ruta, formulario, titulo) {
  const op = nuevaOperacion();
  formulario.append("op", op);
  const v = ventanaProgreso(titulo);
  v.paso(t("progreso.subiendo", { pct: 0 }), 0);
  let parar = null;
  try {
    return await api.archivos(ruta, formulario, (x) => {
      if (x < 1) { v.paso(t("progreso.subiendo", { pct: pct(x) }), x); return; }
      if (!parar) {
        v.paso(t("progreso.procesando_espera"), null);
        parar = seguirServidor(op, v, { procesando: "progreso.procesando" });
      }
    });
  } finally {
    parar?.();
    v.cerrar();
  }
}

// Descarga una exportación: progreso de la preparación en el servidor y luego de la descarga.
// `fases` traduce las fases que informa el servidor a claves de texto. Devuelve { blob, nombre, cabeceras }.
export async function descargarConProgreso(ruta, titulo, fases = null, espera = "progreso.preparando_espera") {
  const op = nuevaOperacion();
  const v = ventanaProgreso(titulo);
  v.paso(t(espera), null);
  const parar = seguirServidor(op, v, fases ?? { comprimiendo: "progreso.comprimiendo", procesando: "progreso.comprimiendo" });
  try {
    let r;
    try {
      r = await fetch(`${ruta}${ruta.includes("?") ? "&" : "?"}op=${op}`, { credentials: "same-origin" });
    } finally { parar(); }
    if (!r.ok) {
      // El servidor explica el error en JSON ({detail: {error, ...}}) si puede.
      const detalle = (await r.json().catch(() => ({})))?.detail;
      if (detalle && typeof detalle === "object" && detalle.error) throw { clave: detalle.error, datos: detalle };
      throw { clave: "error.exportacion" };
    }
    const total = Number(r.headers.get("content-length")) || 0;
    const nombre = /filename="?([^";]+)"?/.exec(r.headers.get("content-disposition") ?? "")?.[1];
    const lector = r.body.getReader();
    const trozos = [];
    let recibidos = 0;
    for (;;) {
      const { done, value } = await lector.read();
      if (done) break;
      trozos.push(value);
      recibidos += value.length;
      v.paso(total ? t("progreso.descargando", { hechos: tamano(recibidos), total: tamano(total) }) : t("progreso.descargando_sin_total", { hechos: tamano(recibidos) }),
        total ? recibidos / total : null);
    }
    return { blob: new Blob(trozos, { type: r.headers.get("content-type") ?? "application/zip" }), nombre: nombre && decodeURIComponent(nombre),
      cabeceras: r.headers };
  } finally {
    v.cerrar();
  }
}
