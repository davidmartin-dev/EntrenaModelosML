// Vista del proyecto abierto por el alumnado. El editor de clases llega en la fase 2.
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { esc, fecha, html } from "../ui.js";

export function vistaProyecto() {
  const p = estado.sesion.proyecto;
  return html(`
    <div class="barra-titulo">
      <h1>${esc(p.nombre)}</h1>
      <span class="etiqueta">${esc(t("tipo." + p.tipo))}</span>
    </div>
    <p class="ayuda">${esc(t("proyecto.creado", { fecha: fecha(p.creado) }))}</p>
    <ol class="pasos">
      <li class="actual"><strong data-i18n="proyecto.paso_datos"></strong><span data-i18n="proyecto.paso_datos_ayuda"></span></li>
      <li><strong data-i18n="proyecto.paso_modelo"></strong><span data-i18n="proyecto.paso_modelo_ayuda"></span></li>
      <li><strong data-i18n="proyecto.paso_pruebas"></strong><span data-i18n="proyecto.paso_pruebas_ayuda"></span></li>
      <li><strong data-i18n="proyecto.paso_descargas"></strong><span data-i18n="proyecto.paso_descargas_ayuda"></span></li>
    </ol>
    <section class="tarjeta">
      <p class="vacio" data-i18n="proyecto.proximamente"></p>
    </section>`);
}
