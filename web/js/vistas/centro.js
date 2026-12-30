// Centros (2.0, fase 6). El administrador los gestiona en la pestaña «Centros» de Administración; el
// director gestiona el suyo en «Mi centro»: cuentas y proyectos, módulos y exportadores, caducidad y
// cuotas, copias del centro y auditoría. El administrador abre la misma vista desde la lista de centros.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { botonIcono, enlaceIcono } from "../iconos.js";
import { ordenar, paginar } from "../listado.js";
import { seccionDocentes } from "./admin.js";
import { panelAuditoria } from "./auditoria.js";
import { alEnviar, aviso, avisoError, dialogo, esc, fechaHora, html, tamano } from "../ui.js";

const numero = (n) => Number(n).toLocaleString(document.documentElement.lang);
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const esAdmin = () => estado.sesion.usuario.rol === "admin";

// Uso del disco del centro frente a su cuota (0 = sin límite).
function usoCentro(c) {
  const cuota = c.efectivos.cuota_centro_mb * 1024 * 1024;
  if (!cuota) return esc(t("centros.uso_sin_limite", { usado: tamano(c.uso.bytes) }));
  const f = Math.min(1, c.uso.bytes / cuota);
  const nivel = f >= 0.9 ? "peligro" : f >= 0.75 ? "aviso" : "normal";
  return `<div class="medidor medidor-${nivel}" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(f * 100)}"
      aria-label="${esc(t("centros.uso"))}"><span style="width:${Math.max(f * 100, 1).toFixed(1)}%"></span></div>
    <span class="ayuda">${esc(t("centros.uso_de", { usado: tamano(c.uso.bytes), cuota: tamano(cuota) }))}</span>`;
}

// --- Pestaña «Centros» del administrador -----------------------------------------------------------

