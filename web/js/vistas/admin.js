// Vista del administrador: docentes y todos los proyectos.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { alEnviar, aviso, avisoError, dialogo, esc, fecha, html } from "../ui.js";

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

  async function pintarDocentes() {
    const docentes = await api.get("/api/admin/docentes");
    const filas = docentes.map((u) => `
      <tr data-id="${u.id}" class="${u.activo ? "" : "archivado"}">
        <td>${esc(u.usuario)}</td><td>${esc(u.nombre)}</td><td>${esc(t("rol." + u.rol))}</td>
        <td>${esc(t(u.activo ? "admin.activo" : "admin.inactivo"))}</td>
        <td class="acciones">
          <button class="enlace" data-accion="clave">${esc(t("admin.restablecer_clave"))}</button>
          ${u.id === estado.sesion.usuario.id ? "" : `<button class="enlace" data-accion="activo">${esc(t(u.activo ? "admin.desactivar" : "admin.activar"))}</button>`}
        </td>
      </tr>`).join("");
    const tabla = html(`<table class="tabla"><thead><tr>
      <th>${esc(t("campo.usuario"))}</th><th>${esc(t("campo.nombre"))}</th><th>${esc(t("campo.rol"))}</th>
      <th>${esc(t("admin.estado"))}</th><th></th></tr></thead><tbody>${filas}</tbody></table>`);
    for (const fila of tabla.querySelectorAll("tbody tr")) {
      const u = docentes.find((x) => x.id === Number(fila.dataset.id));
      fila.addEventListener("click", async (ev) => {
        const accion = ev.target.dataset?.accion;
        try {
          if (accion === "activo") {
            await api.patch(`/api/admin/docentes/${u.id}`, { activo: !u.activo });
          } else if (accion === "clave") {
            const d = await dialogo({ titulo: t("admin.restablecer_clave_de", { usuario: u.usuario }),
              cuerpo: `<label class="formulario"><span>${esc(t("campo.clave_nueva"))}</span><input name="clave" type="password" minlength="8" required autocomplete="new-password"></label>` });
            if (!d) return;
            await api.patch(`/api/admin/docentes/${u.id}`, { clave: d.clave });
            aviso(t("docente.clave_cambiada"));
          } else return;
          pintarDocentes();
        } catch (e) { avisoError(e); }
      });
    }
    cajaDocentes.replaceChildren(tabla);
  }

  async function pintarProyectos() {
    const proyectos = await api.get("/api/admin/proyectos");
    const filas = proyectos.map((p) => `<tr class="${p.archivado ? "archivado" : ""}">
      <td>${esc(p.nombre)}</td><td>${esc(t("tipo." + p.tipo))}</td><td>${esc(fecha(p.creado))}</td></tr>`).join("");
    cajaProyectos.replaceChildren(proyectos.length
      ? html(`<table class="tabla"><thead><tr><th>${esc(t("campo.nombre_proyecto"))}</th><th>${esc(t("campo.tipo"))}</th>
          <th>${esc(t("docente.fecha"))}</th></tr></thead><tbody>${filas}</tbody></table>`)
      : html(`<p class="vacio">${esc(t("docente.sin_proyectos"))}</p>`));
  }

  alEnviar(formulario, async (d) => {
    await api.post("/api/admin/docentes", d);
    aviso(t("admin.docente_creado", { usuario: d.usuario }));
    formulario.reset();
    pintarDocentes();
  });

  await Promise.all([pintarDocentes(), pintarProyectos()]).catch(avisoError);
  return v;
}
