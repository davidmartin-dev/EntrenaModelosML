// Vista del proyecto abierto por el alumnado. El editor de clases llega en la fase 2.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { verInstrucciones } from "../instrucciones.js";
import { avisoError, esc, fecha, html } from "../ui.js";

async function abrirInstrucciones(p) {
  const { texto } = await api.get("/api/proyecto/instrucciones");
  await verInstrucciones(p.nombre, texto);
}

export function vistaProyecto() {
  const p = estado.sesion.proyecto;
  const v = html(`
    <div class="barra-titulo">
      <h1>${esc(p.nombre)}</h1>
      <div class="botonera">
        ${p.tiene_instrucciones ? `<button class="secundario" id="b-instrucciones">${esc(t("instrucciones.ver"))}</button>` : ""}
        <span class="etiqueta">${esc(t("tipo." + p.tipo))}</span>
      </div>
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
  if (p.tiene_instrucciones) {
    v.querySelector("#b-instrucciones").addEventListener("click", () => abrirInstrucciones(p).catch(avisoError));
    // La primera vez que se abre el proyecto en esta pestaña se muestran las instrucciones.
    const clave = `instrucciones-vistas-${p.id}`;
    if (!sessionStorage.getItem(clave)) {
      sessionStorage.setItem(clave, "1");
      setTimeout(() => abrirInstrucciones(p).catch(avisoError), 0);
    }
  }
  return v;
}
