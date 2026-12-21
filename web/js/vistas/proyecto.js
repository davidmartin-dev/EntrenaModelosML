// Vista del proyecto abierto por el alumnado: pasos del trabajo y editor de clases.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { verInstrucciones } from "../instrucciones.js";
import { avisoError, esc, html } from "../ui.js";
import { vistaEditor } from "./editor.js";
import { vistaModelo } from "./modelo.js";
import { vistaPruebas } from "./pruebas.js";

async function abrirInstrucciones(p) {
  const { texto } = await api.get("/api/proyecto/instrucciones");
  await verInstrucciones(p.nombre, texto);
}

// Pasos del trabajo. «Descargas» llega en una fase posterior.
function pasos(raiz, actual) {
  const paso = (id, href) => {
    const contenido = `<strong>${esc(t(`proyecto.paso_${id}`))}</strong><span>${esc(t(`proyecto.paso_${id}_ayuda`))}</span>`;
    if (!href) return `<li class="proximamente" title="${esc(t("proyecto.paso_proximamente"))}">${contenido}</li>`;
    return `<li class="${id === actual ? "actual" : ""}"><a href="${href}" ${id === actual ? 'aria-current="step"' : ""}>${contenido}</a></li>`;
  };
  return html(`<nav aria-label="${esc(t("proyecto.pasos"))}"><ol class="pasos compactos enlazados">
      ${paso("datos", raiz)}${paso("modelo", `${raiz}/modelo`)}${paso("pruebas", `${raiz}/pruebas`)}${paso("descargas")}
    </ol></nav>`);
}

// Título del proyecto en los pasos que no son el editor (el editor lleva el suyo con sus botones).
function cabecera(p, esDocente) {
  return html(`<div class="barra-titulo"><div>
      ${esDocente ? `<a href="#/docente" class="volver">← ${esc(t("editor.volver_grupos"))}</a>` : ""}
      <h1>${esc(p.nombre)} <span class="etiqueta">${esc(t("tipo." + p.tipo))}</span></h1></div></div>`);
}

export async function vistaProyecto(seccion = "datos") {
  const p = estado.sesion.proyecto;
  const v = pasos("#/proyecto", seccion);
  if (seccion === "modelo" || seccion === "pruebas") {
    v.append(cabecera(p, false));
    v.append(await (seccion === "modelo" ? vistaModelo(p) : vistaPruebas(p)));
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
  if (seccion === "modelo" || seccion === "pruebas") {
    v.append(cabecera(p, true));
    v.append(await (seccion === "modelo" ? vistaModelo(p) : vistaPruebas(p)));
  } else {
    v.append(await vistaEditor(p, { esDocente: true }));
  }
  return v;
}
