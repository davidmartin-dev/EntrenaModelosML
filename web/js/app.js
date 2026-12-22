// Punto de entrada: carga el idioma, comprueba la sesión y muestra la vista.
import { api } from "./api.js";
import { olvidarPreferencias } from "./listado.js";
import { cargarIdioma, t } from "./i18n.js";
import { avisoError } from "./ui.js";
import { vistaInicio, vistaInstalacion, vistaAccesoDocente } from "./vistas/inicio.js";
import { vistaDocente } from "./vistas/docente.js";
import { vistaAdmin } from "./vistas/admin.js";
import { vistaProyecto, vistaProyectoDocente } from "./vistas/proyecto.js";
import { vistaPanel } from "./vistas/panel.js";

export const estado = { servidor: null, sesion: { tipo: null } };

export async function recargarSesion() {
  estado.sesion = await api.get("/api/sesion");
}

export async function salir() {
  await api.delete("/api/sesion");
  olvidarPreferencias();
  estado.sesion = { tipo: null };
  location.hash = "#/";
  mostrar();
}

function menu() {
  const nav = document.getElementById("menu");
  nav.replaceChildren();
  const s = estado.sesion;
  const enlaces = [];
  if (s.tipo === "usuario") {
    enlaces.push(["#/panel", "menu.panel"]);
    enlaces.push(["#/docente", "menu.mis_grupos"]);
    if (s.usuario.rol === "admin") enlaces.push(["#/admin", "menu.administracion"]);
  } else if (s.tipo === "proyecto") {
    enlaces.push(["#/proyecto", "menu.mi_proyecto"]);
  }
  for (const [ruta, clave] of enlaces) {
    const a = document.createElement("a");
    a.href = ruta;
    a.textContent = t(clave);
    if (location.hash === ruta) a.setAttribute("aria-current", "page");
    nav.append(a);
  }
  if (s.tipo) {
    const b = document.createElement("button");
    b.className = "enlace";
    b.textContent = t("menu.salir");
    b.addEventListener("click", () => salir().catch(avisoError));
    nav.append(b);
  }
}

export async function mostrar() {
  const main = document.getElementById("contenido");
  const ruta = location.hash || "#/";
  const s = estado.sesion;
  let vista;
  if (!estado.servidor.instalado) vista = vistaInstalacion;
  else if (s.tipo === "usuario" && ruta === "#/admin" && s.usuario.rol === "admin") vista = vistaAdmin;
  else if (s.tipo === "usuario" && ruta === "#/panel") vista = vistaPanel;
  else if (s.tipo === "usuario" && /^#\/proyecto\/\d+(\/(modelo|pruebas|descargas))?$/.test(ruta)) {
    const [, , id, seccion] = ruta.split("/");
    vista = () => vistaProyectoDocente(Number(id), seccion ?? "datos");
  }
  else if (s.tipo === "usuario") vista = vistaDocente;
  else if (s.tipo === "proyecto") vista = () => vistaProyecto({ "#/proyecto/modelo": "modelo", "#/proyecto/pruebas": "pruebas", "#/proyecto/descargas": "descargas" }[ruta] ?? "datos");
  else if (ruta === "#/docentes") vista = vistaAccesoDocente;
  else vista = vistaInicio;
  menu();
  try {
    main.replaceChildren(await vista());
  } catch (e) {
    avisoError(e);
    if (ruta !== "#/") location.hash = "#/";
    return;
  }
  main.focus({ preventScroll: true });
}

async function iniciar() {
  try {
    estado.servidor = await api.get("/api/estado");
    await cargarIdioma(localStorage.getItem("idioma") || estado.servidor.idioma);
    await recargarSesion();
  } catch (e) {
    await cargarIdioma("es").catch(() => {});
    document.getElementById("contenido").textContent = t("error.sin_conexion");
    return;
  }
  const selector = document.getElementById("selector-idioma");
  selector.value = document.documentElement.lang;
  selector.addEventListener("change", async () => {
    await cargarIdioma(selector.value);
    mostrar();
  });
  window.addEventListener("hashchange", mostrar);
  mostrar();
}

iniciar();
