// Paso 4 «Descargas»: llevar un modelo a TurboWarp, App Inventor, una placa, Python o una página web.
// Cada destino es una tarjeta con sus opciones, sus instrucciones (Markdown) y el botón de descargar.
import { api } from "../api.js";
import { idioma, t } from "../i18n.js";
import { cuerpoInstrucciones } from "../instrucciones.js";
import { botonIcono } from "../iconos.js";
import { descargarConProgreso } from "../progreso.js";
import { aviso, avisoError, dialogo, esc, fechaHora, html, tamano } from "../ui.js";

const SONDEO_COMPILACIONES = 3000;

const claveEleccion = (pid) => `descargas-modelo-${pid}`;
const numero = (n) => Number(n).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 0 });

export function elegirModeloParaDescargar(pid, mid) {
  sessionStorage.setItem(claveEleccion(pid), String(mid));
}

function nombreModelo(m) {
  const exactitud = m.metricas?.exactitud == null ? "" : ` · ${numero(m.metricas.exactitud * 100)} %`;
  return `${m.nombre} (${m.modulo_nombre}${exactitud})`;
}

// Lo que falta en el servidor para compilar, en una frase.
export function textoFaltas(faltas) {
  if (!faltas?.length) return "";
  if (faltas[0].tipo === "servicio") return t("descargas.compilar_sin_servicio");
  if (faltas[0].tipo === "limite") return t("descargas.compilar_limite", { n: faltas[0].nombre });
  return t("descargas.compilar_falta", { lista: faltas.map((f) => f.nombre).join(", ") });
}

// Campo de una opción del exportador. Las que no admiten elección (un solo valor) no se muestran.
// La opción de comprobar la compilación se desactiva (con el motivo) si el servidor no puede.
function campoOpcion(d, o, compilar) {
  const id = `o-${d.destino}-${o.nombre}`;
  let ayuda = o.ayuda ? `<span class="ayuda">${esc(o.ayuda)}</span>` : "";
  if (o.tipo === "booleano") {
    let desactivada = false;
    if (o.herramienta === "compilar") {
      const faltas = compilar?.activo ? (compilar.destinos?.[d.destino] ?? []) : [{ tipo: "servicio" }];
      if (faltas.length) {
        desactivada = true;
        ayuda = `<span class="ayuda texto-aviso">${esc(textoFaltas(faltas))}</span>`;
      }
    }
    return `<label class="casilla"><input type="checkbox" name="${esc(o.nombre)}" ${o.defecto && !desactivada ? "checked" : ""}
      ${desactivada ? "disabled" : ""}><span>${esc(o.etiqueta)}</span></label>${ayuda}`;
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
    valores[o.nombre] = o.tipo === "booleano" ? campo.checked && !campo.disabled : campo.value;
  }
  return valores;
}

