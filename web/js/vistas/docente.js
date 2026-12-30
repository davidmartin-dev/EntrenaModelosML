// Vista del docente: sus grupos (clases) y los proyectos de cada grupo.
import { api } from "../api.js";
import { subirConProgreso } from "../progreso.js";
import { estado, mostrar } from "../app.js";
import { BASES, COLORES, olvidarElecciones } from "../preferencias.js";
import { t } from "../i18n.js";
import { renombrarProyecto } from "../acciones.js";
import { botonIcono, icono } from "../iconos.js";
import { paginar } from "../listado.js";
import { campoInstrucciones, instruccionesDocente } from "../instrucciones.js";
import { alEnviar, aviso, avisoError, celdaRecursos, dialogo, esc, fecha, fechaHora, formatosAdmitidos, html } from "../ui.js";
import { OPCIONES_TIPO } from "./inicio.js";

let grupoSeleccionado = null;

export async function vistaDocente() {
  const u = estado.sesion.usuario;
  const v = html(`
    <div class="barra-titulo">
      <h1>${esc(t("docente.titulo", { nombre: u.nombre || u.usuario }))}</h1>
      <div class="botonera">
        <button class="secundario" id="b-perfil" data-i18n="perfil.titulo"></button>
        <button class="secundario" id="b-clave" data-i18n="docente.cambiar_mi_clave"></button>
      </div>
    </div>
    <div class="panel-lateral">
      <aside class="tarjeta">
        <h2 data-i18n="docente.grupos"></h2>
        <ul id="lista-grupos" class="lista-seleccion"></ul>
        <form id="f-grupo" class="formulario en-linea">
          <label class="oculto-visual" for="nuevo-grupo" data-i18n="docente.nombre_grupo"></label>
          <input id="nuevo-grupo" name="nombre" required maxlength="120" data-i18n-placeholder="docente.nuevo_grupo_ejemplo">
          ${botonIcono("anadir", "anadir", t("docente.anadir_grupo"), { tipo: "submit", clase: "principal" })}
        </form>
      </aside>
      <div id="detalle-grupo">
        <section class="tarjeta"><p class="vacio" data-i18n="docente.elige_grupo"></p></section>
      </div>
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
    const [proyectos, grupos] = await Promise.all([api.get(`/api/grupos/${g.id}/proyectos`), api.get("/api/grupos")]);
    const otros = grupos.filter((x) => x.id !== g.id && x.centro_id === g.centro_id);
    const filas = proyectos.map((p) => `
      <tr data-id="${p.id}" class="${p.archivado ? "archivado" : ""}">
        <td><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a></td>
        <td>${esc(t("tipo." + p.tipo))}</td>
        <td>${esc(t("origen." + p.creado_por))}</td>
        <td data-orden="${esc(p.creado)}">${esc(fecha(p.creado))}</td>
        <td data-orden="${esc(p.ultimo_acceso ?? "")}">${esc(p.ultimo_acceso ? fechaHora(p.ultimo_acceso) : t("panel.nunca"))}</td>
        <td class="recursos" data-orden="${p.recursos?.bytes ?? 0}">${celdaRecursos(p.recursos)}</td>
        <td class="acciones varias">
          ${botonIcono("instrucciones", p.tiene_instrucciones ? "instrucciones" : "instrucciones_anadir", t(p.tiene_instrucciones ? "instrucciones.ver" : "instrucciones.anadir"))}
          ${botonIcono("renombrar", "renombrar", t("docente.renombrar"))}
          ${botonIcono("clave", "clave", t("docente.cambiar_clave_proyecto"))}
          ${botonIcono("cuota", "cuota", t("docente.cuota"))}
          ${otros.length ? botonIcono("mover", "mover", t("docente.mover_proyecto")) : ""}
          ${botonIcono("archivar", p.archivado ? "restaurar" : "archivar", t(p.archivado ? "docente.restaurar" : "docente.archivar"))}
          ${p.archivado ? botonIcono("borrar", "borrar", t("docente.borrar_proyecto"), { peligro: true }) : ""}
        </td>
      </tr>`).join("");
    const textoAltas = t(g.activo ? "docente.cerrar_altas" : "docente.abrir_altas");
    const contenido = html(`<section class="tarjeta">
      <div class="barra-titulo">
        <h2>${esc(g.nombre)} <button type="button" class="boton-icono" id="b-renombrar-grupo" title="${esc(t("docente.renombrar_grupo"))}" aria-label="${esc(t("docente.renombrar_grupo"))}">${icono("renombrar")}</button></h2>
        <div class="codigo-grupo">
          <span>${esc(t("docente.codigo"))}</span> <strong class="codigo">${esc(g.codigo)}</strong>
          <button type="button" class="boton-icono" id="b-codigo" title="${esc(t("docente.nuevo_codigo"))}" aria-label="${esc(t("docente.nuevo_codigo"))}">${icono("regenerar")}</button>
          <button type="button" class="boton-icono" id="b-altas" title="${esc(textoAltas)}" aria-label="${esc(textoAltas)}">${icono(g.activo ? "desactivar" : "activar")}</button>
        </div>
      </div>
      <p class="${g.activo ? "ayuda" : "texto-aviso"}">${esc(t(g.activo ? "docente.explicacion_codigo" : "docente.altas_cerradas"))}</p>
      ${proyectos.length ? `
      <div class="tabla-desplazable"><table class="tabla">
        <thead><tr>
          <th>${esc(t("campo.nombre_proyecto"))}</th><th>${esc(t("campo.tipo"))}</th>
          <th>${esc(t("docente.creado_por"))}</th><th>${esc(t("docente.fecha"))}</th>
          <th>${esc(t("panel.ultimo_acceso"))}</th><th>${esc(t("recursos.titulo"))}</th><th class="acciones"></th>
        </tr></thead>
        <tbody>${filas}</tbody>
      </table></div>` : `<p class="vacio">${esc(t("docente.sin_proyectos"))}</p>`}
      <p class="pie-detalle"><button type="button" class="boton-icono peligro" id="b-borrar-grupo" title="${esc(t("docente.borrar_grupo"))}" aria-label="${esc(t("docente.borrar_grupo"))}">${icono("borrar")}</button></p>
      </section>
      <section class="tarjeta" id="panel-nuevo-proyecto">
      <h2 data-i18n="docente.nuevo_proyecto"></h2>
      <form id="f-proyecto" class="formulario rejilla-campos">
        <label><span data-i18n="campo.nombre_proyecto"></span><input name="nombre" required minlength="2" maxlength="80"></label>
        <label><span data-i18n="campo.tipo"></span><select name="tipo">${OPCIONES_TIPO}</select></label>
        <label><span data-i18n="campo.clave_proyecto"></span><input name="clave" required minlength="8" autocomplete="off"></label>
        <div class="ancho-completo" id="hueco-instrucciones">
          <span class="etiqueta-campo" data-i18n="instrucciones.campo"></span>
        </div>
        ${botonIcono("crear", "crear", t("docente.crear_proyecto"), { tipo: "submit", clase: "principal" })}
      </form>
      <details class="importar-proyecto">
        <summary>${esc(t("docente.importar_proyecto"))}</summary>
        <p class="ayuda">${esc(t("docente.importar_ayuda"))}</p>
        ${formatosAdmitidos([".zip"], estado.servidor.max_zip)}
        <form id="f-importar" class="formulario rejilla-campos">
          <label><span>${esc(t("docente.archivo_zip"))}</span><input type="file" name="archivo" accept=".zip,application/zip" required></label>
          <label><span>${esc(t("campo.nombre_proyecto"))}</span><input name="nombre" required minlength="2" maxlength="80"></label>
          <label><span>${esc(t("campo.tipo"))}</span><select name="tipo"><option value="">${esc(t("docente.tipo_del_zip"))}</option>${OPCIONES_TIPO}</select></label>
          <label><span>${esc(t("campo.clave_proyecto"))}</span><input name="clave" required minlength="8" autocomplete="off"></label>
          ${botonIcono("importar", "importar", t("docente.importar"), { tipo: "submit", clase: "principal" })}
        </form>
      </details>
      </section>`);
    contenido.querySelector("#b-codigo").addEventListener("click", async () => {
      const g2 = await api.patch(`/api/grupos/${g.id}`, { nuevo_codigo: true }).catch(avisoError);
      if (g2) {
        aviso(t("docente.codigo_cambiado", { codigo: g2.codigo }));
        pintarDetalle(g2).catch(avisoError);
      }
    });
    contenido.querySelector("#b-altas").addEventListener("click", async () => {
      const g2 = await api.patch(`/api/grupos/${g.id}`, { activo: !g.activo }).catch(avisoError);
      if (g2) {
        aviso(t(g2.activo ? "docente.altas_abiertas_aviso" : "docente.altas_cerradas_aviso", { nombre: g2.nombre }));
        await pintarDetalle(g2).catch(avisoError);
        pintarGrupos();
      }
    });
    contenido.querySelector("#b-renombrar-grupo").addEventListener("click", async () => {
      const d = await dialogo({ titulo: t("docente.renombrar_grupo"),
        cuerpo: `<label class="formulario"><span>${esc(t("docente.nombre_grupo"))}</span><input name="nombre" required maxlength="120" value="${esc(g.nombre)}"></label>` });
      const nombre = d?.nombre?.trim();
      if (!nombre || nombre === g.nombre) return;
      try {
        const g2 = await api.patch(`/api/grupos/${g.id}`, { nombre });
        aviso(t("docente.grupo_renombrado", { nombre: g2.nombre }));
        await pintarDetalle(g2);
        pintarGrupos();
      } catch (e) { avisoError(e); }
    });
    contenido.querySelector("#b-borrar-grupo").addEventListener("click", async () => {
      if (!(await dialogo({ titulo: t("docente.borrar_grupo"), cuerpo: `<p>${esc(t("docente.confirmar_borrar_grupo", { nombre: g.nombre }))}</p>`, aceptar: "comun.borrar", peligro: true }))) return;
      try {
        await api.delete(`/api/grupos/${g.id}`);
        aviso(t("docente.grupo_borrado", { nombre: g.nombre }));
        grupoSeleccionado = null;
        detalle.replaceChildren(html(`<section class="tarjeta"><p class="vacio">${esc(t("docente.elige_grupo"))}</p></section>`));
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
        const r = await subirConProgreso(`/api/grupos/${g.id}/proyectos/importar`, new FormData(f),
          t("progreso.titulo_importar", { nombre: f.elements.archivo.files[0]?.name ?? "" }));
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
      fila.addEventListener("click", (ev) => accionProyecto(ev, p, g, otros).catch(avisoError));
    }
    const tablaProyectos = contenido.querySelector("table.tabla");
    if (tablaProyectos) paginar(tablaProyectos, { clave: "docente-proyectos" });
    detalle.replaceChildren(contenido);
  }

  async function accionProyecto(ev, p, g, otros) {
    const accion = ev.target.closest("[data-accion]")?.dataset.accion;
    if (!accion) return;
    if (accion === "renombrar") {
      if (await renombrarProyecto(p)) { await pintarDetalle(g); pintarGrupos(); }
      return;
    }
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
        cuerpo: `<label class="formulario"><span>${esc(t("campo.clave_nueva"))}</span><input name="clave" minlength="8" required autocomplete="off"></label>` });
      if (!d) return;
      await api.patch(`/api/proyectos/${p.id}`, { clave: d.clave });
      aviso(t("docente.clave_cambiada"));
    } else if (accion === "mover") {
      const d = await dialogo({ titulo: t("docente.mover_de", { nombre: p.nombre }), aceptar: "comun.guardar",
        cuerpo: `<label class="formulario"><span>${esc(t("docente.mover_destino"))}</span><select name="grupo">${
          otros.map((x) => `<option value="${x.id}">${esc(x.nombre)}</option>`).join("")}</select></label>` });
      if (!d) return;
      await api.patch(`/api/proyectos/${p.id}`, { grupo_id: Number(d.grupo) });
      aviso(t("docente.proyecto_movido", { nombre: p.nombre, grupo: otros.find((x) => x.id === Number(d.grupo)).nombre }));
    } else if (accion === "archivar") {
      await api.patch(`/api/proyectos/${p.id}`, { archivado: !p.archivado });
      aviso(t(p.archivado ? "docente.proyecto_restaurado" : "docente.proyecto_archivado", { nombre: p.nombre }));
    } else if (accion === "borrar") {
      const ok = await dialogo({ titulo: t("docente.borrar_proyecto"), cuerpo: `<p>${esc(t("docente.confirmar_borrar_proyecto", { nombre: p.nombre }))}</p>`, aceptar: "comun.borrar", peligro: true });
      if (!ok) return;
      await api.delete(`/api/proyectos/${p.id}`);
      aviso(t("docente.proyecto_borrado", { nombre: p.nombre }));
    }
    await pintarDetalle(g);
    pintarGrupos();
  }

  alEnviar(v.querySelector("#f-grupo"), async (d) => {
    const g = await api.post("/api/grupos", d);
    aviso(t("docente.grupo_creado", { nombre: g.nombre }));
    grupoSeleccionado = g.id;
    campoGrupo.value = "";
    delete detalle.dataset.grupo;
    await pintarGrupos();
  });

  v.querySelector("#b-perfil").addEventListener("click", async () => {
    const yo = estado.sesion.usuario;
    const opciones = (valores, actual) => [["", t("perfil.del_servidor")], ...valores]
      .map(([v, n]) => `<option value="${esc(v)}" ${v === (actual ?? "") ? "selected" : ""}>${esc(n)}</option>`).join("");
    const d = await dialogo({ titulo: t("perfil.titulo"), aceptar: "comun.guardar", cuerpo: `
      <div class="formulario">
        <p class="ayuda">${esc(t("perfil.ayuda"))}</p>
        <label><span>${esc(t("perfil.idioma"))}</span><select name="idioma">
          ${opciones(estado.servidor.idiomas.map((i) => [i.codigo, i.nombre]), yo.idioma)}</select></label>
        <label><span>${esc(t("perfil.estilo_base"))}</span><select name="estilo_base">
          ${opciones(BASES.map((b) => [b, t("estilo.base_" + b)]), yo.estilo_base)}</select></label>
        <label><span>${esc(t("perfil.estilo_color"))}</span><select name="estilo_color">
          ${opciones(COLORES.map((c) => [c, t("estilo.color_" + c)]), yo.estilo_color)}</select></label>
      </div>` });
    if (!d) return;
    try {
      const datos = Object.fromEntries(Object.entries(d).map(([k, x]) => [k, x || null]));
      estado.sesion.usuario = await api.put("/api/sesion/perfil", datos);
      // Lo que se acaba de elegir en el perfil sustituye a lo elegido antes en el pie de este navegador.
      olvidarElecciones();
      aviso(t("perfil.guardado"));
      mostrar();
    } catch (e) { avisoError(e); }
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
