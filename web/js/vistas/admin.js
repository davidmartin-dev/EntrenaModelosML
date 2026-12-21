// Vista del administrador: cuentas con sus recursos y todos los proyectos.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { renombrarProyecto } from "../acciones.js";
import { botonIcono, enlaceIcono } from "../iconos.js";
import { instruccionesDocente } from "../instrucciones.js";
import { repetir } from "../trabajos.js";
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
      <td class="acciones">
        ${enlaceIcono(`#/proyecto/${p.id}`, "abrir", t("docente.abrir_proyecto"))}
        ${botonIcono("instrucciones", p.tiene_instrucciones ? "instrucciones" : "instrucciones_anadir", t(p.tiene_instrucciones ? "instrucciones.ver" : "instrucciones.anadir"))}
        ${botonIcono("renombrar", "renombrar", t("docente.renombrar"))}
      </td>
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
    fila.querySelector("[data-accion=renombrar]").addEventListener("click", async () => {
      if (await renombrarProyecto(p)) await alCambiar?.();
    });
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
    </section>
    <section class="tarjeta" id="seccion-modulos">
      <h2 data-i18n="modulos.titulo"></h2>
      <p class="ayuda" id="modulos-ayuda"></p>
      <div id="tabla-modulos"></div>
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
          ${u.num_proyectos ? botonIcono("detalle", abiertos.has(u.id) ? "ocultar" : "ver", t(abiertos.has(u.id) ? "admin.ocultar_proyectos" : "admin.ver_proyectos"), { extra: `aria-expanded="${abiertos.has(u.id)}"` }) : ""}
          ${botonIcono("clave", "clave", t("admin.restablecer_clave"))}
          ${u.id === estado.sesion.usuario.id ? "" : botonIcono("activo", u.activo ? "desactivar" : "activar", t(u.activo ? "admin.desactivar" : "admin.activar"), { peligro: u.activo })}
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
        const accion = ev.target.closest("[data-accion]")?.dataset.accion;
        try {
          if (accion === "detalle") {
            if (abiertos.has(u.id)) abiertos.delete(u.id); else abiertos.add(u.id);
          } else if (accion === "activo") {
            await api.patch(`/api/admin/docentes/${u.id}`, { activo: !u.activo });
            aviso(t(u.activo ? "admin.cuenta_desactivada" : "admin.cuenta_activada", { usuario: u.usuario }));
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

  // Módulos de algoritmos: los integrados vienen con la plataforma; los instalados se copian en la
  // carpeta de módulos y no se pueden habilitar hasta que pasan la prueba.
  const cajaModulos = v.querySelector("#tabla-modulos");
  const ayudaModulos = v.querySelector("#modulos-ayuda");
  let modulos = [];
  async function pintarModulos() {
    const r = await api.get(`/api/admin/modulos?idioma=${document.documentElement.lang}`);
    modulos = r.modulos;
    ayudaModulos.textContent = t("modulos.ayuda", { carpeta: r.carpeta });
    const filas = modulos.map((m) => `<tr data-id="${esc(m.id)}" class="${m.habilitado ? "" : "archivado"}">
        <td><strong>${esc(m.nombre)}</strong><br><span class="ayuda">${esc(m.id)} · v${esc(m.version)} · ${esc(t(m.integrado ? "modulos.integrado" : "modulos.instalado"))}</span></td>
        <td>${esc(m.tipos.map((x) => t("tipo." + x)).join(", "))}</td>
        <td>${esc(t(m.habilitado ? "modulos.habilitado" : "modulos.deshabilitado"))}</td>
        <td><span class="estado estado-prueba-${esc(m.prueba)}">${esc(t("modulos.prueba_" + m.prueba))}</span>
          ${m.prueba_mensaje ? `<br><span class="ayuda">${esc(m.prueba_mensaje)}</span>` : ""}
          ${m.probado ? `<br><span class="ayuda">${esc(fechaHora(m.probado))}</span>` : ""}</td>
        <td class="num" title="${esc(t("modulos.calibracion_ayuda"))}">×${esc(numero(m.calibracion))}</td>
        <td class="num">${numero(m.modelos)}</td>
        <td class="acciones">
          ${m.prueba === "probando" ? "" : botonIcono("probar", "probar", t("modulos.probar"))}
          ${botonIcono("habilitar", m.habilitado ? "desactivar" : "activar", t(m.habilitado ? "modulos.deshabilitar" : "modulos.habilitar"), { peligro: m.habilitado })}
        </td></tr>`).join("");
    cajaModulos.replaceChildren(html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("modulos.modulo"))}</th><th>${esc(t("modulos.tipos"))}</th><th>${esc(t("admin.estado"))}</th>
      <th>${esc(t("modulos.prueba"))}</th><th class="num">${esc(t("modulos.calibracion"))}</th>
      <th class="num">${esc(t("modulos.modelos"))}</th><th></th></tr></thead><tbody>${filas}</tbody></table></div>`));
  }
  cajaModulos.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const m = modulos.find((x) => x.id === boton.closest("tr").dataset.id);
    try {
      if (boton.dataset.accion === "probar") {
        await api.post(`/api/admin/modulos/${encodeURIComponent(m.id)}/probar`);
        aviso(t("modulos.prueba_encolada", { nombre: m.nombre }));
      } else {
        await api.patch(`/api/admin/modulos/${encodeURIComponent(m.id)}`, { habilitado: !m.habilitado });
        aviso(t(m.habilitado ? "modulos.aviso_deshabilitado" : "modulos.aviso_habilitado", { nombre: m.nombre }));
      }
      await pintarModulos();
    } catch (e) { avisoError(e); }
  });
  // Mientras haya una prueba en marcha se consulta su resultado.
  repetir(cajaModulos, 2000, async () => {
    if (!modulos.some((m) => m.prueba === "probando")) return;
    const antes = new Map(modulos.map((m) => [m.id, m.prueba]));
    await pintarModulos();
    for (const m of modulos) {
      if (antes.get(m.id) === "probando" && m.prueba !== "probando") {
        aviso(t(m.prueba === "correcto" ? "modulos.prueba_correcta" : "modulos.prueba_fallida", { nombre: m.nombre }),
          m.prueba === "correcto" ? "info" : "error");
      }
    }
  });

  async function recargar() {
    await Promise.all([pintarDocentes(), pintarProyectos(), pintarModulos()]);
  }

  alEnviar(formulario, async (d) => {
    await api.post("/api/admin/docentes", d);
    aviso(t("admin.docente_creado", { usuario: d.usuario }));
    formulario.reset();
    await pintarDocentes();
  });

  await recargar().catch(avisoError);
  return v;
}
