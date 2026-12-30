// Auditoría: actividad de los usuarios con filtros. En Administración, la de toda la instalación; en la
// vista de un centro («Mi centro» del director), solo la suya: lo limita el servidor.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { ordenar } from "../listado.js";
import { aviso, avisoError, datosFormulario, esc, html } from "../ui.js";

// Título de cada campo que puede aparecer en «Cambios» (los nombres son los de la API).
const CAMPOS = {
  nombre: "campo.nombre", clave: "campo.clave", rol: "campo.rol", activo: "admin.estado", centro_id: "centros.centro",
  grupo_id: "admin.grupo", cuota_mb: "docente.cuota", nuevo_codigo: "campo.codigo_grupo", instrucciones: "instrucciones.campo",
  notas: "modelo.notas", orden: "auditoria.campo_orden", columnas: "auditoria.campo_columnas", idioma: "comun.idioma",
  estilo_base: "estilo.base", estilo_color: "estilo.color", cuota_centro_mb: "centros.cuota_centro_mb",
  cuota_proyecto_mb: "centros.cuota_proyecto_mb", caducidad_archivar_dias: "caducidad.archivar_dias",
  caducidad_borrar_dias: "caducidad.borrar_dias", perfil: "perfil.perfil", trabajadores: "servidor.trabajadores",
  copias_diarias: "copias.diarias", copias_hora: "copias.hora", copias_conservar: "copias.conservar",
};

const nombrePerfil = (p) => t(["admin", "director", "docente"].includes(p) ? `rol.${p}` : `auditoria.perfil.${p}`);

// Fecha y, debajo, hora.
function momento(iso) {
  const d = new Date(iso + "Z"), idioma = document.documentElement.lang;
  return `${esc(d.toLocaleDateString(idioma, { day: "2-digit", month: "2-digit", year: "numeric" }))}<br>${
    esc(d.toLocaleTimeString(idioma, { hour: "2-digit", minute: "2-digit", second: "2-digit" }))}`;
}

// Medianoche (hora del navegador) del día elegido, o del siguiente, en UTC.
function dia(valor, siguiente = 0) {
  const [a, m, d] = valor.split("-").map(Number);
  return new Date(a, m - 1, d + siguiente).toISOString();
}

function detalle(r) {
  const partes = [];
  if (r.elemento) partes.push(esc(r.elemento));
  if (r.n !== undefined) partes.push(esc(t("modelo.ejemplos_n", { n: r.n })));
  if (r.campos) partes.push(esc(t("auditoria.cambios", { lista: r.campos.map((c) => (CAMPOS[c] ? t(CAMPOS[c]) : c)).join(", ") })));
  if (r.resultado === "fallido") {
    partes.push(`<span class="texto-peligro">${esc(t("auditoria.no_realizado"))}${r.error ? `: ${esc(t(r.error, r.error_datos ?? {}))}` : ""}</span>`);
  }
  return partes.join("<br>");
}

function tabla(registros, conCentro) {
  const filas = registros.map((r) => `<tr>
      <td class="sin-salto" data-orden="${esc(r.momento)}">${momento(r.momento)}</td>
      <td>${esc(nombrePerfil(r.perfil))}</td><td>${esc(r.usuario ?? "")}</td>
      ${conCentro ? `<td>${esc(r.centro ?? "")}</td>` : ""}
      <td>${esc(r.grupo ?? "")}</td><td>${esc(r.proyecto ?? "")}</td>
      <td>${esc(t("auditoria.tipo." + r.tipo))}</td><td>${esc(r.modulo_nombre ?? "")}</td>
      <td class="detalle envolver">${detalle(r)}</td><td>${esc(r.ip ?? "")}</td></tr>`).join("");
  return html(`<div class="tabla-desplazable"><table class="tabla compacta listado tabla-auditoria"><thead><tr>
      <th>${esc(t("auditoria.momento"))}</th><th>${esc(t("perfil.perfil"))}</th><th>${esc(t("campo.usuario"))}</th>
      ${conCentro ? `<th>${esc(t("centros.centro"))}</th>` : ""}
      <th>${esc(t("admin.grupo"))}</th><th>${esc(t("panel.identidad_proyecto"))}</th>
      <th>${esc(t("auditoria.actividad"))}</th><th>${esc(t("modulos.modulo"))}</th>
      <th>${esc(t("auditoria.detalle"))}</th><th>${esc(t("auditoria.ip"))}</th></tr></thead><tbody>${filas}</tbody></table></div>`);
}

