// Vista del administrador: cuentas con sus recursos y todos los proyectos.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { instruccionesDocente } from "../instrucciones.js";
import { alEnviar, aviso, avisoError, dialogo, esc, fechaHora, html, tamano } from "../ui.js";

const numero = (n) => Number(n).toLocaleString(document.documentElement.lang);

// Tabla de proyectos con recursos. Se usa en «todos los proyectos» y en el detalle de cada docente.
function tablaProyectos(proyectos, { conDocente = true, alCambiar } = {}) {
  if (!proyectos.length) return html(`<p class="vacio">${esc(t("docente.sin_proyectos"))}</p>`);
  const filas = proyectos.map((p) => `<tr data-id="${p.id}" class="${p.archivado ? "archivado" : ""}">
      <td><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a></td>
      ${conDocente ? `<td>${esc(p.docente ?? "")}</td>` : ""}
      <td>${esc(p.grupo_nombre ?? "")}</td>
      <td>${esc(t("tipo." + p.tipo))}</td>
      <td class="num">${numero(p.recursos.textos)}</td>
      <td class="num">${numero(p.recursos.imagenes)}</td>
      <td class="num">${numero(p.recursos.audios)}</td>
      <td class="num">${esc(tamano(p.recursos.bytes))}</td>
      <td>${esc(p.ultimo_acceso ? fechaHora(p.ultimo_acceso) : t("panel.nunca"))}</td>
      <td class="acciones"><button class="enlace" data-accion="instrucciones">${esc(t(p.tiene_instrucciones ? "instrucciones.ver" : "instrucciones.anadir"))}</button></td>
    </tr>`).join("");
  const tabla = html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.nombre_proyecto"))}</th>${conDocente ? `<th>${esc(t("rol.docente"))}</th>` : ""}
      <th>${esc(t("admin.grupo"))}</th><th>${esc(t("campo.tipo_corto"))}</th>
      <th class="num">${esc(t("recursos.textos"))}</th><th class="num">${esc(t("recursos.imagenes"))}</th>
      <th class="num">${esc(t("recursos.audios"))}</th><th class="num">${esc(t("recursos.espacio"))}</th>
      <th>${esc(t("panel.ultimo_acceso"))}</th><th></th>
    </tr></thead><tbody>${filas}</tbody></table></div>`);
  for (const fila of tabla.querySelectorAll("tbody tr")) {
    const p = proyectos.find((x) => x.id === Number(fila.dataset.id));
    fila.querySelector("[data-accion=instrucciones]").addEventListener("click", () =>
      instruccionesDocente(p, alCambiar).catch(avisoError));
  }
  return tabla;
}

export async function vistaAdmin() {
  const v = html(`
    <h1 data-i18n="admin.titulo"></h1>
    <section class="tarjeta">
      <h2 data-i18n="admin.docentes"></h2>
      <div id="tabla-docentes"></div>
      <h3 data-i18n="admin.nuevo_docente"></h3>
      <form id="f-docente" class="formulario rejilla-campos">
        <label><span data-i18n="campo.usuario"></span><input name="usuario" required minlength="3" pattern="[A-Za-z0-9._\\-]+" autocomplete="off"></label>
        <label><span data-i18n="campo.nombre"></span><input name="nombre" maxlength="120"></label>
        <label><span data-i18n="campo.rol"></span><select name="rol">
          <option value="docente" data-i18n="rol.docente"></option>
          <option value="admin" data-i18n="rol.admin"></option></select></label>
        <label><span data-i18n="campo.clave_nueva"></span><input name="clave" required minlength="8" autocomplete="new-password" type="password"></label>
        <button type="submit" data-i18n="comun.crear"></button>
      </form>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="admin.todos_proyectos"></h2>
      <div id="tabla-proyectos"></div>
    </section>`);

  const cajaDocentes = v.querySelector("#tabla-docentes");
  const cajaProyectos = v.querySelector("#tabla-proyectos");
  const formulario = v.querySelector("#f-docente");
  const abiertos = new Set();

  async function pintarDetalle(u, celda) {
    const proyectos = await api.get(`/api/admin/docentes/${u.id}/proyectos`);
    celda.replaceChildren(tablaProyectos(proyectos, { conDocente: false, alCambiar: recargar }));
  }

  async function pintarDocentes() {
    const docentes = await api.get("/api/admin/docentes");
    const filas = docentes.map((u) => `
      <tr data-id="${u.id}" class="${u.activo ? "" : "archivado"}">
        <td>${esc(u.usuario)}</td><td>${esc(u.nombre)}</td><td>${esc(t("rol." + u.rol))}</td>
        <td>${esc(t(u.activo ? "admin.activo" : "admin.inactivo"))}</td>
        <td class="num">${numero(u.num_grupos)}</td>
        <td class="num">${numero(u.num_proyectos)}</td>
        <td class="num">${numero(u.recursos.textos)}</td>
        <td class="num">${numero(u.recursos.imagenes)}</td>
        <td class="num">${numero(u.recursos.audios)}</td>
        <td class="num">${esc(tamano(u.recursos.bytes))}</td>
        <td class="acciones">
          ${u.num_proyectos ? `<button class="enlace" data-accion="detalle" aria-expanded="${abiertos.has(u.id)}">${esc(t(abiertos.has(u.id) ? "admin.ocultar_proyectos" : "admin.ver_proyectos"))}</button>` : ""}
          <button class="enlace" data-accion="clave">${esc(t("admin.restablecer_clave"))}</button>
          ${u.id === estado.sesion.usuario.id ? "" : `<button class="enlace" data-accion="activo">${esc(t(u.activo ? "admin.desactivar" : "admin.activar"))}</button>`}
        </td>
      </tr>
      ${abiertos.has(u.id) ? `<tr class="fila-detalle" data-detalle="${u.id}"><td colspan="11"></td></tr>` : ""}`).join("");
    const tabla = html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.usuario"))}</th><th>${esc(t("campo.nombre"))}</th><th>${esc(t("campo.rol"))}</th>
      <th>${esc(t("admin.estado"))}</th><th class="num">${esc(t("docente.grupos"))}</th>
      <th class="num">${esc(t("admin.proyectos"))}</th>
      <th class="num">${esc(t("recursos.textos"))}</th><th class="num">${esc(t("recursos.imagenes"))}</th>
      <th class="num">${esc(t("recursos.audios"))}</th><th class="num">${esc(t("recursos.espacio"))}</th>
      <th></th></tr></thead><tbody>${filas}</tbody></table></div>`);
    const pendientes = [];
    for (const fila of tabla.querySelectorAll("tbody tr[data-id]")) {
      const u = docentes.find((x) => x.id === Number(fila.dataset.id));
      fila.addEventListener("click", async (ev) => {
        const accion = ev.target.dataset?.accion;
        try {
          if (accion === "detalle") {
            if (abiertos.has(u.id)) abiertos.delete(u.id); else abiertos.add(u.id);
          } else if (accion === "activo") {
            await api.patch(`/api/admin/docentes/${u.id}`, { activo: !u.activo });
          } else if (accion === "clave") {
            const d = await dialogo({ titulo: t("admin.restablecer_clave_de", { usuario: u.usuario }),
              cuerpo: `<label class="formulario"><span>${esc(t("campo.clave_nueva"))}</span><input name="clave" type="password" minlength="8" required autocomplete="new-password"></label>` });
            if (!d) return;
            await api.patch(`/api/admin/docentes/${u.id}`, { clave: d.clave });
            aviso(t("docente.clave_cambiada"));
          } else return;
          await pintarDocentes();
        } catch (e) { avisoError(e); }
      });
    }
    for (const fila of tabla.querySelectorAll("tr.fila-detalle")) {
      const u = docentes.find((x) => x.id === Number(fila.dataset.detalle));
      pendientes.push(pintarDetalle(u, fila.firstElementChild));
    }
    await Promise.all(pendientes);
    cajaDocentes.replaceChildren(tabla);
  }

  async function pintarProyectos() {
    const proyectos = await api.get("/api/admin/proyectos");
    cajaProyectos.replaceChildren(tablaProyectos(proyectos, { alCambiar: recargar }));
  }

  async function recargar() {
    await Promise.all([pintarDocentes(), pintarProyectos()]);
  }

  alEnviar(formulario, async (d) => {
    await api.post("/api/admin/docentes", d);
    aviso(t("admin.docente_creado", { usuario: d.usuario }));
    formulario.reset();
    pintarDocentes();
  });

  await recargar().catch(avisoError);
  return v;
}
