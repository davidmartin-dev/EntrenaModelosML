// Vista del administrador, en pestañas: cuentas y proyectos, centros, módulos, servidor, caducidad,
// copias de seguridad, base de datos y auditoría. La sección de cuentas también la usa el director para su
// centro (vistas/centro.js).
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { renombrarProyecto } from "../acciones.js";
import { botonIcono, enlaceIcono } from "../iconos.js";
import { paginar } from "../listado.js";
import { instruccionesDocente } from "../instrucciones.js";
import { panelBaseDatos, panelCaducidad, panelCopias, panelModulos, panelServidor } from "./admin_paneles.js";
import { panelAuditoria } from "./auditoria.js";
import { panelCentros } from "./centro.js";
import { alEnviar, aviso, avisoError, dialogo, esc, fechaHora, html, tamano } from "../ui.js";

const numero = (n) => Number(n).toLocaleString(document.documentElement.lang);

// Tabla de proyectos con recursos. Se usa en «todos los proyectos» y en el detalle de cada docente.
export function tablaProyectos(proyectos, { conDocente = true, conCentro = false, alCambiar, clave = "admin-proyectos" } = {}) {
  if (!proyectos.length) return html(`<p class="vacio">${esc(t("docente.sin_proyectos"))}</p>`);
  const filas = proyectos.map((p) => `<tr data-id="${p.id}" class="${p.archivado ? "archivado" : ""}">
      <td><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a></td>
      ${conCentro ? `<td>${esc(p.centro_nombre ?? "")}</td>` : ""}
      ${conDocente ? `<td>${esc(p.docente ?? "")}</td>` : ""}
      <td>${esc(p.grupo_nombre ?? "")}</td>
      <td>${esc(t("tipo." + p.tipo))}</td>
      <td class="num">${numero(p.recursos.textos)}</td>
      <td class="num">${numero(p.recursos.imagenes)}</td>
      <td class="num">${numero(p.recursos.audios)}</td>
      <td class="num">${numero(p.recursos.numeros)}</td>
      <td class="num" data-orden="${p.recursos.bytes}">${esc(tamano(p.recursos.bytes))}</td>
      <td data-orden="${esc(p.ultimo_acceso ?? "")}">${esc(p.ultimo_acceso ? fechaHora(p.ultimo_acceso) : t("panel.nunca"))}</td>
      <td class="acciones">
        ${enlaceIcono(`#/proyecto/${p.id}`, "abrir", t("docente.abrir_proyecto"))}
        ${botonIcono("instrucciones", p.tiene_instrucciones ? "instrucciones" : "instrucciones_anadir", t(p.tiene_instrucciones ? "instrucciones.ver" : "instrucciones.anadir"))}
        ${botonIcono("renombrar", "renombrar", t("docente.renombrar"))}
      </td>
    </tr>`).join("");
  const tabla = html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.nombre_proyecto"))}</th>${conCentro ? `<th>${esc(t("centros.centro"))}</th>` : ""}${conDocente ? `<th>${esc(t("rol.docente"))}</th>` : ""}
      <th>${esc(t("admin.grupo"))}</th><th>${esc(t("campo.tipo_corto"))}</th>
      <th class="num">${esc(t("recursos.textos"))}</th><th class="num">${esc(t("recursos.imagenes"))}</th>
      <th class="num">${esc(t("recursos.audios"))}</th><th class="num">${esc(t("recursos.numeros"))}</th><th class="num">${esc(t("recursos.espacio"))}</th>
      <th>${esc(t("panel.ultimo_acceso"))}</th><th class="acciones"></th>
    </tr></thead><tbody>${filas}</tbody></table></div>`);
  for (const fila of tabla.querySelectorAll("tbody tr")) {
    const p = proyectos.find((x) => x.id === Number(fila.dataset.id));
    fila.querySelector("[data-accion=instrucciones]").addEventListener("click", () =>
      instruccionesDocente(p, alCambiar).catch(avisoError));
    fila.querySelector("[data-accion=renombrar]").addEventListener("click", async () => {
      if (await renombrarProyecto(p)) await alCambiar?.();
    });
  }
  paginar(tabla.querySelector("table"), { clave });
  return tabla;
}

