// Vista del proyecto abierto por el alumnado: pasos del trabajo y editor de clases.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { dibujo } from "../iconos.js";
import { verInstrucciones } from "../instrucciones.js";
import { avisoError, esc, html } from "../ui.js";
import { vistaDescargas } from "./descargas.js";
import { vistaEditor } from "./editor.js";
import { vistaModelo } from "./modelo.js";
import { vistaPruebas } from "./pruebas.js";

async function abrirInstrucciones(p) {
  const { texto } = await api.get("/api/proyecto/instrucciones");
  await verInstrucciones(p.nombre, texto);
}

// Pasos del trabajo: datos, modelo, pruebas y descargas.
function pasos(raiz, actual) {
  const paso = (id, href) => {
    // «1. Datos»: el número va aparte para poder darle otro tamaño.
    const [, numero, titulo] = t(`proyecto.paso_${id}`).match(/^(\d+\.)?\s*(.*)$/);
    const contenido = `${dibujo(`pasos/${id === "modelo" ? "generar-modelo" : id}`, 32)}<span class="paso-texto">
      <strong>${numero ? `<span class="paso-numero">${esc(numero)}</span> ` : ""}${esc(titulo)}</strong><span>${esc(t(`proyecto.paso_${id}_ayuda`))}</span></span>`;
    if (!href) return `<li class="paso-${id} proximamente" title="${esc(t("proyecto.paso_proximamente"))}">${contenido}</li>`;
    return `<li class="paso-${id}${id === actual ? " actual" : ""}"><a href="${href}" ${id === actual ? 'aria-current="step"' : ""}>${contenido}</a></li>`;
  };
  document.getElementById("contenido").dataset.paso = actual;
  return html(`<nav aria-label="${esc(t("proyecto.pasos"))}"><ol class="pasos compactos enlazados">
      ${paso("datos", raiz)}${paso("modelo", `${raiz}/modelo`)}${paso("pruebas", `${raiz}/pruebas`)}${paso("descargas", `${raiz}/descargas`)}
    </ol></nav>`);
}

// Título del proyecto en los pasos que no son el editor (el editor lleva el suyo con sus botones).
function cabecera(p, esDocente) {
  return html(`<div class="barra-titulo"><div>
      ${esDocente ? `<a href="#/docente" class="volver">← ${esc(t("editor.volver_grupos"))}</a>` : ""}
      <h1>${esc(p.nombre)} <span class="etiqueta">${esc(t("tipo." + p.tipo))}</span></h1></div></div>`);
}

const SECCIONES = { modelo: vistaModelo, pruebas: vistaPruebas, descargas: vistaDescargas };

export async function vistaProyecto(seccion = "datos") {
  const p = estado.sesion.proyecto;
  const v = pasos("#/proyecto", seccion);
  if (SECCIONES[seccion]) {
    v.append(cabecera(p, false));
    v.append(await SECCIONES[seccion](p));
    return v;
  }
  v.append(await vistaEditor(p));
  if (p.tiene_instrucciones) {
    // La primera vez que se abre el proyecto en esta pestaña se muestran las instrucciones.
    const clave = `instrucciones-vistas-${p.id}`;
    if (!sessionStorage.getItem(clave)) {
      sessionStorage.setItem(clave, "1");
      setTimeout(() => abrirInstrucciones(p).catch(avisoError), 0);
    }
  }
  return v;
}

// Un docente o el administrador abre un proyecto de sus grupos (#/proyecto/<id>).
export async function vistaProyectoDocente(id, seccion = "datos") {
  const p = await api.get(`/api/proyectos/${id}`);
  const v = pasos(`#/proyecto/${id}`, seccion);
  if (SECCIONES[seccion]) {
    v.append(cabecera(p, true));
    v.append(await SECCIONES[seccion](p));
  } else {
    v.append(await vistaEditor(p, { esDocente: true }));
  }
  return v;
}
