// Punto de entrada: carga el idioma, comprueba la sesión y muestra la vista.
import { api } from "./api.js";
import { icono } from "./iconos.js";
import { olvidarPreferencias } from "./listado.js";
import { cargarIdioma, definirIdiomas, t } from "./i18n.js";
import { BASES, COLORES, aplicar, elegir } from "./preferencias.js";
import { markdown } from "./markdown.js";
import { avisoError, dialogo } from "./ui.js";
import { vistaInicio, vistaInstalacion, vistaAccesoDocente } from "./vistas/inicio.js";
import { vistaDocente } from "./vistas/docente.js";
import { vistaAdmin } from "./vistas/admin.js";
import { vistaProyecto, vistaProyectoDocente } from "./vistas/proyecto.js";
import { vistaPanel } from "./vistas/panel.js";
import { vistaCentro } from "./vistas/centro.js";

export const estado = { servidor: null, sesion: { tipo: null }, preferencias: {} };

export async function recargarSesion() {
  estado.sesion = await api.get("/api/sesion");
}

export async function salir() {
  olvidarPreferencias(); // también antes de la petición, por si se recarga la página sin esperar la respuesta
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
    if (s.usuario.rol === "director") enlaces.push(["#/centro", "menu.mi_centro"]);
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
    b.type = "button";
    b.className = "boton-icono";
    b.title = t("menu.salir");
    b.setAttribute("aria-label", b.title);
    b.innerHTML = icono("salir");
    b.addEventListener("click", () => salir().catch(avisoError));
    nav.append(b);
  }
}

// Selectores del pie: idioma, tema (sistema/claro/oscuro) y colores (monocromo/color).
function pintarAjustesPie(p) {
  const opciones = (sel, valores, valor, texto) => {
    sel.replaceChildren(...valores.map(([v, n]) => new Option(n, v, false, v === valor)));
  };
  const selector = document.getElementById("selector-idioma");
  opciones(selector, estado.servidor.idiomas.map((i) => [i.codigo, i.nombre]), estado.preferencias.idioma);
  // Idioma traducido automáticamente y sin revisar: el título emergente lo avisa.
  const elegido = estado.servidor.idiomas.find((i) => i.codigo === estado.preferencias.idioma);
  selector.title = elegido && !elegido.revisado ? t("pie.aviso_traduccion") : "";
  opciones(document.getElementById("selector-base"), BASES.map((b) => [b, t("estilo.base_" + b)]), estado.preferencias.estilo_base);
  opciones(document.getElementById("selector-color"), COLORES.map((c) => [c, t("estilo.color_" + c)]), estado.preferencias.estilo_color);
}

// Idioma y estilo efectivos para la sesión actual (ver preferencias.js).
export async function aplicarPreferencias() {
  estado.preferencias = await aplicar(estado.servidor, estado.sesion);
  pintarAjustesPie(estado.preferencias);
}

// Páginas del pie en Markdown: /locales/paginas/<pagina>.<idioma>.md (si falta, la de castellano).
async function abrirPagina(pagina) {
  const leer = async (i) => {
    const r = await fetch(`/locales/paginas/${pagina}.${i}.md`);
    return r.ok ? r.text() : null;
  };
  try {
    const fuente = (await leer(document.documentElement.lang)) ?? (await leer("es")) ?? "";
    const cuerpo = document.createElement("div");
    cuerpo.className = "markdown";
    cuerpo.innerHTML = markdown(fuente);  // markdown() escapa el texto antes de dar formato
    const idioma = estado.servidor?.idiomas?.find((i) => i.codigo === document.documentElement.lang);
    if (document.documentElement.lang !== "es" && !idioma?.revisado) {
      const aviso = document.createElement("p");
      aviso.className = "aviso-traduccion";
      aviso.textContent = t("pie.aviso_traduccion");
      cuerpo.append(aviso);
    }
    await dialogo({ titulo: t("pie." + pagina), cuerpo, ancho: true, aceptar: "comun.cerrar", cancelar: null });
  } catch (e) { avisoError(e); }
}

export async function mostrar() {
  const main = document.getElementById("contenido");
  await aplicarPreferencias().catch(() => {});
  delete main.dataset.paso;  // la vista de un proyecto lo vuelve a poner (color del paso actual)
  const ruta = location.hash || "#/";
  const s = estado.sesion;
  let vista;
  if (!estado.servidor.instalado) vista = vistaInstalacion;
  else if (s.tipo === "usuario" && ruta === "#/admin" && s.usuario.rol === "admin") vista = vistaAdmin;
  else if (s.tipo === "usuario" && ruta === "#/centro" && s.usuario.rol === "director") vista = () => vistaCentro(s.usuario.centro_id);
  else if (s.tipo === "usuario" && /^#\/centro\/\d+$/.test(ruta) && s.usuario.rol === "admin") vista = () => vistaCentro(Number(ruta.split("/")[2]));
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
    document.getElementById("version").textContent = `v${estado.servidor.version}`;
    definirIdiomas(estado.servidor.idiomas.map((i) => i.codigo));
    await recargarSesion();
    await aplicarPreferencias();
  } catch (e) {
    await cargarIdioma("es").catch(() => {});
    document.getElementById("contenido").textContent = t("error.sin_conexion");
    return;
  }
  const cambiar = (id, nombre) => document.getElementById(id).addEventListener("change", (ev) => {
    elegir(nombre, ev.target.value);
    mostrar();
  });
  cambiar("selector-idioma", "idioma");
  cambiar("selector-base", "estilo_base");
  cambiar("selector-color", "estilo_color");
  for (const b of document.querySelectorAll("[data-pagina]")) b.addEventListener("click", () => abrirPagina(b.dataset.pagina));
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => aplicarPreferencias());
  window.addEventListener("hashchange", mostrar);
  mostrar();
}

iniciar();