export function panelCentros() {
  const v = html(`<div><section class="tarjeta">
      <h2 data-i18n="centros.titulo"></h2>
      <p class="ayuda" data-i18n="centros.ayuda"></p>
      <div id="tabla-centros"></div>
    </section>
    <section class="tarjeta">
      <h2 data-i18n="centros.nuevo"></h2>
      <form id="f-centro" class="formulario fila-formulario">
        <label><span data-i18n="campo.nombre"></span><input name="nombre" required minlength="2" maxlength="120"></label>
        ${botonIcono("crear", "crear", t("centros.crear"), { tipo: "submit", clase: "principal" })}
      </form>
    </section></div>`).firstElementChild;
  const caja = v.querySelector("#tabla-centros");
  const formulario = v.querySelector("#f-centro");
  let lista = [];

  async function pintar() {
    lista = await api.get("/api/centros");
    const filas = lista.map((c) => `<tr data-id="${c.id}" class="${c.activo ? "" : "archivado"}">
        <td><a href="#/centro/${c.id}">${esc(c.nombre)}</a></td>
        <td>${esc(t(c.activo ? "admin.activo" : "admin.inactivo"))}</td>
        <td class="num">${numero(c.directores)}</td><td class="num">${numero(c.docentes)}</td>
        <td class="num">${numero(c.grupos)}</td><td class="num">${numero(c.proyectos)}</td>
        <td class="celda-medidor" data-orden="${c.uso.bytes}">${usoCentro(c)}</td>
        <td class="acciones">
          ${enlaceIcono(`#/centro/${c.id}`, "centro", t("centros.gestionar"))}
          ${botonIcono("renombrar", "renombrar", t("centros.renombrar"))}
          ${botonIcono("cuota", "cuota", t("centros.cuotas"))}
          ${c.id === estado.sesion.usuario.centro_id ? "" : botonIcono("activo", c.activo ? "desactivar" : "activar", t(c.activo ? "centros.desactivar" : "centros.activar"), { peligro: c.activo })}
          ${c.docentes || c.grupos || c.proyectos ? "" : botonIcono("borrar", "borrar", t("centros.borrar"), { peligro: true })}
        </td></tr>`).join("");
    caja.replaceChildren(html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.nombre"))}</th><th>${esc(t("admin.estado"))}</th>
      <th class="num">${esc(t("centros.directores"))}</th><th class="num">${esc(t("centros.num_cuentas"))}</th>
      <th class="num">${esc(t("docente.grupos"))}</th><th class="num">${esc(t("admin.proyectos"))}</th>
      <th>${esc(t("centros.uso"))}</th><th class="acciones"></th>
      </tr></thead><tbody>${filas}</tbody></table></div>`));
    paginar(caja.querySelector("table"), { clave: "admin-centros" });
  }

  caja.addEventListener("click", async (ev) => {
    const accion = ev.target.closest("[data-accion]")?.dataset.accion;
    if (!accion) return;
    const c = lista.find((x) => x.id === Number(ev.target.closest("tr").dataset.id));
    try {
      if (accion === "renombrar") {
        const d = await dialogo({ titulo: t("centros.renombrar"),
          cuerpo: `<label class="formulario"><span>${esc(t("campo.nombre"))}</span><input name="nombre" required minlength="2" maxlength="120" value="${esc(c.nombre)}"></label>` });
        if (!d) return;
        await api.patch(`/api/centros/${c.id}`, { nombre: d.nombre });
        aviso(t("centros.renombrado", { nombre: d.nombre }));
      } else if (accion === "cuota") {
        if (!(await editarCuotas(c))) return;
      } else if (accion === "activo") {
        if (c.activo) {
          const ok = await dialogo({ titulo: t("centros.desactivar"), peligro: true, aceptar: "centros.desactivar",
            cuerpo: `<p>${esc(t("centros.confirmar_desactivar", { nombre: c.nombre }))}</p>` });
          if (!ok) return;
        }
        await api.patch(`/api/centros/${c.id}`, { activo: !c.activo });
        aviso(t(c.activo ? "centros.desactivado" : "centros.activado", { nombre: c.nombre }));
      } else if (accion === "borrar") {
        const ok = await dialogo({ titulo: t("centros.borrar"), peligro: true, aceptar: "comun.borrar",
          cuerpo: `<p>${esc(t("centros.confirmar_borrar", { nombre: c.nombre }))}</p>` });
        if (!ok) return;
        await api.delete(`/api/centros/${c.id}`);
        aviso(t("centros.borrado", { nombre: c.nombre }));
      } else return;
      await pintar();
    } catch (e) { avisoError(e); }
  });

  alEnviar(formulario, async (d) => {
    const c = await api.post("/api/centros", d);
    aviso(t("centros.creado", { nombre: c.nombre }));
    formulario.reset();
    await pintar();
  });

  v.cargar = pintar;
  return v;
}

// Cuotas del centro (solo el administrador). Un campo vacío vuelve al valor de la instalación.
async function editarCuotas(c) {
  const d = await dialogo({ titulo: t("centros.cuotas_de", { nombre: c.nombre }),
    cuerpo: `<div class="formulario">
      <label><span>${esc(t("centros.cuota_centro_mb"))}</span><input name="cuota_centro_mb" type="number" min="0" max="100000000" value="${c.ajustes.cuota_centro_mb ?? 0}">
        <small class="ayuda">${esc(t("centros.cero_sin_limite"))}</small></label>
      <label><span>${esc(t("centros.cuota_proyecto_mb"))}</span><input name="cuota_proyecto_mb" type="number" min="10" max="1000000" value="${c.ajustes.cuota_proyecto_mb ?? ""}" placeholder="${c.instalacion.cuota_proyecto_mb}">
        <small class="ayuda">${esc(t("centros.vacio_instalacion", { valor: c.instalacion.cuota_proyecto_mb }))}</small></label></div>` });
  if (!d) return false;
  await api.patch(`/api/centros/${c.id}/ajustes`, {
    cuota_centro_mb: Number(d.cuota_centro_mb) || 0,
    cuota_proyecto_mb: d.cuota_proyecto_mb === "" ? null : Number(d.cuota_proyecto_mb) });
  aviso(t("centros.cuotas_guardadas"));
  return true;
}

