// Paso 4 «Descargas»: llevar un modelo a TurboWarp, App Inventor, una placa, Python o una página web.
// Cada destino es una tarjeta con sus opciones, sus instrucciones (Markdown) y el botón de descargar.
import { api } from "../api.js";
import { idioma, t } from "../i18n.js";
import { dibujoExportador } from "../iconos.js";
import { cuerpoInstrucciones } from "../instrucciones.js";
import { descargarConProgreso } from "../progreso.js";
import { aviso, avisoError, dialogo, esc, html, tamano } from "../ui.js";

const claveEleccion = (pid) => `descargas-modelo-${pid}`;
const numero = (n) => Number(n).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 0 });

export function elegirModeloParaDescargar(pid, mid) {
  sessionStorage.setItem(claveEleccion(pid), String(mid));
}

function nombreModelo(m) {
  const exactitud = m.metricas?.exactitud == null ? "" : ` · ${numero(m.metricas.exactitud * 100)} %`;
  return `${m.nombre} (${m.modulo_nombre}${exactitud})`;
}

// Campo de una opción del exportador. Las que no admiten elección (un solo valor) no se muestran.
function campoOpcion(d, o) {
  const id = `o-${d.destino}-${o.nombre}`;
  const ayuda = o.ayuda ? `<span class="ayuda">${esc(o.ayuda)}</span>` : "";
  if (o.tipo === "booleano") {
    return `<label class="casilla"><input type="checkbox" name="${esc(o.nombre)}" ${o.defecto ? "checked" : ""}>
      <span>${esc(o.etiqueta)}</span></label>${ayuda}`;
  }
  if (o.tipo === "opcion") {
    if (o.opciones.length < 2) return "";
    const defecto = o.opciones.some((x) => x.valor === o.defecto) ? o.defecto : o.opciones[0].valor;
    return `<label for="${id}" class="etiqueta-campo">${esc(o.etiqueta)}</label>
      <select id="${id}" name="${esc(o.nombre)}">${o.opciones.map((x) => `<option value="${esc(x.valor)}"
        ${x.valor === defecto ? "selected" : ""}>${esc(x.etiqueta)}</option>`).join("")}</select>${ayuda}`;
  }
  return `<label for="${id}" class="etiqueta-campo">${esc(o.etiqueta)}</label>
    <input id="${id}" name="${esc(o.nombre)}" maxlength="200" value="${esc(o.defecto)}">${ayuda}`;
}

function valoresOpciones(tarjeta, d) {
  const valores = {};
  for (const o of d.opciones) {
    const campo = tarjeta.querySelector(`[name="${CSS.escape(o.nombre)}"]`);
    if (!campo) {
      if (o.tipo === "opcion" && o.opciones.length === 1) valores[o.nombre] = o.opciones[0].valor;
      continue;
    }
    valores[o.nombre] = o.tipo === "booleano" ? campo.checked : campo.value;
  }
  return valores;
}

function etiquetaExperimental(d) {
  return d.experimental ? ` <span class="etiqueta etiqueta-experimental" title="${esc(t("experimental.ayuda"))}">${esc(t("experimental.etiqueta"))}</span>` : "";
}

function tarjetaDestino(d) {
  const opciones = d.opciones.map((o) => campoOpcion(d, o)).filter(Boolean).join("");
  return `<article class="tarjeta destino" data-destino="${esc(d.destino)}">
    <h3>${dibujoExportador(d.exportador, d.destino, 32)} ${esc(d.nombre)} <span class="version-modulo">v${esc(d.version)}</span> <span class="etiqueta">.${esc(d.extension)}</span>${etiquetaExperimental(d)}</h3>
    <p>${esc(d.descripcion)}</p>
    ${d.experimental ? `<p class="texto-aviso">${esc(t("experimental.aviso_destino"))}</p>` : ""}
    ${opciones ? `<form class="opciones-destino">${opciones}</form>` : ""}
    <div class="botonera">
      <button type="button" data-accion="descargar">${esc(t("descargas.descargar"))}</button>
      ${d.tiene_instrucciones ? `<button type="button" class="secundario" data-accion="instrucciones">${esc(t("descargas.instrucciones"))}</button>` : ""}
    </div></article>`;
}