export function panelAuditoria({ centroId = null } = {}) {
  const clave = centroId === null ? "auditoria" : "auditoria-centro";
  const conCentro = centroId === null && estado.sesion.usuario.rol === "admin";
  const v = html(`<div><section class="tarjeta">
      <h2 data-i18n="auditoria.titulo"></h2>
      <p class="ayuda">${esc(t("auditoria.ayuda"))} ${conCentro ? "" : esc(t("auditoria.ayuda_centro"))}</p>
      <form id="f-auditoria" class="formulario filtros-auditoria"></form>
      <p class="ayuda" id="auditoria-resumen" aria-live="polite"></p>
      <div id="auditoria-tabla"></div>
    </section></div>`).firstElementChild;
  const formulario = v.querySelector("#f-auditoria");
  const caja = v.querySelector("#auditoria-tabla");
  const resumen = v.querySelector("#auditoria-resumen");
  const guardados = () => JSON.parse(sessionStorage.getItem(`emml-filtros-${clave}`) ?? "{}");
  let preparado = false;
  let ultima = 0;

  async function preparar() {
    const idioma = document.documentElement.lang;
    const [o, centros] = await Promise.all([
      api.get(`/api/auditoria/opciones?idioma=${idioma}${centroId === null ? "" : `&centro_id=${centroId}`}`),
      conCentro ? api.get("/api/centros") : []]);
    const lista = (id, valores) => `<datalist id="${clave}-${id}">${valores.map((x) => `<option value="${esc(x)}"></option>`).join("")}</datalist>`;
    const texto = (nombre, titulo, valores) => `<label><span>${esc(titulo)}</span>
      <input type="search" name="${nombre}" maxlength="120" autocomplete="off" list="${clave}-${nombre}">${lista(nombre, valores)}</label>`;
    formulario.replaceChildren(html(`
      <label><span>${esc(t("perfil.perfil"))}</span><select name="perfil"><option value="">${esc(t("listado.todos"))}</option>
        ${o.perfiles.map((p) => `<option value="${p}">${esc(nombrePerfil(p))}</option>`).join("")}</select></label>
      ${texto("usuario", t("campo.usuario"), o.usuarios)}
      ${conCentro ? `<label><span>${esc(t("centros.centro"))}</span><select name="centro_id"><option value="">${esc(t("listado.todos"))}</option>
        ${centros.map((c) => `<option value="${c.id}">${esc(c.nombre)}</option>`).join("")}
        <option value="0">${esc(t("auditoria.sin_centro"))}</option></select></label>` : ""}
      ${texto("grupo", t("admin.grupo"), o.grupos)}
      ${texto("modulo", t("modulos.modulo"), o.modulos)}
      <label><span>${esc(t("auditoria.actividad"))}</span><select name="tipo"><option value="">${esc(t("auditoria.toda"))}</option>
        ${Object.entries(o.categorias).map(([c, tipos]) => {
          const nombre = t("auditoria.categoria." + c);
          return `<optgroup label="${esc(nombre)}"><option value="${c}">${esc(t("auditoria.categoria_entera", { categoria: nombre }))}</option>
            ${tipos.map((x) => `<option value="${x}">${esc(t("auditoria.tipo." + x))}</option>`).join("")}</optgroup>`;
        }).join("")}</select></label>
      <label><span>${esc(t("auditoria.desde"))}</span><input type="date" name="desde" min="2000-01-01" max="2999-12-31"></label>
      <label><span>${esc(t("auditoria.hasta"))}</span><input type="date" name="hasta" min="2000-01-01" max="2999-12-31"></label>
      <label><span>${esc(t("auditoria.maximo"))}</span><select name="limite">
        ${o.limites.map((n) => `<option value="${n}" ${n === 50 ? "selected" : ""}>${n}</option>`).join("")}</select></label>
      <div class="botones"><button type="button" class="secundario" data-quitar>${esc(t("auditoria.quitar_filtros"))}</button>
        <button type="submit">${esc(t("auditoria.buscar"))}</button></div>`));
    for (const [nombre, valor] of Object.entries(guardados())) {
      const campo = formulario.elements[nombre];
      if (!campo) continue;
      campo.value = valor;
      if (campo.selectedIndex === -1) campo.selectedIndex = 0; // p. ej. un centro que ya no existe
    }
    formulario.querySelector("[data-quitar]").addEventListener("click", () => {
      const { limite } = datosFormulario(formulario);
      formulario.reset();
      formulario.elements.limite.value = limite;
      buscar().catch(avisoError);
    });
    preparado = true;
  }

  async function buscar() {
    const d = datosFormulario(formulario);
    if (d.desde && d.hasta && d.desde > d.hasta) {
      aviso(t("auditoria.fechas_al_reves"), "aviso");
      return;
    }
    sessionStorage.setItem(`emml-filtros-${clave}`, JSON.stringify(d));
    const q = new URLSearchParams({ idioma: document.documentElement.lang });
    for (const [k, x] of Object.entries(d)) if (x.trim()) q.set(k, x.trim());
    if (d.desde) q.set("desde", dia(d.desde));
    if (d.hasta) q.set("hasta", dia(d.hasta, 1));
    if (centroId !== null) q.set("centro_id", centroId);
    const esta = ++ultima;
    const r = await api.get(`/api/auditoria?${q}`);
    if (esta !== ultima) return; // ya se ha pedido otra búsqueda
    const n = r.registros.length;
    resumen.textContent = n ? t(r.hay_mas ? "auditoria.hay_mas" : "auditoria.encontrados", { n }) : "";
    caja.replaceChildren(n ? tabla(r.registros, conCentro) : html(`<p class="vacio">${esc(t("auditoria.ninguno"))}</p>`));
    if (n) ordenar(caja.querySelector("table"), { clave });
  }

  formulario.addEventListener("submit", (ev) => {
    ev.preventDefault();
    buscar().catch(avisoError);
  });

  v.cargar = async () => {
    if (!preparado) await preparar();
    await buscar();
  };
  return v;
}
