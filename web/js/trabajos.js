// Trabajos de la cola: tarjeta con el progreso de un entrenamiento, acciones (pausar,
// reanudar, cancelar) y la lista de la cola que ven docentes y administración en el panel.
import { api } from "./api.js";
import { estado } from "./app.js";
import { idioma, t } from "./i18n.js";
import { botonIcono } from "./iconos.js";
import { paginar } from "./listado.js";
import { aviso, avisoError, dialogo, duracion, esc, hora, html } from "./ui.js";

export const ACTIVOS = new Set(["en_cola", "ejecutando", "pausando", "pausado", "cancelando"]);
const EN_MARCHA = new Set(["ejecutando", "pausando", "cancelando"]);

// Texto con la situación del trabajo: «Empezará hacia las 10:42 (2.º en la cola)», «Faltan unos 30 s»…
export function textoSituacion(tr) {
  if (tr.estado === "en_cola") {
    const espera = tr.segundos_espera ?? 0;
    const cuando = espera < 15 ? t("trabajo.empieza_ya") : t("trabajo.empieza_en", { tiempo: duracion(espera) });
    return `${cuando} · ${t("trabajo.posicion", { n: tr.posicion ?? 1 })} · ${t("trabajo.durara", { tiempo: duracion(tr.duracion_estimada) })}`;
  }
  if (EN_MARCHA.has(tr.estado)) {
    const falta = tr.segundos_restantes;
    const partes = [t("trabajo.llevas", { tiempo: duracion(tr.segundos, { aproximada: false }) })];
    if (falta != null && tr.estado === "ejecutando") partes.push(t("trabajo.faltan", { tiempo: duracion(falta) }));
    return partes.join(" · ");
  }
  if (tr.estado === "pausado") return t("trabajo.pausado_en", { porcentaje: Math.round(tr.progreso * 100) });
  if (tr.estado === "terminado") return t("trabajo.terminado_en", { tiempo: duracion(tr.segundos, { aproximada: false }) });
  return tr.mensaje || "";
}

export function etiquetaEstado(estado) {
  return `<span class="estado estado-${esc(estado)}">${esc(t("estado_trabajo." + estado))}</span>`;
}

export function barraProgreso(tr) {
  const porcentaje = Math.round(tr.progreso * 100);
  const indeterminada = tr.estado === "ejecutando" && porcentaje === 0;
  return `<div class="medidor progreso-trabajo${indeterminada ? " indeterminado" : ""}${tr.estado === "pausado" ? " en-pausa" : ""}"
    role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${porcentaje}" aria-label="${esc(t("trabajo.progreso"))}">
    <span style="width:${Math.max(porcentaje, 1)}%"></span></div>`;
}

// Botones de acción según el estado. Los atributos data-accion los recoge atenderAcciones().
export function botonesTrabajo(tr) {
  const b = [];
  if (tr.estado === "en_cola" || (tr.estado === "ejecutando" && tr.pausable)) b.push(botonIcono("pausar", "pausar", t("trabajo.pausar")));
  if (tr.estado === "pausado") b.push(botonIcono("reanudar", "reanudar", t("trabajo.reanudar")));
  if (["en_cola", "ejecutando", "pausando", "pausado"].includes(tr.estado)) {
    b.push(botonIcono("cancelar", "detener", t("trabajo.cancelar"), { peligro: true }));
  }
  return b.join("");
}

// Ejecuta la acción pedida sobre un trabajo y avisa del resultado. Devuelve el trabajo actualizado o null.
export async function accionTrabajo(accion, tr) {
  if (accion === "cancelar") {
    const ok = await dialogo({ titulo: t("trabajo.cancelar_titulo"), cuerpo: `<p>${esc(t("trabajo.cancelar_texto"))}</p>`,
      aceptar: "trabajo.cancelar", peligro: true, cancelar: "trabajo.seguir" });
    if (!ok) return null;
  }
  try {
    const nuevo = await api.post(`/api/trabajos/${tr.id}/${accion}`);
    aviso(t(`trabajo.aviso_${accion}_${nuevo.estado}`, { proyecto: tr.proyecto_nombre }));
    return nuevo;
  } catch (e) {
    avisoError(e);
    return null;
  }
}

// Repite `funcion` cada `ms` mientras el nodo siga en la página. Pausa con la pestaña oculta o un diálogo abierto.
export function repetir(nodo, ms, funcion) {
  const temporizador = setInterval(() => {
    if (!nodo.isConnected) return clearInterval(temporizador);
    if (document.hidden || document.getElementById("dialogo").open) return;
    funcion().catch(() => {});
  }, ms);
  return () => clearInterval(temporizador);
}

