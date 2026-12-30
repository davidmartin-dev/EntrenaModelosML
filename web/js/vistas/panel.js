// Panel de seguimiento: resumen para docentes (sus grupos), dirección (su centro) y administración
// (toda la instalación o el centro que elija).
// Se actualiza solo cada 30 segundos mientras está a la vista.
import { api } from "../api.js";
import { estado } from "../app.js";
import { t } from "../i18n.js";
import { botonIcono, enlaceIcono } from "../iconos.js";
import { instruccionesDocente } from "../instrucciones.js";
import { seccionCola } from "../trabajos.js";
import { avisoError, esc, fechaHora, html, resumenRecursos, tamano } from "../ui.js";

const INTERVALO = 30_000;
const numero = (n) => Number(n).toLocaleString(document.documentElement.lang);

// «usuario:ana» → «Docente: ana»; «proyecto:gatos» → «Proyecto: gatos»
function identidad(texto) {
  const [tipo, ...resto] = texto.split(":");
  return `${t("panel.identidad_" + tipo)}: ${resto.join(":")}`;
}

function tile(etiqueta, valor, detalle = "") {
  return `<div class="tile"><span class="tile-etiqueta">${esc(etiqueta)}</span>
    <strong class="tile-valor">${esc(valor)}</strong>${detalle ? `<span class="tile-detalle">${esc(detalle)}</span>` : ""}</div>`;
}

function medidorDisco(d, ocupadoProyectos) {
  const usado = d.total - d.libre;
  const fraccion = d.total ? usado / d.total : 0;
  const nivel = fraccion >= 0.9 ? "peligro" : fraccion >= 0.75 ? "aviso" : "normal";
  const porcentaje = Math.round(fraccion * 100);
  return `<div class="medidor-caja">
    <div class="medidor-texto"><span>${esc(t("panel.disco"))}</span>
      <strong>${esc(t("panel.disco_uso", { usado: tamano(usado), total: tamano(d.total), porcentaje }))}</strong></div>
    <div class="medidor medidor-${nivel}" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${porcentaje}"
         aria-label="${esc(t("panel.disco"))}"><span style="width:${Math.max(porcentaje, 1)}%"></span></div>
    <p class="ayuda">${esc(t("panel.disco_detalle", { libre: tamano(d.libre), proyectos: tamano(ocupadoProyectos) }))}
      ${nivel !== "normal" ? `<strong class="texto-${nivel}">${esc(t("panel.disco_aviso"))}</strong>` : ""}</p>
  </div>`;
}

