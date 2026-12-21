// Vista del proyecto abierto por el alumnado: pasos del trabajo y editor de clases.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { verInstrucciones } from "../instrucciones.js";
import { avisoError, esc, html } from "../ui.js";
import { vistaEditor } from "./editor.js";

async function abrirInstrucciones(p) {
  const { texto } = await api.get("/api/proyecto/instrucciones");
  await verInstrucciones(p.nombre, texto);
}

export async function vistaProyecto() {
  const p = estado.sesion.proyecto;
  const v = html(`
    <ol class="pasos compactos">
      <li class="actual"><strong>${esc(t("proyecto.paso_datos"))}</strong><span>${esc(t("proyecto.paso_datos_ayuda"))}</span></li>
      <li><strong>${esc(t("proyecto.paso_modelo"))}</strong><span>${esc(t("proyecto.paso_modelo_ayuda"))}</span></li>
      <li><strong>${esc(t("proyecto.paso_pruebas"))}</strong><span>${esc(t("proyecto.paso_pruebas_ayuda"))}</span></li>
      <li><strong>${esc(t("proyecto.paso_descargas"))}</strong><span>${esc(t("proyecto.paso_descargas_ayuda"))}</span></li>
    </ol>`);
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
export async function vistaProyectoDocente(id) {
  const p = await api.get(`/api/proyectos/${id}`);
  return vistaEditor(p, { esDocente: true });
}