const PESTANAS = ["docentes", "centros", "modulos", "servidor", "caducidad", "copias", "bd", "auditoria"];

export async function vistaAdmin() {
  const contenedor = html(`<div>
    <h1 data-i18n="admin.titulo"></h1>
    <div class="pestanas pestanas-admin" role="tablist" aria-label="${esc(t("admin.titulo"))}">
      ${PESTANAS.map((p) => `<button type="button" class="pestana" role="tab" id="pestana-${p}" data-pestana="${p}" aria-controls="panel-${p}">${esc(t("admin.pestana." + p))}</button>`).join("")}
    </div>
    ${PESTANAS.map((p) => `<div class="panel-pestana" role="tabpanel" id="panel-${p}" aria-labelledby="pestana-${p}" hidden></div>`).join("")}
  </div>`).firstElementChild;
  const docentes = await seccionDocentes();
  contenedor.querySelector("#panel-docentes").append(docentes);
  contenedor.querySelector("#panel-docentes").recargar = docentes.cargar;
  const paneles = { centros: panelCentros, modulos: panelModulos, servidor: panelServidor, caducidad: panelCaducidad, copias: panelCopias, bd: panelBaseDatos, auditoria: panelAuditoria };
  const cargados = new Set(["docentes"]);
  let primera = true;

  async function mostrar(nombre) {
    if (!PESTANAS.includes(nombre)) nombre = "docentes";
    sessionStorage.setItem("emml-pestana-admin", nombre);
    for (const b of contenedor.querySelectorAll("[role=tab]")) {
      const activa = b.dataset.pestana === nombre;
      b.classList.toggle("activa", activa);
      b.setAttribute("aria-selected", String(activa));
      b.tabIndex = activa ? 0 : -1;
    }
    for (const p of contenedor.querySelectorAll("[role=tabpanel]")) p.hidden = p.id !== `panel-${nombre}`;
    const caja = contenedor.querySelector(`#panel-${nombre}`);
    if (nombre === "docentes" && !primera) {
      // Si ha cambiado el número de centros se rehace entera (el selector de centro depende de él).
      const n = (await api.get("/api/centros")).length;
      if (n !== caja.firstElementChild?.numCentros) {
        caja.replaceChildren(await seccionDocentes());
        return;
      }
    }
    if (!cargados.has(nombre)) {
      cargados.add(nombre);
      const panel = paneles[nombre]();
      caja.append(panel);
      await panel.cargar().catch(avisoError);
      caja.recargar = panel.cargar;
    } else if (caja.recargar && !primera) {
      await caja.recargar().catch(avisoError);
    }
  }
  const pestanas = contenedor.querySelector("[role=tablist]");
  pestanas.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-pestana]");
    if (b) mostrar(b.dataset.pestana);
  });
  // Flechas izquierda y derecha para moverse entre pestañas (patrón de accesibilidad de tablist).
  pestanas.addEventListener("keydown", (ev) => {
    if (!["ArrowLeft", "ArrowRight"].includes(ev.key)) return;
    const i = PESTANAS.indexOf(sessionStorage.getItem("emml-pestana-admin") ?? "docentes");
    const siguiente = PESTANAS[(i + (ev.key === "ArrowRight" ? 1 : PESTANAS.length - 1)) % PESTANAS.length];
    mostrar(siguiente).then(() => contenedor.querySelector(`#pestana-${siguiente}`).focus());
  });
  await mostrar(sessionStorage.getItem("emml-pestana-admin") ?? "docentes");
  primera = false;
  return contenedor;
}