// --- Vista de un centro: «Mi centro» del director, o un centro abierto por el administrador ---------

const PESTANAS = ["cuentas", "modulos", "ajustes", "copias", "auditoria"];

export async function vistaCentro(cid) {
  const centro = await api.get(`/api/centros/${cid}`);
  const contenedor = html(`<div>
    <div class="barra-titulo"><h1>${esc(centro.nombre)}</h1>
      ${esAdmin() ? `<a href="#/admin" class="boton secundario">${esc(t("centros.volver"))}</a>` : ""}</div>
    ${centro.activo ? "" : `<p class="texto-aviso">${esc(t("centros.inactivo_aviso"))}</p>`}
    <div class="pestanas pestanas-admin" role="tablist" aria-label="${esc(centro.nombre)}">
      ${PESTANAS.map((p) => `<button type="button" class="pestana" role="tab" id="pestana-c-${p}" data-pestana="${p}" aria-controls="panel-c-${p}">${esc(t("centros.pestana." + p))}</button>`).join("")}
    </div>
    ${PESTANAS.map((p) => `<div class="panel-pestana" role="tabpanel" id="panel-c-${p}" aria-labelledby="pestana-c-${p}" hidden></div>`).join("")}
  </div>`).firstElementChild;
  const paneles = { cuentas: () => seccionDocentes({ centroId: cid }), modulos: () => panelModulosCentro(cid),
    ajustes: () => panelAjustesCentro(cid), copias: () => panelCopiasCentro(cid), auditoria: () => panelAuditoria({ centroId: cid }) };
  const cargados = new Map();
  const clave = "emml-pestana-centro";

  async function mostrar(nombre) {
    if (!PESTANAS.includes(nombre)) nombre = "cuentas";
    sessionStorage.setItem(clave, nombre);
    for (const b of contenedor.querySelectorAll("[role=tab]")) {
      const activa = b.dataset.pestana === nombre;
      b.classList.toggle("activa", activa);
      b.setAttribute("aria-selected", String(activa));
      b.tabIndex = activa ? 0 : -1;
    }
    for (const p of contenedor.querySelectorAll("[role=tabpanel]")) p.hidden = p.id !== `panel-c-${nombre}`;
    const caja = contenedor.querySelector(`#panel-c-${nombre}`);
    if (!cargados.has(nombre)) {
      const panel = await paneles[nombre]();
      cargados.set(nombre, panel);
      caja.append(panel);
      if (nombre !== "cuentas") await panel.cargar().catch(avisoError);
    } else {
      await cargados.get(nombre).cargar?.().catch(avisoError);
    }
  }
  const pestanas = contenedor.querySelector("[role=tablist]");
  pestanas.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-pestana]");
    if (b) mostrar(b.dataset.pestana).catch(avisoError);
  });
  pestanas.addEventListener("keydown", (ev) => {
    if (!["ArrowLeft", "ArrowRight"].includes(ev.key)) return;
    const i = PESTANAS.indexOf(sessionStorage.getItem(clave) ?? "cuentas");
    const siguiente = PESTANAS[(i + (ev.key === "ArrowRight" ? 1 : PESTANAS.length - 1)) % PESTANAS.length];
    mostrar(siguiente).then(() => contenedor.querySelector(`#pestana-c-${siguiente}`).focus());
  });
  await mostrar(sessionStorage.getItem(clave) ?? "cuentas");
  return contenedor;
}

