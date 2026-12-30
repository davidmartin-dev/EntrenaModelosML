// Paso 2 «Generar modelo»: elegir algoritmo y parámetros, seguir el entrenamiento en la cola
// (pausar, reanudar, cancelar) y consultar el registro de modelos del proyecto con su ficha.
import { api } from "../api.js";
import { idioma, t } from "../i18n.js";
import { visorGraficos } from "../graficos.js";
import { botonIcono, dibujoAlgoritmo } from "../iconos.js";
import { paginar } from "../listado.js";
import { cuerpoInstrucciones } from "../instrucciones.js";
import { elegirModeloParaDescargar } from "./descargas.js";
import { elegirModeloParaProbar } from "./pruebas.js";
import { ACTIVOS, accionTrabajo, barraProgreso, botonesTrabajo, etiquetaEstado, repetir, textoSituacion } from "../trabajos.js";
import { aviso, avisoError, dialogo, duracion, esc, fechaHora, html, tamano } from "../ui.js";

const INTERVALO = 2000;
const numero = (n, decimales = 0) => Number(n).toLocaleString(document.documentElement.lang, { maximumFractionDigits: decimales });
const porcentaje = (x) => (x == null ? "—" : `${numero(x * 100, 0)} %`);

// --- Formulario de parámetros generado a partir del manifiesto ----------------------------

function campoParametro(p, valor) {
  const id = `param-${p.nombre}`;
  const ayuda = p.ayuda ? `<span class="ayuda">${esc(p.ayuda)}</span>` : "";
  const clase = `campo-parametro${p.avanzado ? " avanzado" : ""}`;
  if (p.tipo === "booleano") {
    return `<label class="${clase} casilla"><input type="checkbox" id="${id}" name="${esc(p.nombre)}" ${valor ? "checked" : ""}>
      <span>${esc(p.etiqueta)}</span>${ayuda}</label>`;
  }
  let control;
  if (p.tipo === "opcion") {
    control = `<select id="${id}" name="${esc(p.nombre)}">${p.opciones.map((o) =>
      `<option value="${esc(o.valor)}" ${o.valor === valor ? "selected" : ""}>${esc(o.etiqueta)}</option>`).join("")}</select>`;
  } else {
    const paso = p.tipo === "entero" ? 1 : (p.paso ?? "any");
    control = `<input type="number" id="${id}" name="${esc(p.nombre)}" value="${esc(valor)}" step="${paso}"
      ${p.min != null ? `min="${p.min}"` : ""} ${p.max != null ? `max="${p.max}"` : ""} required>`;
  }
  return `<label class="${clase}" for="${id}"><span class="etiqueta-campo">${esc(p.etiqueta)}</span>${control}${ayuda}</label>`;
}

function leerParametros(formulario, algoritmo) {
  const valores = {};
  for (const p of algoritmo.parametros) {
    const el = formulario.elements[p.nombre];
    if (!el) continue;
    if (p.tipo === "booleano") valores[p.nombre] = el.checked;
    else if (p.tipo === "entero") valores[p.nombre] = el.value === "" ? null : Number.parseInt(el.value, 10);
    else if (p.tipo === "real") valores[p.nombre] = el.value === "" ? null : Number(el.value);
    else valores[p.nombre] = el.value;
  }
  return valores;
}

// --- Ficha del modelo --------------------------------------------------------------------

function barrasPorClase(metricas) {
  return `<ul class="barras-clase">${metricas.por_clase.map((c) => {
    const v = c.exactitud ?? 0;
    return `<li title="${esc(t("modelo.acierta_n_de", { clase: c.clase, aciertos: Math.round(v * c.ejemplos), total: c.ejemplos }))}">
      <span class="barra-nombre">${esc(c.clase)}</span>
      <span class="barra-pista"><span class="barra-valor" style="width:${Math.max(v * 100, 0.5)}%"></span></span>
      <span class="barra-cifra">${esc(porcentaje(c.exactitud))}</span></li>`;
  }).join("")}</ul>`;
}