// --- Cola en el panel (docentes y administración) ------------------------------------------

function filaCola(tr, conCentro) {
  const proyecto = tr.proyecto_id
    ? `<a href="#/proyecto/${tr.proyecto_id}/modelo">${esc(tr.proyecto_nombre)}</a>`
    : `<em>${esc(t("trabajo.prueba_modulo"))}</em>`;
  const situacion = ACTIVOS.has(tr.estado) ? textoSituacion(tr) : (tr.terminado ? hora(tr.terminado) : "");
  return `<tr data-id="${tr.id}">
    <td>${proyecto}<br><span class="ayuda">${esc(tr.modulo_nombre)}</span></td>
    ${conCentro ? `<td class="celda-centro">${esc(tr.centro_nombre)}</td>` : ""}<td class="celda-grupo">${esc(tr.grupo_nombre)}</td>
    <td>${etiquetaEstado(tr.estado)}</td>
    <td class="celda-progreso" data-orden="${tr.progreso}">${ACTIVOS.has(tr.estado) ? barraProgreso(tr) : ""}<span class="ayuda">${esc(situacion)}</span></td>
    <td class="acciones">${tr.proyecto_id ? botonesTrabajo(tr) : ""}</td>
  </tr>`;
}

export async function seccionCola() {
  const seccion = html(`<section class="tarjeta lista-panel ancho-completo-rejilla" id="seccion-cola">
      <div class="barra-titulo"><h2>${esc(t("panel.cola"))}</h2><span class="ayuda" id="cola-resumen"></span></div>
      <div id="cola-cuerpo"><p class="cargando">${esc(t("comun.cargando"))}</p></div>
    </section>`).firstElementChild;
  const cuerpo = seccion.querySelector("#cola-cuerpo");
  const resumen = seccion.querySelector("#cola-resumen");
  // La administración y la dirección ven también el centro de cada proyecto.
  const conCentro = ["admin", "director"].includes(estado.sesion.usuario.rol);
  let datos = null;
  let ultimaTecla = 0;

  async function pintar() {
    datos = await api.get(`/api/cola?idioma=${idioma()}`);
    resumen.textContent = t("panel.cola_resumen", { marcha: datos.en_marcha, trabajadores: datos.trabajadores, cola: datos.en_cola });
    cuerpo.innerHTML = datos.trabajos.length
      ? `<div class="tabla-desplazable"><table class="tabla compacta tabla-cola"><thead><tr>
          <th>${esc(t("panel.identidad_proyecto"))}</th>${conCentro ? `<th>${esc(t("centros.centro"))}</th>` : ""}
          <th>${esc(t("admin.grupo"))}</th><th>${esc(t("admin.estado"))}</th><th>${esc(t("trabajo.progreso"))}</th><th class="acciones"></th>
        </tr></thead><tbody>${datos.trabajos.map((tr) => filaCola(tr, conCentro)).join("")}</tbody></table></div>`
      : `<p class="vacio">${esc(t("panel.cola_vacia"))}</p>`;
    if (datos.trabajos.length) paginar(cuerpo.querySelector("table"), { clave: "panel-cola" });
  }

  // Repintar mientras se escribe en la búsqueda o con el desplegable abierto perdería lo que se está haciendo.
  cuerpo.addEventListener("input", (ev) => { if (ev.target.type === "search") ultimaTecla = Date.now(); });
  cuerpo.addEventListener("change", (ev) => { if (ev.target.tagName === "SELECT") ev.target.blur(); });
  const ocupado = () => Date.now() - ultimaTecla < 500 || (document.activeElement?.tagName === "SELECT" && cuerpo.contains(document.activeElement));

  cuerpo.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const tr = datos.trabajos.find((x) => x.id === Number(boton.closest("tr").dataset.id));
    if (tr && await accionTrabajo(boton.dataset.accion, tr)) await pintar().catch(avisoError);
  });

  await pintar().catch(avisoError);
  // Más a menudo mientras hay trabajos activos.
  let ultima = 0;
  repetir(seccion, 3000, async () => {
    if (ocupado()) return;
    const activos = datos?.trabajos.some((x) => ACTIVOS.has(x.estado));
    if (!activos && Date.now() - ultima < 15000) return;
    ultima = Date.now();
    await pintar();
  });
  return seccion;
}