// Módulos y exportadores: el director los habilita o deshabilita en su centro (no los instala).
function panelModulosCentro(cid) {
  const v = html(`<div>
    <section class="tarjeta"><h2 data-i18n="centros.modulos"></h2>
      <p class="ayuda" data-i18n="centros.modulos_ayuda"></p><div id="c-modulos"></div></section>
    <section class="tarjeta"><h2 data-i18n="centros.exportadores"></h2>
      <p class="ayuda" data-i18n="centros.exportadores_ayuda"></p><div id="c-exportadores"></div></section>
  </div>`).firstElementChild;
  let datos = { modulos: [], exportadores: [] };

  function tabla(lista, tipo, extra) {
    if (!lista.length) return html(`<p class="vacio">${esc(t("centros.ninguno"))}</p>`);
    const filas = lista.map((m) => `<tr data-id="${esc(m.id)}" class="${m.habilitado ? "" : "archivado"}">
        <td>${esc(m.nombre)}${m.experimental ? ` <span class="etiqueta-experimental">${esc(t("experimental.etiqueta"))}</span>` : ""}</td>
        <td>${esc(extra(m))}</td>
        <td>${esc(m.habilitado_instalacion ? t(m.habilitado ? "centros.habilitado" : "centros.deshabilitado_centro") : t("centros.deshabilitado_instalacion"))}</td>
        <td class="acciones">${m.habilitado_instalacion ? botonIcono(tipo, m.habilitado ? "desactivar" : "activar",
          t(m.habilitado ? "centros.deshabilitar" : "centros.habilitar"), { peligro: m.habilitado }) : ""}</td></tr>`).join("");
    const caja = html(`<div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("campo.nombre"))}</th><th>${esc(t(tipo === "modulo" ? "centros.tipos" : "centros.destinos"))}</th>
      <th>${esc(t("admin.estado"))}</th><th class="acciones"></th></tr></thead><tbody>${filas}</tbody></table></div>`);
    paginar(caja.querySelector("table"), { clave: `centro-${tipo}` });
    return caja;
  }

  async function pintar() {
    datos = await api.get(`/api/centros/${cid}/modulos?idioma=${document.documentElement.lang}`);
    v.querySelector("#c-modulos").replaceChildren(tabla(datos.modulos, "modulo", (m) => m.tipos.map((x) => t("tipo." + x)).join(", ")));
    v.querySelector("#c-exportadores").replaceChildren(tabla(datos.exportadores, "exportador", (e) => e.destinos.map((x) => t("destino." + x)).join(", ")));
  }

  v.addEventListener("click", async (ev) => {
    const b = ev.target.closest("[data-accion=modulo], [data-accion=exportador]");
    if (!b) return;
    const tipo = b.dataset.accion;
    const lista = tipo === "modulo" ? datos.modulos : datos.exportadores;
    const m = lista.find((x) => x.id === b.closest("tr").dataset.id);
    try {
      await api.patch(`/api/centros/${cid}/${tipo === "modulo" ? "modulos" : "exportadores"}/${encodeURIComponent(m.id)}`, { habilitado: !m.habilitado });
      aviso(t(m.habilitado ? "centros.deshabilitado_aviso" : "centros.habilitado_aviso", { nombre: m.nombre }));
      await pintar();
    } catch (e) { avisoError(e); }
  });
  v.cargar = pintar;
  return v;
}