// Matriz de confusión: filas = clase real, columnas = lo que dijo el modelo. Un solo tono, más intenso cuanto
// mayor es la parte de la fila; la cifra va siempre escrita.
function matrizConfusion(metricas, clases) {
  const m = metricas.matriz;
  const cabecera = clases.map((c) => `<th scope="col" title="${esc(c)}">${esc(c)}</th>`).join("");
  const filas = m.map((fila, i) => {
    const total = fila.reduce((a, b) => a + b, 0) || 1;
    return `<tr><th scope="row" title="${esc(clases[i])}">${esc(clases[i])}</th>${fila.map((n, j) => {
      const f = n / total;
      const titulo = t("modelo.celda_matriz", { n, real: clases[i], predicha: clases[j] });
      return `<td class="${i === j ? "diagonal" : ""}${f > 0.55 ? " intensa" : ""}" style="--f:${Math.round(f * 100)}%"
        title="${esc(titulo)}">${numero(n)}</td>`;
    }).join("")}</tr>`;
  }).join("");
  return `<div class="tabla-desplazable"><table class="matriz">
    <caption>${esc(t("modelo.matriz_explicacion"))}</caption>
    <thead><tr><td class="esquina">${esc(t("modelo.real_predicha"))}</td>${cabecera}</tr></thead><tbody>${filas}</tbody></table></div>`;
}

function textoParametros(modelo, algoritmo) {
  const definiciones = Object.fromEntries((algoritmo?.parametros ?? []).map((p) => [p.nombre, p]));
  return Object.entries(modelo.parametros).map(([k, v]) => {
    const d = definiciones[k];
    const etiqueta = d?.etiqueta ?? k;
    const valor = d?.tipo === "opcion" ? (d.opciones.find((o) => o.valor === v)?.etiqueta ?? v)
      : d?.tipo === "booleano" ? t(v ? "comun.si" : "comun.no") : v;
    return `<dt>${esc(etiqueta)}</dt><dd>${esc(valor)}</dd>`;
  }).join("");
}

// Árbol de decisión (proyectos de números): preguntas «¿columna ≤ umbral?» con dos ramas.
function dibujoArbol(nodo) {
  const n = (x) => Number(x).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 4 });
  if (!("columna" in nodo)) {
    return `<span class="hoja-arbol">${esc(nodo.clase)}
      <small>${esc(t("modelo.arbol_hoja", { seguridad: porcentaje(nodo.seguridad), n: numero(nodo.ejemplos) }))}${nodo.recortado ? " …" : ""}</small></span>`;
  }
  return `<span class="pregunta-arbol">${esc(t("modelo.arbol_pregunta", { columna: nodo.columna, umbral: n(nodo.umbral) }))}</span>
    <ul>
      <li><span class="rama-arbol">${esc(t("comun.si"))}</span>${dibujoArbol(nodo.si)}</li>
      <li><span class="rama-arbol">${esc(t("comun.no"))}</span>${dibujoArbol(nodo.no)}</li>
    </ul>`;
}

function importancias(lista) {
  const max = Math.max(...lista.map((x) => x.importancia), 1e-9);
  return `<ul class="barras-clase">${lista.map((x) => `<li><span class="barra-nombre">${esc(x.columna)}</span>
    <span class="barra-pista"><span class="barra-valor" style="width:${Math.max(100 * x.importancia / max, 0.5).toFixed(1)}%"></span></span>
    <span class="barra-cifra">${esc(porcentaje(x.importancia))}</span></li>`).join("")}</ul>`;
}

