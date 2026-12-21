// Vista del docente: sus grupos (clases) y los proyectos de cada grupo.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { campoInstrucciones, instruccionesDocente } from "../instrucciones.js";
import { alEnviar, aviso, avisoError, dialogo, esc, fecha, fechaHora, html, resumenRecursos } from "../ui.js";
import { OPCIONES_TIPO } from "./inicio.js";

let grupoSeleccionado = null;

export async function vistaDocente() {
  const u = estado.sesion.usuario;
  const v = html(`
    <div class="barra-titulo">
      <h1>${esc(t("docente.titulo", { nombre: u.nombre || u.usuario }))}</h1>
      <button class="secundario" id="b-clave" data-i18n="docente.cambiar_mi_clave"></button>
    </div>
    <div class="panel-lateral">
      <aside class="tarjeta">
        <h2 data-i18n="docente.grupos"></h2>
        <ul id="lista-grupos" class="lista-seleccion"></ul>
        <form id="f-grupo" class="formulario en-linea">
          <label class="oculto-visual" for="nuevo-grupo" data-i18n="docente.nombre_grupo"></label>
          <input id="nuevo-grupo" name="nombre" required maxlength="120" data-i18n-placeholder="docente.nuevo_grupo_ejemplo">
          <button type="submit" data-i18n="comun.anadir"></button>
        </form>
      </aside>
      <section class="tarjeta" id="detalle-grupo">
        <p class="vacio" data-i18n="docente.elige_grupo"></p>
      </section>
    </div>`);
  const lista = v.querySelector("#lista-grupos");
  const detalle = v.querySelector("#detalle-grupo");
  const campoGrupo = v.querySelector("#nuevo-grupo");

  async function pintarGrupos() {
    const grupos = await api.get("/api/grupos");
    lista.replaceChildren();
    if (!grupos.length) lista.append(html(`<li class="vacio">${esc(t("docente.sin_grupos"))}</li>`));
    for (const g of grupos) {
      const li = html(`<li><button class="${g.id === grupoSeleccionado ? "seleccionado" : ""}">
        <span>${esc(g.nombre)}</span><span class="contador">${g.num_proyectos}</span></button></li>`);
      li.querySelector("button").addEventListener("click", () => {
        grupoSeleccionado = g.id;
        pintarGrupos();
        pintarDetalle(g).catch(avisoError);
      });
      lista.append(li);
      if (g.id === grupoSeleccionado && !detalle.dataset.grupo) pintarDetalle(g).catch(avisoError);
    }
  }

  async function pintarDetalle(g) {
    detalle.dataset.grupo = g.id;
    const proyectos = await api.get(`/api/grupos/${g.id}/proyectos`);
    const filas = proyectos.map((p) => `
      <tr data-id="${p.id}" class="${p.archivado ? "archivado" : ""}">
        <td><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a></td>
        <td>${esc(t("tipo." + p.tipo))}</td>
        <td>${esc(t("origen." + p.creado_por))}</td>
        <td>${esc(fecha(p.creado))}</td>
        <td>${esc(p.ultimo_acceso ? fechaHora(p.ultimo_acceso) : t("panel.nunca"))}</td>
        <td class="recursos">${esc(resumenRecursos(p.recursos))}</td>
        <td class="acciones">
          <button class="enlace" data-accion="instrucciones">${esc(t(p.tiene_instrucciones ? "instrucciones.ver" : "instrucciones.anadir"))}</button>
          <button class="enlace" data-accion="clave">${esc(t("docente.cambiar_clave"))}</button>
          <button class="enlace" data-accion="cuota">${esc(t("docente.cuota"))}</button>
          <button class="enlace" data-accion="archivar">${esc(t(p.archivado ? "docente.restaurar" : "docente.archivar"))}</button>
          ${p.archivado ? `<button class="enlace peligro" data-accion="borrar">${esc(t("comun.borrar"))}</button>` : ""}
        </td>
      </tr>`).join("");
    const contenido = html(`
      <div class="barra-titulo">
        <h2>${esc(g.nombre)}</h2>
        <div class="codigo-grupo">
          <span>${esc(t("docente.codigo"))}</span> <strong class="codigo">${esc(g.codigo)}</strong>
          <button class="enlace" id="b-codigo">${esc(t("docente.nuevo_codigo"))}</button>
        </div>
      </div>
      <p class="ayuda">${esc(t("docente.explicacion_codigo"))}</p>
      ${proyectos.length ? `
      <div class="tabla-desplazable"><table class="tabla">
        <thead><tr>
          <th>${esc(t("campo.nombre_proyecto"))}</th><th>${esc(t("campo.tipo"))}</th>
          <th>${esc(t("docente.creado_por"))}</th><th>${esc(t("docente.fecha"))}</th>
          <th>${esc(t("panel.ultimo_acceso"))}</th><th>${esc(t("recursos.titulo"))}</th><th></th>
        </tr></thead>
        <tbody>${filas}</tbody>
      </table></div>` : `<p class="vacio">${esc(t("docente.sin_proyectos"))}</p>`}
      <h3 data-i18n="docente.nuevo_proyecto"></h3>
      <form id="f-proyecto" class="formulario rejilla-campos">
        <label><span data-i18n="campo.nombre_proyecto"></span><input name="nombre" required minlength="2" maxlength="80"></label>
        <label><span data-i18n="campo.tipo"></span><select name="tipo">${OPCIONES_TIPO}</select></label>
        <label><span data-i18n="campo.clave_proyecto"></span><input name="clave" required minlength="4" autocomplete="off"></label>
        <div class="ancho-completo" id="hueco-instrucciones">
          <span class="etiqueta-campo" data-i18n="instrucciones.campo"></span>
        </div>
        <button type="submit" data-i18n="comun.crear"></button>
      </form>
      <details class="importar-proyecto">
        <summary>${esc(t("docente.importar_proyecto"))}</summary>
        <p class="ayuda">${esc(t("docente.importar_ayuda"))}</p>
        <form id="f-importar" class="formulario rejilla-campos">
          <label><span>${esc(t("docente.archivo_zip"))}</span><input type="file" name="archivo" accept=".zip,application/zip" required></label>
          <label><span>${esc(t("campo.nombre_proyecto"))}</span><input name="nombre" required minlength="2" maxlength="80"></label>
          <label><span>${esc(t("campo.tipo"))}</span><select name="tipo"><option value="">${esc(t("docente.tipo_del_zip"))}</option>${OPCIONES_TIPO}</select></label>
          <label><span>${esc(t("campo.clave_proyecto"))}</span><input name="clave" required minlength="4" autocomplete="off"></label>
          <button type="submit">${esc(t("docente.importar"))}</button>
        </form>
      </details>
      <p class="pie-detalle"><button class="enlace peligro" id="b-borrar-grupo" data-i18n="docente.borrar_grupo"></button></p>`);
    contenido.querySelector("#b-codigo").addEventListener("click", async () => {
      const g2 = await api.patch(`/api/grupos/${g.id}`, { nuevo_codigo: true }).catch(avisoError);
      if (g2) pintarDetalle(g2).catch(avisoError);
    });
    contenido.querySelector("#b-borrar-grupo").addEventListener("click", async () => {
      if (!(await dialogo({ titulo: t("docente.borrar_grupo"), cuerpo: `<p>${esc(t("docente.confirmar_borrar_grupo", { nombre: g.nombre }))}</p>`, aceptar: "comun.borrar", peligro: true }))) return;
      try {
        await api.delete(`/api/grupos/${g.id}`);
        grupoSeleccionado = null;
        detalle.replaceChildren(html(`<p class="vacio">${esc(t("docente.elige_grupo"))}</p>`));
        delete detalle.dataset.grupo;
        pintarGrupos();
      } catch (e) { avisoError(e); }
    });
    contenido.querySelector("#f-importar").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const f = ev.target;
      const boton = f.querySelector("button[type=submit]");
      boton.disabled = true;
      try {
        const r = await api.archivos(`/api/grupos/${g.id}/proyectos/importar`, new FormData(f));
        aviso(t("docente.proyecto_importado", { nombre: r.proyecto.nombre, n: r.anadidas }));
        await pintarDetalle(g);
        pintarGrupos();
      } catch (e) { avisoError(e); } finally { boton.disabled = false; }
    });
    contenido.querySelector("#hueco-instrucciones").append(campoInstrucciones());
    alEnviar(contenido.querySelector("#f-proyecto"), async (d) => {
      await api.post(`/api/grupos/${g.id}/proyectos`, d);
      aviso(t("docente.proyecto_creado", { nombre: d.nombre }));
      await pintarDetalle(g);
      pintarGrupos();
    });
    for (const fila of contenido.querySelectorAll("tbody tr")) {
      const p = proyectos.find((x) => x.id === Number(fila.dataset.id));
      fila.addEventListener("click", (ev) => accionProyecto(ev, p, g).catch(avisoError));
    }
    detalle.replaceChildren(contenido);
  }

  async function accionProyecto(ev, p, g) {
    const accion = ev.target.dataset?.accion;
    if (!accion) return;
    if (accion === "instrucciones") {
      await instruccionesDocente(p, () => pintarDetalle(g));
      return;
    }
    if (accion === "cuota") {
      const d = await dialogo({ titulo: t("docente.cuota_de", { nombre: p.nombre }),
        cuerpo: `<label class="formulario"><span>${esc(t("docente.cuota_mb"))}</span><input name="cuota" type="number" min="0" max="100000" value="${p.cuota_mb ?? ""}" placeholder="${esc(t("docente.cuota_general"))}"></label>` });
      if (!d) return;
      await api.patch(`/api/proyectos/${p.id}`, { cuota_mb: Number(d.cuota || 0) });
      aviso(t("docente.cuota_cambiada"));
    } else if (accion === "clave") {
      const d = await dialogo({ titulo: t("docente.cambiar_clave_de", { nombre: p.nombre }),
        cuerpo: `<label class="formulario"><span>${esc(t("campo.clave_nueva"))}</span><input name="clave" minlength="4" required autocomplete="off"></label>` });
      if (!d || d.clave.length < 4) return;
      await api.patch(`/api/proyectos/${p.id}`, { clave: d.clave });
      aviso(t("docente.clave_cambiada"));
    } else if (accion === "archivar") {
      await api.patch(`/api/proyectos/${p.id}`, { archivado: !p.archivado });
    } else if (accion === "borrar") {
      const ok = await dialogo({ titulo: t("docente.borrar_proyecto"), cuerpo: `<p>${esc(t("docente.confirmar_borrar_proyecto", { nombre: p.nombre }))}</p>`, aceptar: "comun.borrar", peligro: true });
      if (!ok) return;
      await api.delete(`/api/proyectos/${p.id}`);
    }
    await pintarDetalle(g);
    pintarGrupos();
  }

  alEnviar(v.querySelector("#f-grupo"), async (d) => {
    const g = await api.post("/api/grupos", d);
    grupoSeleccionado = g.id;
    campoGrupo.value = "";
    delete detalle.dataset.grupo;
    await pintarGrupos();
  });

  v.querySelector("#b-clave").addEventListener("click", async () => {
    const d = await dialogo({ titulo: t("docente.cambiar_mi_clave"), cuerpo: `
      <div class="formulario">
        <label><span>${esc(t("campo.clave_actual"))}</span><input type="password" name="actual" required autocomplete="current-password"></label>
        <label><span>${esc(t("campo.clave_nueva"))}</span><input type="password" name="nueva" minlength="8" required autocomplete="new-password"></label>
      </div>` });
    if (!d) return;
    try {
      await api.put("/api/sesion/clave", d);
      aviso(t("docente.clave_cambiada"));
    } catch (e) { avisoError(e); }
  });

  delete detalle.dataset.grupo;
  await pintarGrupos();
  return v;
}