// Caducidad del centro (director y administrador) y cuotas (las cambia el administrador).
function panelAjustesCentro(cid) {
  const v = html(`<div>
    <section class="tarjeta"><h2 data-i18n="caducidad.titulo"></h2>
      <p class="ayuda" data-i18n="centros.caducidad_ayuda"></p>
      <form id="f-c-caducidad" class="formulario rejilla-campos">
        <label class="casilla"><input type="checkbox" name="propia"><span data-i18n="centros.caducidad_propia"></span></label>
        <label><span data-i18n="caducidad.archivar_dias"></span><input name="caducidad_archivar_dias" type="number" min="0" max="3650" required>
          <small class="ayuda" data-i18n="caducidad.cero_desactiva"></small></label>
        <label><span data-i18n="caducidad.borrar_dias"></span><input name="caducidad_borrar_dias" type="number" min="0" max="3650" required>
          <small class="ayuda" data-i18n="caducidad.cero_desactiva"></small></label>
        <div class="botones"><button type="submit" data-i18n="comun.guardar"></button></div>
      </form>
      <p class="ayuda" id="c-caducidad-estado"></p>
      <div id="c-caducidad-vista"></div>
    </section>
    <section class="tarjeta"><h2 data-i18n="centros.cuotas"></h2>
      <div id="c-cuotas"></div>
    </section></div>`).firstElementChild;
  const formulario = v.querySelector("#f-c-caducidad");
  let centro = null;

  function sincronizarCampos() {
    const propia = formulario.propia.checked;
    for (const n of ["caducidad_archivar_dias", "caducidad_borrar_dias"]) {
      formulario[n].disabled = !propia;
      if (!propia) formulario[n].value = centro.instalacion[n];
    }
  }

  function lista(proyectos, titulo) {
    return `<h3>${esc(titulo)} (${numero(proyectos.length)})</h3>${proyectos.length
      ? `<ul>${proyectos.map((p) => `<li><a href="#/proyecto/${p.id}">${esc(p.nombre)}</a> <span class="ayuda">${esc(p.grupo)}</span></li>`).join("")}</ul>`
      : `<p class="vacio">${esc(t("caducidad.ninguno"))}</p>`}`;
  }

  async function pintar() {
    centro = await api.get(`/api/centros/${cid}`);
    const a = centro.ajustes;
    formulario.propia.checked = a.caducidad_archivar_dias !== undefined || a.caducidad_borrar_dias !== undefined;
    formulario.caducidad_archivar_dias.value = centro.efectivos.caducidad_archivar_dias;
    formulario.caducidad_borrar_dias.value = centro.efectivos.caducidad_borrar_dias;
    sincronizarCampos();
    const e = centro.efectivos;
    v.querySelector("#c-caducidad-estado").textContent = !e.caducidad_archivar_dias && !e.caducidad_borrar_dias
      ? t("caducidad.desactivada") : t("centros.caducidad_activa", { archivar: e.caducidad_archivar_dias, borrar: e.caducidad_borrar_dias });
    const r = await api.get(`/api/centros/${cid}/caducidad`);
    v.querySelector("#c-caducidad-vista").innerHTML = lista(r.archivar, t("caducidad.se_archivaran"))
      + lista(r.borrar, t("caducidad.se_borraran"));
    const cuotas = v.querySelector("#c-cuotas");
    cuotas.replaceChildren(html(`<div class="medidor-caja">${usoCentro(centro)}</div>
      <p>${esc(t("centros.cuota_proyecto_es", { mb: e.cuota_proyecto_mb }))}</p>
      ${esAdmin() ? botonIcono("cuota", "cuota", t("centros.cuotas")) : `<p class="ayuda">${esc(t("centros.cuotas_solo_admin"))}</p>`}`));
    cuotas.querySelector("[data-accion=cuota]")?.addEventListener("click", async () => {
      try { if (await editarCuotas(centro)) await pintar(); } catch (err) { avisoError(err); }
    });
  }

  formulario.propia.addEventListener("change", sincronizarCampos);
  formulario.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      const propia = formulario.propia.checked;
      await api.patch(`/api/centros/${cid}/ajustes`, {
        caducidad_archivar_dias: propia ? Number(formulario.caducidad_archivar_dias.value) : null,
        caducidad_borrar_dias: propia ? Number(formulario.caducidad_borrar_dias.value) : null });
      aviso(t("caducidad.guardada"));
      await pintar();
    } catch (e) { avisoError(e); }
  });
  v.cargar = pintar;
  return v;
}