function tarjetaDestino(d, compilar) {
  const opciones = d.opciones.map((o) => campoOpcion(d, o, compilar)).filter(Boolean).join("");
  return `<article class="tarjeta destino" data-destino="${esc(d.destino)}">
    <h3>${esc(d.nombre)} <span class="etiqueta">.${esc(d.extension)}</span></h3>
    <p>${esc(d.descripcion)}</p>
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
    <div id="d-destinos" class="rejilla-destinos" aria-live="polite"></div>
    <div id="d-compilaciones" class="compilaciones" hidden></div>`;
  const lista = caja.querySelector("#d-destinos");
  const cajaCompilaciones = caja.querySelector("#d-compilaciones");
  let info = null;
  let temporizador = null;

  // Comprobaciones de compilación del proyecto (las hace el servicio de compilación, en su cola).
  const ESTADOS = { en_cola: "descargas.compilacion_en_cola", compilando: "descargas.compilacion_compilando",
    correcta: "descargas.compilacion_correcta", fallida: "descargas.compilacion_fallida", cancelada: "descargas.compilacion_cancelada" };
  async function cargarCompilaciones() {
    clearTimeout(temporizador);
    if (!cajaCompilaciones.isConnected && temporizador) return; // se ha salido de la página
    let r;
    try { r = await api.get(`${base}/compilaciones`); } catch { return; }
    const filas = r.compilaciones;
    cajaCompilaciones.hidden = !filas.length;
    cajaCompilaciones.innerHTML = filas.length ? `<h3>${esc(t("descargas.compilaciones"))}</h3>
      ${r.servicio_activo ? "" : `<p class="texto-aviso">${esc(t("descargas.compilar_sin_servicio"))}</p>`}
      <div class="tabla-desplazable"><table class="tabla"><thead><tr><th>${esc(t("descargas.modelo"))}</th>
        <th>${esc(t("descargas.placa"))}</th><th>${esc(t("descargas.pedida"))}</th><th>${esc(t("descargas.estado"))}</th>
        <th><span class="oculto-visual">${esc(t("descargas.acciones"))}</span></th></tr></thead><tbody>
      ${filas.map((c) => `<tr data-id="${c.id}">
        <td>${esc(c.modelo)}</td><td>${esc(c.placa || c.fqbn)}</td><td>${esc(fechaHora(c.creado))}</td>
        <td class="estado-compilacion-${esc(c.estado)}">${esc(t(ESTADOS[c.estado] ?? c.estado, { n: c.posicion ?? "" }))}
          ${c.resumen ? `<pre class="resumen-compilacion">${esc(c.resumen)}</pre>` : ""}</td>
        <td class="acciones">${c.con_informe ? botonIcono("informe", "instrucciones", t("descargas.ver_informe")) : ""}
          ${["en_cola", "compilando"].includes(c.estado)
            ? botonIcono("cancelar", "detener", t("descargas.cancelar_compilacion"), { peligro: true })
            : botonIcono("borrar", "borrar", t("descargas.borrar_compilacion"), { peligro: true })}</td></tr>`).join("")}
      </tbody></table></div>` : "";
    if (filas.some((c) => ["en_cola", "compilando"].includes(c.estado))) {
      temporizador = setTimeout(cargarCompilaciones, SONDEO_COMPILACIONES);
    }
    // Avisa de las que acaban de terminar.
    for (const c of filas) {
      const antes = vistos.get(c.id);
      if (antes && ["en_cola", "compilando"].includes(antes) && ["correcta", "fallida"].includes(c.estado)) {
        aviso(t(c.estado === "correcta" ? "descargas.aviso_compila" : "descargas.aviso_no_compila", { placa: c.placa }),
          c.estado === "correcta" ? "info" : "error");
      }
      vistos.set(c.id, c.estado);
    }
  }
  const vistos = new Map();

  cajaCompilaciones.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const id = Number(boton.closest("tr").dataset.id);
    try {
      if (boton.dataset.accion === "informe") {
        const r = await fetch(`${base}/compilaciones/${id}/informe`, { credentials: "same-origin" });
        if (!r.ok) throw { clave: "error.inesperado" };
        const pre = document.createElement("pre");
        pre.className = "informe-compilacion";
        pre.textContent = await r.text();
        await dialogo({ titulo: t("descargas.informe_titulo"), cuerpo: pre, aceptar: "comun.cerrar", cancelar: null, ancho: true });
        return;
      }
      const r = await api.delete(`${base}/compilaciones/${id}`);
      aviso(t(r.estado === "borrada" ? "descargas.compilacion_borrada" : "descargas.compilacion_cancelada_aviso"));
      await cargarCompilaciones();
    } catch (e) { avisoError(e); }
  });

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
    lista.innerHTML = info.destinos.length ? info.destinos.map((d) => tarjetaDestino(d, info.compilar)).join("")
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
      const { blob, nombre, cabeceras } = await descargarConProgreso(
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
      if (cabeceras.get("x-compilacion")) {
        aviso(t("descargas.compilacion_encolada"));
        await cargarCompilaciones();
      } else if (cabeceras.get("x-compilacion-falta")) {
        let faltas = [];
        try { faltas = JSON.parse(decodeURIComponent(cabeceras.get("x-compilacion-falta"))); } catch { /* vacío */ }
        aviso(t("descargas.no_se_comprueba", { motivo: textoFaltas(faltas) }), "error");
      }
    } catch (e) { avisoError(e); } finally { boton.disabled = false; }
  });

  await cargar();
  await cargarCompilaciones();
  return v;
}