export async function vistaDescargas(proyecto) {
  const base = `/api/proyectos/${proyecto.id}`;
  const modelos = await api.get(`${base}/modelos?idioma=${idioma()}`);
  const v = html(`<section class="tarjeta" id="caja-descargas"></section>`);
  const caja = v.querySelector("#caja-descargas");
  if (!modelos.length) {
    const enlace = location.hash.replace(/\/descargas$/, "/modelo");
    caja.innerHTML = `<h2>${esc(t("descargas.titulo"))}</h2><p class="vacio">${esc(t("descargas.sin_modelos"))}</p>
      <a href="${esc(enlace)}" class="enlace-paso">${esc(t("pruebas.ir_a_modelo"))} →</a>`;
    return v;
  }
  let elegido = Number(sessionStorage.getItem(claveEleccion(proyecto.id)));
  if (!modelos.some((m) => m.id === elegido)) elegido = modelos[0].id;

  caja.innerHTML = `<h2>${esc(t("descargas.titulo"))}</h2>
    <p class="ayuda">${esc(t("descargas.ayuda"))}</p>
    <label for="d-modelo" class="etiqueta-campo">${esc(t("descargas.modelo"))}</label>
    <select id="d-modelo">${modelos.map((m) => `<option value="${m.id}" ${m.id === elegido ? "selected" : ""}>${esc(nombreModelo(m))}</option>`).join("")}</select>
    <div id="d-destinos" class="rejilla-destinos" aria-live="polite"></div>`;
  const lista = caja.querySelector("#d-destinos");
  let info = null;

  async function cargar() {
    lista.innerHTML = `<p class="ayuda">${esc(t("comun.cargando"))}</p>`;
    try {
      info = await api.get(`${base}/modelos/${elegido}/descargas?idioma=${idioma()}`);
    } catch (e) {
      lista.innerHTML = "";
      avisoError(e);
      return;
    }
    if (!info.disponible) {
      lista.innerHTML = `<p class="texto-aviso">${esc(t("descargas.modulo_no_disponible"))}</p>`;
      return;
    }
    lista.innerHTML = info.destinos.length ? info.destinos.map((d) => tarjetaDestino(d)).join("")
      : `<p class="vacio">${esc(t("descargas.sin_destinos"))}</p>`;
  }

  caja.querySelector("#d-modelo").addEventListener("change", (e) => {
    elegido = Number(e.target.value);
    elegirModeloParaDescargar(proyecto.id, elegido);
    cargar();
  });

  lista.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const tarjeta = boton.closest("[data-destino]");
    const d = info.destinos.find((x) => x.destino === tarjeta.dataset.destino);
    if (boton.dataset.accion === "instrucciones") {
      try {
        const r = await api.get(`/api/exportadores/${encodeURIComponent(d.exportador)}/instrucciones?destino=${encodeURIComponent(d.destino)}&idioma=${idioma()}`);
        await dialogo({ titulo: r.nombre, cuerpo: cuerpoInstrucciones(r.markdown), aceptar: "comun.cerrar", cancelar: null, ancho: true });
      } catch (e) { avisoError(e); }
      return;
    }
    boton.disabled = true;
    const modelo = modelos.find((m) => m.id === elegido);
    try {
      const opciones = encodeURIComponent(JSON.stringify(valoresOpciones(tarjeta, d)));
      const { blob, nombre } = await descargarConProgreso(
        `${base}/modelos/${elegido}/descargar/${encodeURIComponent(d.destino)}?opciones=${opciones}&idioma=${idioma()}`,
        t("descargas.titulo_progreso", { modelo: modelo.nombre, destino: d.nombre }),
        { preparando: "descargas.fase_preparando", empaquetando: "descargas.fase_empaquetando" },
        "descargas.fase_preparando");
      const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: nombre ?? `${modelo.nombre}.${d.extension}` });
      document.body.append(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(enlace.href), 10_000);
      aviso(t("descargas.descargado", { destino: d.nombre, tamano: tamano(blob.size) }));
    } catch (e) { avisoError(e); } finally { boton.disabled = false; }
  });

  await cargar();
  return v;
}