// Copias del centro: solo sus datos, para descargarlas.
function panelCopiasCentro(cid) {
  const v = html(`<div><section class="tarjeta">
      <div class="barra-titulo"><h2 data-i18n="centros.copias"></h2>
        <button type="button" id="b-c-copia" data-i18n="copias.crear"></button></div>
      <p class="ayuda" data-i18n="centros.copias_ayuda"></p>
      <div class="caja-progreso" id="c-progreso" hidden></div>
      <div id="c-copias"></div>
    </section></div>`).firstElementChild;
  const caja = v.querySelector("#c-copias");
  const boton = v.querySelector("#b-c-copia");
  const progreso = v.querySelector("#c-progreso");

  async function pintar() {
    const r = await api.get(`/api/centros/${cid}/copias`);
    boton.disabled = r.en_curso;
    const filas = r.copias.map((c) => `<tr data-nombre="${esc(c.nombre)}"><td>${esc(c.nombre)}</td>
      <td data-orden="${esc(c.fecha)}">${esc(fechaHora(new Date(c.fecha).toISOString().slice(0, 19)))}</td><td class="num" data-orden="${c.tamano}">${esc(tamano(c.tamano))}</td>
      <td class="acciones">${c.en_curso ? esc(t("copias.en_curso")) : `
        ${enlaceIcono(`/api/centros/${cid}/copias/${encodeURIComponent(c.nombre)}`, "descargar", t("copias.descargar"))}
        ${botonIcono("borrar", "borrar", t("copias.borrar"), { peligro: true })}`}</td></tr>`).join("");
    caja.replaceChildren(r.copias.length ? html(`<p class="ayuda">${esc(t("centros.copias_conservar", { n: r.conservar }))}</p>
      <div class="tabla-desplazable"><table class="tabla"><thead><tr>
      <th>${esc(t("copias.copia"))}</th><th>${esc(t("copias.fecha"))}</th><th class="num">${esc(t("recursos.espacio"))}</th><th class="acciones"></th>
      </tr></thead><tbody>${filas}</tbody></table></div>`) : html(`<p class="vacio">${esc(t("copias.ninguna"))}</p>`));
    if (r.copias.length) ordenar(caja.querySelector("table"), { clave: "centro-copias" });
  }

  caja.addEventListener("click", async (ev) => {
    const b = ev.target.closest("[data-accion=borrar]");
    if (!b) return;
    const nombre = b.closest("tr").dataset.nombre;
    const ok = await dialogo({ titulo: t("copias.borrar"), peligro: true, aceptar: "comun.borrar",
      cuerpo: `<p>${esc(t("copias.confirmar_borrar", { nombre }))}</p>` });
    if (!ok) return;
    try {
      await api.delete(`/api/centros/${cid}/copias/${encodeURIComponent(nombre)}`);
      aviso(t("copias.borrada", { nombre }));
      await pintar();
    } catch (e) { avisoError(e); }
  });

  boton.addEventListener("click", async () => {
    boton.disabled = true;
    try {
      const { tarea } = await api.post(`/api/centros/${cid}/copias`);
      aviso(t("copias.empezada"));
      let r;
      for (;;) {
        r = await api.get(`/api/admin/tareas/${tarea}`);
        const f = r.total ? r.hechos / r.total : 0;
        progreso.hidden = r.estado !== "en_curso";
        progreso.innerHTML = `<div class="medidor"><span style="width:${(f * 100).toFixed(1)}%"></span></div>`;
        if (r.estado !== "en_curso") break;
        await espera(700);
      }
      if (r.estado === "correcto") aviso(t("copias.creada", { nombre: r.resultado.nombre, tamano: tamano(r.resultado.tamano) }));
      else aviso(t("copias.fallida", { error: r.error }), "error");
    } catch (e) { avisoError(e); }
    await pintar().catch(avisoError);
  });
  v.cargar = pintar;
  return v;
}