function listaProyectos(titulo, proyectos, columna, vacio) {
  const filas = proyectos.map((p) => `<tr data-id="${p.id}">
      <td><strong>${esc(p.nombre)}</strong><br><span class="ayuda">${esc(p.grupo_nombre ?? "")}</span></td>
      <td class="num sin-salto">${esc(columna(p))}</td>
      <td class="acciones">${enlaceIcono(`#/proyecto/${p.id}`, "abrir", t("docente.abrir_proyecto"))}${p.tiene_instrucciones ? botonIcono("instrucciones", "instrucciones", t("instrucciones.ver")) : ""}</td>
    </tr>`).join("");
  return `<section class="tarjeta lista-panel"><h2>${esc(titulo)}</h2>${proyectos.length
    ? `<div class="tabla-desplazable"><table class="tabla compacta"><tbody>${filas}</tbody></table></div>`
    : `<p class="vacio">${esc(vacio)}</p>`}</section>`;
}

function contenido(d) {
  const r = d.recursos;
  const tiles = [
    tile(t("docente.grupos"), numero(d.grupos), t("panel.activos_n", { n: d.grupos_activos })),
    tile(t("admin.proyectos"), numero(d.proyectos), t("panel.archivados_n", { n: d.proyectos_archivados })),
    tile(t("panel.conectados_ahora"), numero(d.proyectos_con_sesion), t("panel.proyectos_con_sesion")),
    tile(t("panel.recursos"), numero(r.textos + r.imagenes + r.audios + r.numeros), resumenRecursos(r)),
  ];
  const global = d.rol === "admin" && !d.centro;
  if (d.centro || d.rol === "admin") {
    tiles.unshift(tile(t("panel.docentes"), numero(d.docentes), t("panel.conectados_n", { n: d.docentes_con_sesion })));
  }
  if (global) tiles.push(tile(t("panel.intentos_fallidos"), numero(d.intentos_fallidos_24h), t("panel.ultimas_24h")));
  const sinActividad = t("panel.sin_actividad", { dias: d.dias_inactivo });
  const partes = [`<div class="tiles">${tiles.join("")}</div>`];
  if (global) {
    partes.push(`<section class="tarjeta">${medidorDisco(d.disco, r.bytes)}</section>`);
  } else if (d.centro) {
    const cuota = d.centro.cuota_centro_mb * 1024 * 1024;
    const f = cuota ? Math.min(1, d.centro.ocupado / cuota) : 0;
    const nivel = f >= 0.9 ? "peligro" : f >= 0.75 ? "aviso" : "normal";
    partes.push(`<section class="tarjeta"><div class="medidor-caja">
      <div class="medidor-texto"><span>${esc(t("centros.uso_centro", { nombre: d.centro.nombre }))}</span>
        <strong>${esc(cuota ? t("centros.uso_de", { usado: tamano(d.centro.ocupado), cuota: tamano(cuota) }) : t("centros.uso_sin_limite", { usado: tamano(d.centro.ocupado) }))}</strong></div>
      ${cuota ? `<div class="medidor medidor-${nivel}" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(f * 100)}"
        aria-label="${esc(t("centros.uso"))}"><span style="width:${Math.max(f * 100, 1).toFixed(1)}%"></span></div>` : ""}</div></section>`);
  }
  partes.push(`<div class="rejilla-paneles">
    ${listaProyectos(t("panel.actividad_reciente"), d.actividad_reciente, (p) => fechaHora(p.ultimo_acceso), t("panel.sin_actividad_reciente"))}
    ${listaProyectos(`${sinActividad} (${numero(d.num_sin_actividad)})`, d.sin_actividad,
      (p) => (p.ultimo_acceso ? fechaHora(p.ultimo_acceso) : t("panel.nunca")), t("panel.todos_activos"))}
    ${listaProyectos(t("panel.mas_espacio"), d.mas_pesados, (p) => tamano(p.recursos.bytes), t("panel.sin_datos"))}
    ${global ? `<section class="tarjeta lista-panel"><h2>${esc(t("panel.fallos_por_cuenta"))}</h2>${
      d.identidades_con_fallos.length
        ? `<div class="tabla-desplazable"><table class="tabla compacta"><tbody>${d.identidades_con_fallos.map((f) =>
          `<tr><td>${esc(identidad(f.identidad))}</td><td class="num">${numero(f.fallos)}</td></tr>`).join("")}</tbody></table></div>`
        : `<p class="vacio">${esc(t("panel.sin_fallos"))}</p>`}</section>` : ""}
  </div>`);
  return partes.join("");
}

export async function vistaPanel() {
  const v = html(`
    <div class="barra-titulo">
      <h1 data-i18n="panel.titulo"></h1>
      <span class="ayuda" id="panel-hora"></span>
    </div>
    <div id="panel-centro"></div>
    <div id="panel-cola"></div>
    <div id="panel-cuerpo"><p class="cargando" data-i18n="comun.cargando"></p></div>`);
  const cuerpo = v.querySelector("#panel-cuerpo");
  const hora = v.querySelector("#panel-hora");
  let datos = null;
  let centroId = sessionStorage.getItem("emml-panel-centro") ?? "";

  // El administrador con varios centros elige ver toda la instalación o un centro.
  if (estado.sesion.usuario.rol === "admin") {
    const centros = await api.get("/api/centros").catch(() => []);
    if (centros.length > 1) {
      if (!centros.some((c) => String(c.id) === centroId)) centroId = "";
      const selector = html(`<label class="selector-centro"><span>${esc(t("centros.centro"))}</span><select>
        <option value="">${esc(t("centros.todos"))}</option>
        ${centros.map((c) => `<option value="${c.id}" ${String(c.id) === centroId ? "selected" : ""}>${esc(c.nombre)}</option>`).join("")}
        </select></label>`).firstElementChild;
      selector.querySelector("select").addEventListener("change", (ev) => {
        centroId = ev.target.value;
        sessionStorage.setItem("emml-panel-centro", centroId);
        pintar().catch(avisoError);
      });
      v.querySelector("#panel-centro").append(selector);
    } else centroId = "";
  }

  async function pintar() {
    datos = await api.get(`/api/panel${centroId ? `?centro_id=${centroId}` : ""}`);
    cuerpo.replaceChildren(html(contenido(datos)));
    hora.textContent = t("panel.actualizado", { hora: new Date().toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit" }) });
  }

  cuerpo.addEventListener("click", (ev) => {
    if (ev.target.closest("[data-accion]")?.dataset.accion !== "instrucciones") return;
    const id = Number(ev.target.closest("tr").dataset.id);
    const todos = [...datos.actividad_reciente, ...datos.sin_actividad, ...datos.mas_pesados];
    const p = todos.find((x) => x.id === id);
    if (p) instruccionesDocente(p, pintar).catch(avisoError);
  });

  // La cola se actualiza por su cuenta, más a menudo que el resto del panel.
  const [cola] = await Promise.all([seccionCola(), pintar().catch(avisoError)]);
  v.querySelector("#panel-cola").replaceWith(cola);
  const temporizador = setInterval(() => {
    if (!cuerpo.isConnected) return clearInterval(temporizador);
    if (document.hidden || document.getElementById("dialogo").open) return;
    pintar().catch(() => {});
  }, INTERVALO);
  return v;
}