async function verFicha(base, modelo, algoritmos, editable, alCambiar) {
  const m = modelo.metricas;
  const clases = modelo.clases.map((c) => c.nombre);
  const algoritmo = algoritmos.find((a) => a.id === modelo.modulo_id);
  const ejemplos = modelo.clases.reduce((a, c) => a + c.ejemplos, 0);
  const cuerpo = html(`<div class="ficha-modelo">
    <div class="ficha-cabecera">
      <div class="tile"><span class="tile-etiqueta">${esc(t("modelo.exactitud"))}</span>
        <strong class="tile-valor">${esc(porcentaje(m.exactitud))}</strong>
        <span class="tile-detalle">${esc(m.sin_validacion ? t("modelo.sin_validacion") : t("modelo.con_validacion", { n: m.ejemplos_validacion }))}</span></div>
      <dl class="datos-ficha">
        <dt>${esc(t("modelo.algoritmo"))}</dt><dd>${esc(modelo.modulo_nombre)} <span class="ayuda">v${esc(modelo.modulo_version)}</span></dd>
        <dt>${esc(t("modelo.creado"))}</dt><dd>${esc(fechaHora(modelo.creado))} · ${esc(modelo.creado_por)}</dd>
        <dt>${esc(t("modelo.entrenamiento"))}</dt><dd>${esc(duracion(modelo.duracion, { aproximada: false }))}</dd>
        <dt>${esc(t("modelo.ejemplos"))}</dt><dd>${esc(t("modelo.ejemplos_clases", { n: numero(ejemplos), clases: clases.length }))}</dd>
        <dt>${esc(t("modelo.tamano"))}</dt><dd>${esc(tamano(modelo.bytes))}</dd>
        ${m.exactitud_int8 != null ? `<dt>${esc(t("modelo.exactitud_int8"))}</dt><dd>${esc(porcentaje(m.exactitud_int8))}
          ${m.tflite_kb ? `<span class="ayuda">(${esc(tamano(m.tflite_kb * 1024))})</span>` : ""}</dd>` : ""}
        <dt>${esc(t("modelo.destinos"))}</dt><dd>${esc(modelo.destinos.length ? modelo.destinos.map((d) => t("destino." + d)).join(", ") : t("modelo.sin_destinos"))}</dd>
      </dl>
    </div>
    ${m.avisos_modulo?.length ? `<h3>${esc(t("modelo.avisos_modulo"))}</h3>
      <ul class="consejos avisos-modulo">${m.avisos_modulo.map((a) => `<li class="${a.tipo === "info" ? "info" : ""}">${esc(a.texto)}</li>`).join("")}</ul>` : ""}
    <h3>${esc(t("modelo.acierto_por_clase"))}</h3>
    ${barrasPorClase(m)}
    <h3>${esc(t("modelo.matriz"))}</h3>
    ${matrizConfusion(m, clases)}
    <h3>${esc(t("grafico.titulo"))}</h3>
    <div class="hueco-graficos"><button type="button" class="secundario">${esc(t("grafico.ver"))}</button></div>
    ${m.arbol ? `<details><summary>${esc(t("grafico.lista"))}</summary>
      <p class="ayuda">${esc(t("modelo.arbol_ayuda", { profundidad: m.profundidad_real, hojas: m.hojas }))}</p>
      <div class="tabla-desplazable"><ul class="arbol"><li>${dibujoArbol(m.arbol)}</li></ul></div></details>` : ""}
    ${m.importancias?.length ? `<h3>${esc(t("modelo.importancias"))}</h3>
      <p class="ayuda">${esc(t("modelo.importancias_ayuda"))}</p>${importancias(m.importancias)}` : ""}
    ${m.iteraciones ? `<p class="ayuda">${esc(t("modelo.iteraciones", { n: m.iteraciones }))}</p>` : ""}
    <details><summary>${esc(t("modelo.parametros"))}</summary><dl class="datos-ficha">${textoParametros(modelo, algoritmo)}</dl></details>
    <label class="formulario"><span class="etiqueta-campo">${esc(t("modelo.notas"))}</span>
      <textarea name="notas" rows="3" maxlength="5000" ${editable ? "" : "readonly"} placeholder="${esc(t("modelo.notas_ayuda"))}">${esc(modelo.notas)}</textarea></label>
  </div>`);
  // Los de números se dibujan al abrir la ficha; los demás, al pedirlo, porque pueden tardar unos segundos.
  const hueco = cuerpo.querySelector(".hueco-graficos");
  const dibujar = async () => {
    hueco.innerHTML = `<p class="ayuda">${esc(t("grafico.cargando"))}</p>`;
    try {
      hueco.replaceChildren(await visorGraficos(base, modelo));
    } catch (e) {
      hueco.innerHTML = `<p class="texto-aviso">${esc(t(e.clave ?? "error.inesperado", e.datos ?? {}))}</p>`;
    }
  };
  if (m.columnas) dibujar();
  else hueco.querySelector("button").addEventListener("click", dibujar);
  const r = await dialogo({ titulo: modelo.nombre, cuerpo, ancho: true, aceptar: editable ? "comun.guardar" : "comun.cerrar",
    cancelar: editable ? "comun.cerrar" : null });
  if (r && editable && r.notas !== modelo.notas) {
    try {
      await api.patch(`${base}/modelos/${modelo.id}`, { notas: r.notas });
      aviso(t("modelo.notas_guardadas"));
      await alCambiar();
    } catch (e) { avisoError(e); }
  }
}