// Cuentas y proyectos. Sin opciones, los de toda la instalación (administrador). Con `centroId`,
// los de ese centro: el director solo crea docentes en él; el administrador ve también el selector
// de rol completo.
export async function seccionDocentes({ centroId = null } = {}) {
  const esAdmin = estado.sesion.usuario.rol === "admin";
  const centros = esAdmin ? await api.get("/api/centros") : [];
  const varios = centros.length > 1 && centroId === null;
  const consulta = centroId !== null ? `?centro_id=${centroId}` : "";
  const opcionesRol = esAdmin ? ["docente", "director", "admin"] : ["docente"];
  const v = html(`<div>
    <section class="tarjeta">
      <h2 data-i18n="${centroId !== null ? "centros.cuentas" : "admin.docentes"}"></h2>
      <div id="tabla-docentes"></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="admin.nuevo_docente"></h2>
      <form id="f-docente" class="formulario rejilla-campos">
        <label><span data-i18n="campo.usuario"></span><input name="usuario" required minlength="3" pattern="[A-Za-z0-9._\\-]+" autocomplete="off"></label>
        <label><span data-i18n="campo.nombre"></span><input name="nombre" maxlength="120"></label>
        ${opcionesRol.length > 1 ? `<label><span data-i18n="campo.rol"></span><select name="rol">
          ${opcionesRol.map((r) => `<option value="${r}" data-i18n="rol.${r}"></option>`).join("")}</select></label>` : ""}
        ${varios ? `<label><span data-i18n="centros.centro"></span><select name="centro_id">
          ${centros.map((c) => `<option value="${c.id}" ${c.id === estado.sesion.usuario.centro_id ? "selected" : ""}>${esc(c.nombre)}</option>`).join("")}</select></label>` : ""}
        <label><span data-i18n="campo.clave_nueva"></span><input name="clave" required minlength="8" autocomplete="new-password" type="password"></label>
        ${botonIcono("crear", "crear", t("admin.crear_cuenta"), { tipo: "submit", clase: "principal" })}
      </form>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="${centroId !== null ? "centros.proyectos" : "admin.todos_proyectos"}"></h2>
      <div id="tabla-proyectos"></div>
    </section></div>`).firstElementChild;

  const cajaDocentes = v.querySelector("#tabla-docentes");
  const cajaProyectos = v.querySelector("#tabla-proyectos");
  const formulario = v.querySelector("#f-docente");
  const abiertos = new Set();

  async function pintarDetalle(u, celda) {
    const proyectos = await api.get(`/api/admin/docentes/${u.id}/proyectos`);
    celda.replaceChildren(tablaProyectos(proyectos, { conDocente: false, alCambiar: recargar, clave: "admin-proyectos-docente" }));
  }

  async function pintarDocentes() {
    const docentes = await api.get(`/api/admin/docentes${consulta}`);
    const filas = docentes.map((u) => `
      <tr data-id="${u.id}" class="${u.activo ? "" : "archivado"}">
        <td>${esc(u.usuario)}</td><td>${esc(u.nombre)}</td><td>${esc(t("rol." + u.rol))}</td>
        ${varios ? `<td>${esc(u.centro_nombre ?? "")}</td>` : ""}
        <td>${esc(t(u.activo ? "admin.activo" : "admin.inactivo"))}</td>
        <td class="num">${numero(u.num_grupos)}</td>
        <td class="num">${numero(u.num_proyectos)}</td>
        <td class="num">${numero(u.recursos.textos)}</td>
        <td class="num">${numero(u.recursos.imagenes)}</td>
        <td class="num">${numero(u.recursos.audios)}</td>
        <td class="num">${numero(u.recursos.numeros)}</td>
        <td class="num" data-orden="${u.recursos.bytes}">${esc(tamano(u.recursos.bytes))}</td>
        <td class="acciones">
          ${u.num_proyectos ? botonIcono("detalle", abiertos.has(u.id) ? "ocultar" : "ver", t(abiertos.has(u.id) ? "admin.ocultar_proyectos" : "admin.ver_proyectos"), { extra: `aria-expanded="${abiertos.has(u.id)}"` }) : ""}
          ${esAdmin && u.id !== estado.sesion.usuario.id ? botonIcono("rol", "rol", t("centros.cambiar_rol")) : ""}
          ${botonIcono("clave", "clave", t("admin.restablecer_clave"))}
          ${u.id === estado.sesion.usuario.id ? "" : botonIcono("activo", u.activo ? "desactivar" : "activar", t(u.activo ? "admin.desactivar" : "admin.activar"), { peligro: u.activo })}
        </td>
      </tr>
      ${abiertos.has(u.id) ? `<tr class="fila-detalle" data-detalle="${u.id}"><td colspan="${varios ? 13 : 12}"></td></tr>` : ""}`).join("");
    const tabla = html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.usuario"))}</th><th>${esc(t("campo.nombre"))}</th><th>${esc(t("campo.rol"))}</th>
      ${varios ? `<th>${esc(t("centros.centro"))}</th>` : ""}
      <th>${esc(t("admin.estado"))}</th><th class="num">${esc(t("docente.grupos"))}</th>
      <th class="num">${esc(t("admin.proyectos"))}</th>
      <th class="num">${esc(t("recursos.textos"))}</th><th class="num">${esc(t("recursos.imagenes"))}</th>
      <th class="num">${esc(t("recursos.audios"))}</th><th class="num">${esc(t("recursos.numeros"))}</th><th class="num">${esc(t("recursos.espacio"))}</th>
      <th class="acciones"></th></tr></thead><tbody>${filas}</tbody></table></div>`);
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
          } else if (accion === "rol") {
            const lista = centros.length ? centros : await api.get("/api/centros");
            const d = await dialogo({ titulo: t("centros.cambiar_rol_de", { usuario: u.usuario }),
              cuerpo: `<div class="formulario"><label><span>${esc(t("campo.rol"))}</span><select name="rol">
                ${["docente", "director", "admin"].map((r) => `<option value="${r}" ${r === u.rol ? "selected" : ""}>${esc(t("rol." + r))}</option>`).join("")}</select></label>
                ${lista.length > 1 ? `<label><span>${esc(t("centros.centro"))}</span><select name="centro_id">
                ${lista.map((c) => `<option value="${c.id}" ${c.id === u.centro_id ? "selected" : ""}>${esc(c.nombre)}</option>`).join("")}</select></label>
                <p class="ayuda">${esc(t("centros.cambiar_centro_ayuda"))}</p>` : ""}</div>` });
            if (!d) return;
            const cambio = { rol: d.rol };
            if (d.centro_id && Number(d.centro_id) !== u.centro_id) cambio.centro_id = Number(d.centro_id);
            await api.patch(`/api/admin/docentes/${u.id}`, cambio);
            aviso(t("centros.rol_cambiado", { usuario: u.usuario }));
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
    paginar(tabla.querySelector("table"), { clave: "admin-cuentas" });
    cajaDocentes.replaceChildren(tabla);
  }

  async function pintarProyectos() {
    const proyectos = await api.get(`/api/admin/proyectos${consulta}`);
    cajaProyectos.replaceChildren(tablaProyectos(proyectos, { alCambiar: recargar, conCentro: varios }));
  }

  async function recargar() {
    await Promise.all([pintarDocentes(), pintarProyectos()]);
  }

  alEnviar(formulario, async (d) => {
    if (d.centro_id) d.centro_id = Number(d.centro_id);
    else if (centroId !== null) d.centro_id = centroId;
    await api.post("/api/admin/docentes", d);
    aviso(t("admin.docente_creado", { usuario: d.usuario }));
    formulario.reset();
    await pintarDocentes();
  });

  v.cargar = recargar;
  v.numCentros = centros.length;
  await recargar().catch(avisoError);
  return v;
}
