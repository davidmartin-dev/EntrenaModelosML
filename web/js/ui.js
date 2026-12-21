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
  aviso(t(e.clave ?? "error.inesperado", e.datos ?? {}), "error");
}

// Diálogo de confirmación o con formulario. Devuelve los datos del formulario o null.
export function dialogo({ titulo, cuerpo = "", aceptar = "comun.aceptar", peligro = false }) {
  const d = document.getElementById("dialogo");
  document.getElementById("dialogo-titulo").textContent = titulo;
  const contenedor = document.getElementById("dialogo-cuerpo");
  contenedor.replaceChildren(typeof cuerpo === "string" ? html(cuerpo) : cuerpo);
  const boton = document.getElementById("dialogo-aceptar");
  boton.textContent = t(aceptar);
  boton.classList.toggle("peligro", peligro);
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