// Ayuda ampliada de un algoritmo («Saber más...»), en Markdown, en una ventana.
async function verSaberMas(id) {
  const r = await api.get(`/api/modulos/${encodeURIComponent(id)}/saber-mas?idioma=${idioma()}`);
  await dialogo({ titulo: r.nombre, cuerpo: cuerpoInstrucciones(r.markdown), aceptar: "comun.cerrar", cancelar: null, ancho: true });
}

// --- Vista -------------------------------------------------------------------------------

export async function vistaModelo(proyecto) {
  const base = `/api/proyectos/${proyecto.id}`;
  const editable = !proyecto.archivado;
  const estado = { info: null, trabajo: null, modelos: [], historial: [], elegido: null, avanzadas: false, valores: {} };

  const v = html(`
    <div class="rejilla-modelo">
      <section class="tarjeta" id="caja-datos"></section>
      <section class="tarjeta" id="caja-entrenar"></section>
      <section class="tarjeta ancho-completo-rejilla" id="caja-modelos"></section>
      <details class="tarjeta ancho-completo-rejilla" id="caja-historial"><summary>${esc(t("modelo.historial"))}</summary><div></div></details>
    </div>`);
  const cajaDatos = v.querySelector("#caja-datos");
  const cajaEntrenar = v.querySelector("#caja-entrenar");
  const cajaModelos = v.querySelector("#caja-modelos");
  const cajaHistorial = v.querySelector("#caja-historial > div");
  const raiz = v.firstElementChild;

  // Datos disponibles: clases con su número de ejemplos.
  function pintarDatos() {
    const { clases, problema, minimo_por_clase: minimo } = estado.info;
    const usadas = clases.filter((c) => c.ejemplos >= minimo);
    cajaDatos.innerHTML = `<h2>${esc(t("modelo.datos"))}</h2>
      ${clases.length ? `<ul class="chips-clases">${clases.map((c) => `<li class="${c.ejemplos < minimo ? "insuficiente" : ""}"
        title="${esc(c.ejemplos < minimo ? t("modelo.clase_ignorada", { minimo }) : "")}">
        <strong>${esc(c.nombre)}</strong> <span>${numero(c.ejemplos)}</span></li>`).join("")}</ul>` : ""}
      <p class="${problema ? "texto-aviso" : "ayuda"}">${esc(problema
        ? t("modelo.faltan_datos", { minimo })
        : t("modelo.se_usaran", { clases: usadas.length, ejemplos: numero(usadas.reduce((a, c) => a + c.ejemplos, 0)) }))}</p>
      <a href="${location.hash.replace(/\/modelo$/, "")}" class="enlace-paso">← ${esc(t("modelo.ir_a_datos"))}</a>`;
  }

  // Formulario: algoritmo, parámetros y estimación.
  function pintarFormulario() {
    const { algoritmos, problema } = estado.info;
    if (!algoritmos.length) {
      cajaEntrenar.innerHTML = `<h2>${esc(t("modelo.entrenar"))}</h2><p class="vacio">${esc(t("modelo.sin_algoritmos"))}</p>`;
      return;
    }
    if (!estado.elegido || !algoritmos.some((a) => a.id === estado.elegido)) estado.elegido = algoritmos[0].id;
    const a = algoritmos.find((x) => x.id === estado.elegido);
    const hayAvanzadas = a.parametros.some((p) => p.avanzado);
    cajaEntrenar.innerHTML = `<h2>${esc(t("modelo.entrenar"))}</h2>
      <form id="f-entrenar" class="formulario">
        <fieldset class="opciones-algoritmo"><legend class="etiqueta-campo">${esc(t("modelo.algoritmo"))}</legend>
          ${algoritmos.map((x) => `<label class="opcion-algoritmo${x.id === a.id ? " elegida" : ""}">
            <input type="radio" name="__algoritmo" value="${esc(x.id)}" ${x.id === a.id ? "checked" : ""}>
            ${dibujoAlgoritmo(x.id, 32)}
            <span><strong>${esc(x.nombre)}</strong> <span class="version-modulo">v${esc(x.version)}</span> <span class="etiqueta etiqueta-nivel">${esc(t("nivel." + x.nivel))}</span>${x.experimental ? ` <span class="etiqueta etiqueta-experimental" title="${esc(t("experimental.ayuda"))}">${esc(t("experimental.etiqueta"))}</span>` : ""}
            <span class="ayuda">${esc(x.descripcion)}</span>
            ${x.experimental && x.id === a.id ? `<span class="texto-aviso">${esc(t("experimental.aviso_algoritmo"))}</span>` : ""}
            ${x.como_aprende && x.id === a.id ? `<details class="como-aprende"><summary>${esc(t("modelo.como_aprende"))}</summary>
              <p>${esc(x.como_aprende)}${x.tiene_saber_mas ? ` <a href="#" class="saber-mas" data-saber-mas="${esc(x.id)}">${esc(t("modelo.saber_mas"))}</a>` : ""}</p></details>` : ""}</span></label>`).join("")}
        </fieldset>
        ${hayAvanzadas ? `<label class="casilla"><input type="checkbox" id="c-avanzadas" ${estado.avanzadas ? "checked" : ""}>
          <span>${esc(t("modelo.mostrar_avanzadas"))}</span></label>` : ""}
        <div class="campos-parametros${estado.avanzadas ? " con-avanzadas" : ""}">
          ${a.parametros.map((p) => campoParametro(p, estado.valores[a.id]?.[p.nombre] ?? p.defecto)).join("")}
        </div>
        <p class="estimacion ayuda" id="estimacion" aria-live="polite"></p>
        <div class="botonera">
          <button type="submit" ${problema || !editable ? "disabled" : ""}>${esc(t("modelo.entrenar_boton"))}</button>
          <button type="button" class="secundario" id="b-por-defecto">${esc(t("modelo.valores_por_defecto"))}</button>
        </div>
      </form>`;
    const f = cajaEntrenar.querySelector("#f-entrenar");
    let espera;
    const estimar = () => {
      clearTimeout(espera);
      espera = setTimeout(async () => {
        if (!f.isConnected || !f.checkValidity()) return;
        const parametros = leerParametros(f, a);
        estado.valores[a.id] = parametros;
        try {
          const e = await api.post(`${base}/estimar`, { modulo_id: a.id, parametros });
          const caja = f.querySelector("#estimacion");
          if (!caja) return;
          caja.textContent = [t("modelo.estimacion", { tiempo: duracion(e.segundos) }),
            e.espera > 15 ? t("modelo.espera_cola", { tiempo: duracion(e.espera), n: e.en_cola }) : t("modelo.sin_espera")].join(" ");
        } catch { /* parámetro fuera de rango: el navegador ya lo marca */ }
      }, 300);
    };
    f.addEventListener("input", (ev) => {
      if (ev.target.name === "__algoritmo") {
        estado.elegido = ev.target.value;
        pintarFormulario();
        return;
      }
      if (ev.target.id === "c-avanzadas") {
        estado.avanzadas = ev.target.checked;
        f.querySelector(".campos-parametros").classList.toggle("con-avanzadas", estado.avanzadas);
        return;
      }
      estimar();
    });
    f.querySelector("#b-por-defecto").addEventListener("click", () => {
      delete estado.valores[a.id];
      pintarFormulario();
    });
    f.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const boton = f.querySelector("button[type=submit]");
      boton.disabled = true;
      try {
        estado.trabajo = await api.post(`${base}/entrenar`, { modulo_id: a.id, parametros: leerParametros(f, a) });
        aviso(t("trabajo.encolado", { algoritmo: a.nombre }));
        pintarEntrenar();
        await cargarHistorial();
      } catch (e) {
        avisoError(e);
        boton.disabled = false;
      }
    });
    estimar();
  }

  // Tarjeta del trabajo activo con su progreso.
  function pintarTrabajo() {
    const tr = estado.trabajo;
    cajaEntrenar.innerHTML = `<div class="barra-titulo"><h2>${esc(t("modelo.entrenando"))}</h2>${etiquetaEstado(tr.estado)}</div>
      <div class="tarjeta-trabajo" data-id="${tr.id}">
        <p><strong>${esc(tr.modulo_nombre)}</strong> · ${esc(t("modelo.ejemplos_n", { n: numero(tr.num_ejemplos) }))}</p>
        ${barraProgreso(tr)}
        <div class="linea-progreso"><span class="cifra-progreso">${numero(tr.progreso * 100)} %</span>
          <span class="ayuda">${esc(tr.mensaje)}</span></div>
        <p class="ayuda" aria-live="polite">${esc(textoSituacion(tr))}</p>
        <div class="botonera acciones-trabajo">${editable ? botonesTrabajo(tr) : ""}</div>
        ${tr.pausable ? "" : `<p class="ayuda">${esc(t("trabajo.no_pausable"))}</p>`}
      </div>`;
  }

  function pintarEntrenar() {
    if (estado.trabajo && ACTIVOS.has(estado.trabajo.estado)) pintarTrabajo();
    else pintarFormulario();
  }

  function pintarModelos() {
    const ms = estado.modelos;
    cajaModelos.innerHTML = `<h2>${esc(t("modelo.registro"))} <span class="ayuda">(${numero(ms.length)})</span></h2>
      ${ms.length ? `<div class="tabla-desplazable"><table class="tabla"><thead><tr>
        <th>${esc(t("modelo.nombre"))}</th><th>${esc(t("modelo.creado"))}</th><th>${esc(t("modelo.algoritmo"))}</th>
        <th class="num">${esc(t("modelo.exactitud"))}</th><th class="num">${esc(t("modelo.ejemplos"))}</th>
        <th class="num">${esc(t("modelo.tamano"))}</th><th class="acciones"></th></tr></thead><tbody>
        ${ms.map((m) => `<tr data-id="${m.id}">
          <td><strong>${esc(m.nombre)}</strong>${m.notas ? `<br><span class="ayuda">${esc(m.notas.slice(0, 80))}</span>` : ""}</td>
          <td data-orden="${esc(m.creado)}">${esc(fechaHora(m.creado))}</td><td>${esc(m.modulo_nombre)}</td>
          <td class="num" data-orden="${m.metricas.exactitud ?? ""}">${esc(porcentaje(m.metricas.exactitud))}</td>
          <td class="num">${numero(m.clases.reduce((a, c) => a + c.ejemplos, 0))}</td>
          <td class="num" data-orden="${m.bytes}">${esc(tamano(m.bytes))}</td>
          <td class="acciones">${botonIcono("ficha", "ficha", t("modelo.ver_ficha"))}${botonIcono("probar", "probar_modelo", t("modelo.probar"))}${botonIcono("descargar", "descargar", t("modelo.descargar"))}
            ${editable ? botonIcono("renombrar", "renombrar", t("modelo.renombrar")) + botonIcono("borrar", "borrar", t("modelo.borrar"), { peligro: true }) : ""}</td>
        </tr>`).join("")}</tbody></table></div>`
        : `<p class="vacio">${esc(t("modelo.sin_modelos"))}</p>`}`;
    if (ms.length) paginar(cajaModelos.querySelector("table"), { clave: "modelos" });
  }

  function pintarHistorial() {
    const h = estado.historial;
    cajaHistorial.innerHTML = h.length ? `<div class="tabla-desplazable"><table class="tabla compacta"><thead><tr><th>${esc(t("modelo.creado"))}</th>
      <th>${esc(t("modelo.algoritmo"))}</th><th>${esc(t("admin.estado"))}</th><th class="num">${esc(t("modelo.duracion"))}</th>
      <th>${esc(t("modelo.creado_por"))}</th></tr></thead><tbody>${h.map((tr) => `<tr>
        <td data-orden="${esc(tr.creado)}">${esc(fechaHora(tr.creado))}</td><td>${esc(tr.modulo_nombre)}</td>
        <td>${etiquetaEstado(tr.estado)}${tr.estado === "fallido" ? `<br><span class="ayuda">${esc(tr.mensaje)}</span>` : ""}</td>
        <td class="num" data-orden="${tr.segundos || ""}">${tr.segundos ? esc(duracion(tr.segundos, { aproximada: false })) : "—"}</td><td>${esc(tr.creado_por)}</td>
      </tr>`).join("")}</tbody></table></div>` : `<p class="vacio">${esc(t("modelo.sin_historial"))}</p>`;
    if (h.length) paginar(cajaHistorial.querySelector("table"), { clave: "entrenamientos" });
  }

  async function cargarInfo() {
    estado.info = await api.get(`${base}/algoritmos?idioma=${idioma()}`);
    pintarDatos();
  }
  async function cargarModelos() {
    estado.modelos = await api.get(`${base}/modelos?idioma=${idioma()}`);
    pintarModelos();
  }
  async function cargarHistorial() {
    estado.historial = await api.get(`${base}/trabajos?idioma=${idioma()}`);
    pintarHistorial();
    return estado.historial;
  }

  // Seguimiento del trabajo activo: al terminar se avisa y se recarga el registro.
  async function seguir() {
    const anterior = estado.trabajo;
    if (!anterior || !ACTIVOS.has(anterior.estado)) return;
    const tr = await api.get(`/api/trabajos/${anterior.id}?idioma=${idioma()}`);
    estado.trabajo = tr;
    if (ACTIVOS.has(tr.estado)) {
      pintarTrabajo();
      return;
    }
    if (tr.estado === "terminado") aviso(t("trabajo.modelo_listo"));
    else if (tr.estado === "fallido") aviso(t("trabajo.fallido", { mensaje: tr.mensaje }), "error");
    else if (tr.estado === "cancelado") aviso(t("trabajo.cancelado"));
    pintarEntrenar();
    await Promise.all([cargarModelos(), cargarHistorial()]);
  }

  cajaEntrenar.addEventListener("click", async (ev) => {
    const enlace = ev.target.closest("[data-saber-mas]");
    if (enlace) {
      ev.preventDefault();
      await verSaberMas(enlace.dataset.saberMas).catch(avisoError);
      return;
    }
    const boton = ev.target.closest(".acciones-trabajo [data-accion]");
    if (!boton || !estado.trabajo) return;
    boton.disabled = true;
    const nuevo = await accionTrabajo(boton.dataset.accion, { ...estado.trabajo, proyecto_nombre: proyecto.nombre });
    if (nuevo) estado.trabajo = nuevo;
    if (nuevo && !ACTIVOS.has(nuevo.estado)) {
      pintarEntrenar();
      await cargarHistorial().catch(avisoError);
    } else pintarTrabajo();
  });

  cajaModelos.addEventListener("click", async (ev) => {
    const boton = ev.target.closest("[data-accion]");
    if (!boton) return;
    const m = estado.modelos.find((x) => x.id === Number(boton.closest("tr").dataset.id));
    try {
      if (boton.dataset.accion === "probar") {
        elegirModeloParaProbar(proyecto.id, m.id);
        location.hash = location.hash.replace(/\/modelo$/, "/pruebas");
      } else if (boton.dataset.accion === "descargar") {
        elegirModeloParaDescargar(proyecto.id, m.id);
        location.hash = location.hash.replace(/\/modelo$/, "/descargas");
      } else if (boton.dataset.accion === "ficha") {
        await verFicha(base, m, estado.info.algoritmos, editable, cargarModelos);
      } else if (boton.dataset.accion === "renombrar") {
        const d = await dialogo({ titulo: t("modelo.renombrar"), cuerpo: `<label class="formulario"><span>${esc(t("modelo.nombre"))}</span>
          <input name="nombre" required maxlength="80" value="${esc(m.nombre)}"></label>` });
        const nombre = d?.nombre?.trim();
        if (!nombre || nombre === m.nombre) return;
        await api.patch(`${base}/modelos/${m.id}`, { nombre });
        aviso(t("modelo.renombrado", { nombre }));
        await cargarModelos();
      } else if (boton.dataset.accion === "borrar") {
        const ok = await dialogo({ titulo: t("modelo.borrar_titulo", { nombre: m.nombre }), cuerpo: `<p>${esc(t("modelo.borrar_texto"))}</p>`,
          aceptar: "comun.borrar", peligro: true });
        if (!ok) return;
        await api.delete(`${base}/modelos/${m.id}`);
        aviso(t("modelo.borrado", { nombre: m.nombre }));
        await cargarModelos();
      }
    } catch (e) { avisoError(e); }
  });

  const [, , historial] = await Promise.all([cargarInfo(), cargarModelos(), cargarHistorial()]);
  estado.trabajo = historial.find((x) => ACTIVOS.has(x.estado)) ?? null;
  pintarEntrenar();
  repetir(raiz, INTERVALO, seguir);
  return v;
}
