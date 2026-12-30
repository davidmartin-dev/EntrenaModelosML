// Paso 3 «Pruebas»: probar los modelos del proyecto con entradas nuevas (archivos, texto escrito,
// cámara o micrófono) y comparar dos modelos con las mismas entradas. Probar no añade ejemplos.
import { api } from "../api.js";
import { abrirPorque } from "../graficos.js";
import { t } from "../i18n.js";
import { Grabadora } from "../sonido.js";
import { aviso, avisoError, esc, formatosAdmitidos, html } from "../ui.js";

const MAX_RESULTADOS = 30;
const ESPERA_ESCRITURA = 400;   // ms sin teclear antes de probar el texto
const INTERVALO_VIVO = 600;     // ms mínimos entre dos pruebas en vivo
const LADO_FOTO = 512;
const numero = (n, decimales = 0) => Number(n).toLocaleString(document.documentElement.lang, { maximumFractionDigits: decimales });
const porcentaje = (x) => `${numero(x * 100, x < 0.1 && x > 0 ? 1 : 0)} %`;

// Clave para recordar en esta pestaña qué modelos se estaban probando.
const claveEleccion = (pid) => `pruebas-modelos-${pid}`;

export function elegirModeloParaProbar(pid, mid) {
  sessionStorage.setItem(claveEleccion(pid), JSON.stringify([mid]));
}

function nombreModelo(m) {
  const exactitud = m.exactitud == null ? "" : ` · ${porcentaje(m.exactitud)}`;
  return `${m.nombre} (${m.modulo_nombre}${exactitud})`;
}

// Barras de probabilidad de un modelo para una entrada. La clase ganadora va resaltada.
function barras(modelo, prediccion) {
  if (modelo.error) return `<p class="texto-aviso">${esc(t("pruebas.error_modelo", { mensaje: modelo.error }))}</p>`;
  const p = prediccion.probabilidades;
  const ganadora = prediccion.clase;
  return `<p class="veredicto">${esc(t("pruebas.es"))} <strong>${esc(modelo.clases[ganadora])}</strong>
      <span class="ayuda">${esc(porcentaje(p[ganadora]))}</span></p>
    <ul class="barras-clase barras-prueba">${modelo.clases.map((c, i) => `
      <li class="${i === ganadora ? "ganadora" : ""}">
        <span class="barra-nombre" title="${esc(c)}">${esc(c)}</span>
        <span class="barra-pista" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(p[i] * 100)}"
          aria-label="${esc(c)}"><span class="barra-valor" style="width:${Math.max(p[i] * 100, 0.5)}%"></span></span>
        <span class="barra-cifra">${esc(porcentaje(p[i]))}</span></li>`).join("")}</ul>`;
}

// Tabla de aciertos por clase, cuando las filas traían la suya.
function resumenAciertos(respuesta) {
  const { total, aciertos, por_clase: porClase } = respuesta.aciertos;
  const modelos = respuesta.modelos;
  const de = (n, max, k) => (modelos[k].error ? "—" : t("pruebas.aciertos_de", { n: numero(n), total: numero(max) }));
  const nombre = respuesta.resultados.find((r) => r.entrada.esperada != null)?.entrada.nombre;
  const fallos = respuesta.resultados.some((r) => r.predicciones.some((p) => p.acierto === false));
  return `<h3>${esc(t("modelo.acierto_por_clase"))}</h3>
    ${nombre ? `<p class="ayuda">${esc(nombre)}</p>` : ""}
    <div class="tabla-desplazable"><table class="tabla"><thead><tr><th scope="col">${esc(t("pruebas.clase"))}</th>
      ${modelos.map((m) => `<th scope="col">${esc(m.nombre)}</th>`).join("")}</tr></thead>
      <tbody>${porClase.map((c) => `<tr><th scope="row">${esc(c.clase)}</th>
        ${c.aciertos.map((n, k) => `<td>${esc(de(n, c.total, k))}</td>`).join("")}</tr>`).join("")}
      <tr class="fila-total"><th scope="row">${esc(t("pruebas.total"))}</th>${aciertos.map((n, k) => `<td><strong>${esc(de(n, total, k))}</strong>
        ${modelos[k].error ? "" : `(${esc(porcentaje(n / total))})`}</td>`).join("")}</tr></tbody></table></div>
    ${fallos ? `<p class="ayuda">${esc(t("pruebas.fallos_debajo"))}</p>` : ""}`;
}

export async function vistaPruebas(proyecto) {
  const base = `/api/proyectos/${proyecto.id}`;
  const tipo = proyecto.tipo;
  const info = await api.get(`${base}/pruebas`);
  const disponibles = info.modelos.filter((m) => m.disponible);
  const v = html(`<div class="rejilla-pruebas">
      <section class="tarjeta" id="caja-probar"></section>
      <section class="tarjeta" id="caja-resultados" aria-live="polite"></section>
    </div>`);
  const cajaProbar = v.querySelector("#caja-probar");
  const cajaResultados = v.querySelector("#caja-resultados");

  if (!info.modelos.length) {
    const enlace = location.hash.replace(/\/pruebas$/, "/modelo");
    cajaProbar.innerHTML = `<h2>${esc(t("pruebas.titulo"))}</h2><p class="vacio">${esc(t("pruebas.sin_modelos"))}</p>
      <a href="${esc(enlace)}" class="enlace-paso">${esc(t("pruebas.ir_a_modelo"))} →</a>`;
    cajaResultados.remove();
    return v;
  }

  // Modelos elegidos: el último usado en esta pestaña o el más reciente.
  let elegidos = [];
  try { elegidos = JSON.parse(sessionStorage.getItem(claveEleccion(proyecto.id)) ?? "[]"); } catch { /* vacío */ }
  elegidos = elegidos.filter((id) => disponibles.some((m) => m.id === id)).slice(0, info.max_modelos);
  if (!elegidos.length && disponibles.length) elegidos = [disponibles[0].id];
  let comparar = elegidos.length > 1;

  const opciones = (seleccionado, excluido) => info.modelos.map((m) => `<option value="${m.id}"
      ${m.id === seleccionado ? "selected" : ""} ${!m.disponible || m.id === excluido ? "disabled" : ""}>
      ${esc(nombreModelo(m))}${m.disponible ? "" : ` — ${esc(t("pruebas.no_disponible"))}`}</option>`).join("");

  const conTexto = tipo === "texto" || tipo === "numeros";
  const columnas = info.columnas ?? [];
  const entradaTexto = tipo === "numeros" ? `
    <label for="p-texto" class="etiqueta-campo">${esc(t("pruebas.escribe_fila", { n: columnas.length }))}</label>
    ${columnas.length ? `<p class="ayuda">${esc(t("pruebas.columnas", { nombres: columnas.join(", ") }))}</p>` : ""}
    <textarea id="p-texto" rows="3" maxlength="20000" class="monoespaciada" placeholder="${esc(t("pruebas.escribe_fila_ayuda"))}"></textarea>` : `
    <label for="p-texto" class="etiqueta-campo">${esc(t("pruebas.escribe"))}</label>
    <textarea id="p-texto" rows="3" maxlength="20000" placeholder="${esc(t("pruebas.escribe_ayuda"))}"></textarea>`;
  const botonesTexto = `
    <label class="casilla"><input type="checkbox" id="p-al-escribir" checked><span>${esc(t("pruebas.al_escribir"))}</span></label>
    <div class="botonera">
      <button type="button" id="b-probar-texto">${esc(t("pruebas.probar"))}</button>
      <button type="button" class="secundario" data-accion="elegir">${esc(t(tipo === "numeros" ? "pruebas.subir_csv" : "pruebas.subir_txt"))}</button>
    </div>`;
  const entradaArchivos = `
    <div class="zona-subida" id="zona-prueba">
      <p>${esc(t(tipo === "imagen" ? "pruebas.arrastra_imagenes" : "pruebas.arrastra_sonidos"))}</p>
      <div class="botonera">
        <button type="button" class="secundario" data-accion="elegir">${esc(t("editor.elegir_archivos"))}</button>
        <button type="button" class="secundario" id="b-${tipo === "imagen" ? "camara" : "microfono"}">
          ${esc(t(tipo === "imagen" ? "editor.camara" : "editor.microfono"))}</button>
      </div>
    </div>
    <div id="captura-viva" hidden></div>`;

  cajaProbar.innerHTML = `<h2>${esc(t("pruebas.titulo"))}</h2>
    <div class="formulario">
      <label><span class="etiqueta-campo">${esc(t("pruebas.modelo"))}</span>
        <select id="p-modelo-1">${opciones(elegidos[0])}</select></label>
      <label class="casilla"><input type="checkbox" id="p-comparar" ${comparar ? "checked" : ""}
        ${disponibles.length < 2 ? "disabled" : ""}><span>${esc(t("pruebas.comparar"))}</span></label>
      ${disponibles.length < 2 ? `<p class="ayuda">${esc(t("pruebas.comparar_ayuda"))}</p>` : ""}
      <label id="campo-modelo-2" ${comparar ? "" : "hidden"}><span class="etiqueta-campo">${esc(t("pruebas.modelo_2"))}</span>
        <select id="p-modelo-2"></select></label>
      ${conTexto ? entradaTexto + botonesTexto : entradaArchivos}
      <input type="file" id="p-archivos" multiple accept="${esc(info.extensiones.join(","))}" hidden>
      ${conTexto ? "" : formatosAdmitidos(info.extensiones, info.max_archivo)}
      <p class="ayuda">${esc(t("pruebas.no_se_guarda", { max: info.max_entradas }))}</p>
    </div>`;

  const selector1 = cajaProbar.querySelector("#p-modelo-1");
  const selector2 = cajaProbar.querySelector("#p-modelo-2");
  const casillaComparar = cajaProbar.querySelector("#p-comparar");
  const entradaArchivo = cajaProbar.querySelector("#p-archivos");

  function pintarSegundo() {
    const primero = Number(selector1.value);
    const actual = Number(selector2.value) || elegidos[1];
    const segundo = disponibles.find((m) => m.id === actual && m.id !== primero) ?? disponibles.find((m) => m.id !== primero);
    selector2.innerHTML = opciones(segundo?.id, primero);
  }
  function leerElegidos() {
    elegidos = [Number(selector1.value)];
    if (comparar && selector2.value && Number(selector2.value) !== elegidos[0]) elegidos.push(Number(selector2.value));
    sessionStorage.setItem(claveEleccion(proyecto.id), JSON.stringify(elegidos));
  }
  pintarSegundo();
  leerElegidos();
  selector1.addEventListener("change", () => { pintarSegundo(); leerElegidos(); repetirUltima(); });
  selector2.addEventListener("change", () => { leerElegidos(); repetirUltima(); });
  casillaComparar.addEventListener("change", () => {
    comparar = casillaComparar.checked;
    cajaProbar.querySelector("#campo-modelo-2").hidden = !comparar;
    pintarSegundo();
    leerElegidos();
    repetirUltima();
  });

  // --- Resultados -------------------------------------------------------------------------
  // Cada prueba es una tarjeta con la entrada y, por cada modelo, sus barras. La prueba en vivo
  // (cámara, micrófono o texto mientras se escribe) reutiliza una sola tarjeta.
  let previaViva = null;
  let ultima = null; // última prueba manual, para repetirla al cambiar de modelo

  function pintarCabeceraResultados() {
    const vacio = !cajaResultados.querySelector(".resultado-prueba");
    let cabecera = cajaResultados.querySelector(".barra-titulo");
    if (!cabecera) {
      cajaResultados.prepend(html(`<div class="barra-titulo"><h2>${esc(t("pruebas.resultados"))}</h2>
        <button type="button" class="secundario" id="b-limpiar">${esc(t("pruebas.limpiar"))}</button></div>
        <p class="vacio" id="sin-resultados">${esc(t("pruebas.sin_resultados"))}</p><div class="lista-resultados"></div>`));
      cajaResultados.querySelector("#b-limpiar").addEventListener("click", () => {
        quitarVivo();
        const lista = cajaResultados.querySelector(".lista-resultados");
        [...lista.children].forEach((el) => el.liberar?.());
        lista.replaceChildren();
        pintarCabeceraResultados();
        aviso(t("pruebas.limpiados"));
      });
    }
    cajaResultados.querySelector("#sin-resultados").hidden = !vacio;
    cajaResultados.querySelector("#b-limpiar").hidden = vacio;
  }
  pintarCabeceraResultados();

  function vistaEntrada(entrada, previa) {
    const nombre = entrada.fragmento != null
      ? t("pruebas.segundo_n", { nombre: entrada.nombre, n: entrada.fragmento + 1 }) : (entrada.nombre ?? "");
    if (tipo === "numeros") {
      const valores = entrada.texto.split(",").map((x) => Number(x).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 6 }));
      return `<p class="frase-prueba fila-numeros">${valores.map((x, i) => `<span class="valor" title="${esc(columnas[i] ?? "")}">${esc(x)}</span>`).join("")}</p>
      ${entrada.nombre ? `<span class="ayuda">${esc(entrada.nombre)}</span>` : ""}`;
    }
    if (tipo === "texto") return `<blockquote class="frase-prueba">${esc(entrada.texto)}</blockquote>
      ${entrada.nombre ? `<span class="ayuda">${esc(entrada.nombre)}</span>` : ""}`;
    if (tipo === "imagen") return `${previa ? `<img src="${esc(previa)}" alt="${esc(nombre)}" class="miniatura-prueba">` : ""}
      <span class="ayuda nombre-entrada">${esc(nombre)}</span>`;
    return `${previa ? `<audio controls preload="none" src="${esc(previa)}"></audio>` : ""}
      <span class="ayuda nombre-entrada">${esc(nombre)}</span>`;
  }

  function tarjeta(resultado, modelos, previa, { vivo = false } = {}) {
    const varios = modelos.length > 1;
    const coinciden = varios && modelos.every((m) => !m.error) &&
      modelos[0].clases[resultado.predicciones[0].clase] === modelos[1].clases[resultado.predicciones[1].clase];
    return `<div class="entrada-prueba">${vivo ? `<span class="etiqueta etiqueta-vivo">${esc(t("pruebas.en_vivo"))}</span>` : ""}
        ${vistaEntrada(resultado.entrada, previa)}
        ${resultado.entrada.esperada != null ? `<span class="ayuda">${esc(t("pruebas.era", { clase: resultado.entrada.esperada }))}</span>` : ""}</div>
      <div class="modelos-prueba${varios ? " comparando" : ""}">
        ${modelos.map((m, i) => `<div class="modelo-prueba">
          ${varios ? `<h3 title="${esc(nombreModelo(m))}">${esc(m.nombre)}</h3>` : ""}
          ${barras(m, resultado.predicciones[i])}
          ${m.error ? "" : `<button type="button" class="secundario boton-porque" data-porque="${i}">${esc(t("grafico.porque"))}</button>`}</div>`).join("")}
      </div>
      ${varios && modelos.every((m) => !m.error) ? `<p class="ayuda coincidencia">${esc(t(coinciden ? "pruebas.coinciden" : "pruebas.no_coinciden"))}</p>` : ""}`;
  }

  // La tarjeta en vivo es provisional: una prueba hecha a propósito la sustituye.
  function quitarVivo() {
    cajaResultados.querySelector(".resultado-prueba.vivo")?.remove();
    if (previaViva) URL.revokeObjectURL(previaViva);
    previaViva = null;
  }

  // «¿Por qué?» necesita la entrada original, que no se guarda en el servidor.
  const conPorque = (el, resultado, modelos, archivos) => {
    el.onclick = (ev) => {
      const boton = ev.target.closest("[data-porque]");
      if (!boton) return;
      const i = Number(boton.dataset.porque);
      abrirPorque(base, tipo, modelos[i], resultado, resultado.predicciones[i], archivos[resultado.entrada.archivo]);
    };
  };

  function anadirTarjetas(respuesta, previas, { vivo = false, archivos = [] } = {}) {
    const lista = cajaResultados.querySelector(".lista-resultados");
    // De las filas con clase solo se enseñan las que falla algún modelo; el resto está en la tabla.
    const visibles = respuesta.resultados.filter((r) => r.entrada.esperada == null || r.predicciones.some((p) => !p.acierto));
    const nuevas = visibles.slice(0, MAX_RESULTADOS - 1).map((r) => tarjeta(r, respuesta.modelos,
      r.entrada.archivo != null ? previas[r.entrada.archivo] : null, { vivo }));
    if (vivo && nuevas.length) {
      let el = lista.querySelector(".resultado-prueba.vivo");
      if (!el) {
        el = document.createElement("article");
        lista.prepend(el);
      }
      el.className = `resultado-prueba vivo${respuesta.modelos.length > 1 ? " comparando" : ""}`;
      if (previaViva) URL.revokeObjectURL(previaViva);
      previaViva = previas[0] ?? null;
      el.innerHTML = nuevas[0];
      conPorque(el, visibles[0], respuesta.modelos, archivos);
    } else {
      quitarVivo();
      for (let i = nuevas.length - 1; i >= 0; i--) {
        const el = document.createElement("article");
        el.className = `resultado-prueba${respuesta.modelos.length > 1 ? " comparando" : ""}`;
        el.innerHTML = nuevas[i];
        conPorque(el, visibles[i], respuesta.modelos, archivos);
        lista.prepend(el);
      }
      if (respuesta.aciertos) {
        const el = document.createElement("article");
        el.className = "resultado-prueba resumen-aciertos";
        el.innerHTML = resumenAciertos(respuesta);
        lista.prepend(el);
      }
      // Las vistas previas de un envío se liberan cuando desaparece su última tarjeta.
      if (previas.length) {
        const vivas = [...lista.children].slice(0, nuevas.length);
        let quedan = vivas.length;
        vivas.forEach((el) => { el.liberar = () => { if (--quedan === 0) previas.forEach((u) => URL.revokeObjectURL(u)); }; });
      }
      // Solo se guardan las últimas pruebas.
      while (lista.children.length > MAX_RESULTADOS) { lista.lastElementChild.liberar?.(); lista.lastElementChild.remove(); }
    }
    pintarCabeceraResultados();
  }

  // --- Envío ------------------------------------------------------------------------------
  let ocupado = false;

  async function probar({ texto = "", archivos = [], vivo = false, repetir = false } = {}) {
    if (!elegidos.length) return null;
    const f = new FormData();
    f.append("modelos", elegidos.join(","));
    if (texto) f.append("texto", texto);
    archivos.forEach((a) => f.append("archivos", a, a.name));
    ocupado = true;
    try {
      const r = await api.archivos(`${base}/probar`, f);
      const previas = conTexto ? [] : archivos.map((a) => URL.createObjectURL(a));
      anadirTarjetas(r, previas, { vivo, archivos });
      if (!vivo) ultima = { texto, archivos };
      for (const m of r.modelos.filter((x) => x.error)) aviso(t("pruebas.error_modelo", { mensaje: m.error }), "error");
      if (r.rechazadas.length && !vivo) {
        aviso(t("pruebas.rechazadas", { n: r.rechazadas.length, detalle: r.rechazadas.map((x) => `${x.nombre}: ${t(x.error)}`).join("; ") }), "error");
      }
      if (r.recortadas) aviso(t("pruebas.recortadas", { max: info.max_entradas }));
      if (!vivo && !repetir && r.modelos.some((m) => !m.error)) aviso(t("pruebas.probadas", { n: r.resultados.length }));
      return r;
    } catch (e) {
      if (vivo && tipo === "numeros") return null; // fila a medio escribir
      if (e.datos?.rechazadas?.length) {
        aviso(t("pruebas.rechazadas", { n: e.datos.rechazadas.length, detalle: e.datos.rechazadas.map((x) => `${x.nombre}: ${t(x.error)}`).join("; ") }), "error");
      } else avisoError(e);
      return null;
    } finally {
      ocupado = false;
    }
  }

  function repetirUltima() {
    if (ultima) probar({ ...ultima, repetir: true });
  }

  // Archivos: botón, arrastrar y soltar.
  cajaProbar.querySelector("[data-accion=elegir]").addEventListener("click", () => entradaArchivo.click());
  entradaArchivo.addEventListener("change", () => {
    const archivos = [...entradaArchivo.files];
    entradaArchivo.value = "";
    if (archivos.length) probar({ archivos });
  });
  const zona = cajaProbar.querySelector("#zona-prueba");
  if (zona) {
    zona.addEventListener("dragover", (e) => {
      if ([...e.dataTransfer.types].includes("Files")) { e.preventDefault(); zona.classList.add("encima"); }
    });
    zona.addEventListener("dragleave", () => zona.classList.remove("encima"));
    zona.addEventListener("drop", (e) => {
      e.preventDefault();
      zona.classList.remove("encima");
      if (e.dataTransfer.files.length) probar({ archivos: [...e.dataTransfer.files] });
    });
  }

  // Texto escrito: con el botón o mientras se escribe (en vivo).
  if (conTexto) {
    const area = cajaProbar.querySelector("#p-texto");
    const alEscribir = cajaProbar.querySelector("#p-al-escribir");
    let espera;
    let pendiente = false;
    const enVivo = async () => {
      if (ocupado) { pendiente = true; return; }
      const texto = area.value.split("\n").at(-1).trim() || area.value.trim();
      if (!texto) return;
      await probar({ texto, vivo: true });
      if (pendiente) { pendiente = false; enVivo(); }
    };
    area.addEventListener("input", () => {
      if (!alEscribir.checked) return;
      clearTimeout(espera);
      espera = setTimeout(enVivo, ESPERA_ESCRITURA);
    });
    area.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); cajaProbar.querySelector("#b-probar-texto").click(); }
    });
    cajaProbar.querySelector("#b-probar-texto").addEventListener("click", async () => {
      if (!area.value.trim()) { aviso(t("pruebas.escribe_algo"), "error"); area.focus(); return; }
      clearTimeout(espera);
      await probar({ texto: area.value });
    });
  }

  // Cámara y micrófono dentro de la página (no en un diálogo) para ver a la vez los resultados.
  const caja = cajaProbar.querySelector("#captura-viva");
  let cerrarCaptura = null;
  const pararCaptura = () => {
    cerrarCaptura?.();
    cerrarCaptura = null;
    if (caja) { caja.hidden = true; caja.replaceChildren(); }
  };

  cajaProbar.querySelector("#b-camara")?.addEventListener("click", async () => {
    if (cerrarCaptura) { pararCaptura(); return; }
    try { cerrarCaptura = await abrirCamaraViva(caja, probar, () => ocupado); } catch (e) { errorDispositivo(e); }
  });
  cajaProbar.querySelector("#b-microfono")?.addEventListener("click", async () => {
    if (cerrarCaptura) { pararCaptura(); return; }
    try { cerrarCaptura = await abrirMicrofonoVivo(caja, probar, () => ocupado); } catch (e) { errorDispositivo(e); }
  });
  caja?.addEventListener("cerrar-captura", pararCaptura);
  // Al salir de la vista se apagan la cámara y el micrófono.
  window.addEventListener("hashchange", pararCaptura, { once: true });
  return v;
}

function errorDispositivo(e) {
  const clave = e?.name === "NotAllowedError" ? "error.permiso_denegado"
    : e?.name === "NotFoundError" ? "error.sin_dispositivo" : (e?.clave ?? "error.inesperado");
  avisoError({ clave });
}

// Bucle de pruebas en vivo: llama a paso() cada INTERVALO_VIVO ms si no hay otra prueba en marcha.
function bucleVivo(paso, ocupado) {
  let activo = true;
  let ultimo = 0;
  const vuelta = async () => {
    if (!activo) return;
    if (!ocupado() && performance.now() - ultimo >= INTERVALO_VIVO) {
      ultimo = performance.now();
      await paso();
    }
    if (activo) setTimeout(vuelta, 100);
  };
  vuelta();
  return () => { activo = false; };
}

async function abrirCamaraViva(caja, probar, ocupado) {
  if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) throw { clave: "error.necesita_https" };
  const flujo = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
  caja.replaceChildren(html(`<div class="captura-viva camara-viva">
      <video autoplay playsinline muted></video>
      <div class="botonera">
        <button type="button" data-foto>${esc(t("pruebas.foto"))}</button>
        <button type="button" class="secundario" data-vivo aria-pressed="false">${esc(t("pruebas.en_vivo_iniciar"))}</button>
        <button type="button" class="secundario" data-cerrar>${esc(t("pruebas.apagar_camara"))}</button>
      </div>
      <p class="ayuda">${esc(t("pruebas.camara_ayuda"))}</p>
    </div>`));
  caja.hidden = false;
  const video = caja.querySelector("video");
  video.srcObject = flujo;
  const lienzo = document.createElement("canvas");
  const foto = () => new Promise((resolver) => {
    if (!video.videoWidth) { resolver(null); return; }
    const escala = Math.min(1, LADO_FOTO / Math.max(video.videoWidth, video.videoHeight));
    lienzo.width = Math.round(video.videoWidth * escala);
    lienzo.height = Math.round(video.videoHeight * escala);
    lienzo.getContext("2d").drawImage(video, 0, 0, lienzo.width, lienzo.height);
    lienzo.toBlob((b) => resolver(b && new File([b], `camara-${new Date().toLocaleTimeString()}.jpg`, { type: "image/jpeg" })), "image/jpeg", 0.85);
  });
  let pararVivo = null;
  const botonVivo = caja.querySelector("[data-vivo]");
  const cambiarVivo = (activar) => {
    pararVivo?.();
    pararVivo = null;
    if (activar) {
      pararVivo = bucleVivo(async () => { const f = await foto(); if (f) await probar({ archivos: [f], vivo: true }); }, ocupado);
    }
    botonVivo.classList.toggle("activo", activar);
    botonVivo.setAttribute("aria-pressed", String(activar));
    botonVivo.textContent = t(activar ? "pruebas.en_vivo_parar" : "pruebas.en_vivo_iniciar");
  };
  caja.querySelector("[data-foto]").addEventListener("click", async () => {
    const f = await foto();
    if (f) probar({ archivos: [f] });
  });
  botonVivo.addEventListener("click", () => cambiarVivo(!pararVivo));
  caja.querySelector("[data-cerrar]").addEventListener("click", () => caja.dispatchEvent(new Event("cerrar-captura")));
  return () => { cambiarVivo(false); flujo.getTracks().forEach((x) => x.stop()); };
}

async function abrirMicrofonoVivo(caja, probar, ocupado) {
  const grabadora = await Grabadora.abrir();
  caja.replaceChildren(html(`<div class="captura-viva microfono-vivo">
      <div class="nivel" aria-hidden="true"><span></span></div>
      <div class="botonera">
        <button type="button" data-grabar>● ${esc(t("pruebas.grabar_segundo"))}</button>
        <button type="button" class="secundario" data-vivo aria-pressed="false">${esc(t("pruebas.escuchar_iniciar"))}</button>
        <button type="button" class="secundario" data-cerrar>${esc(t("pruebas.apagar_microfono"))}</button>
      </div>
      <p class="ayuda" aria-live="polite" data-estado>${esc(t("pruebas.microfono_ayuda"))}</p>
    </div>`));
  caja.hidden = false;
  const nivel = caja.querySelector(".nivel span");
  const estadoTexto = caja.querySelector("[data-estado]");
  let animacion;
  const dibujar = () => { nivel.style.width = `${Math.min(100, grabadora.nivel() * 140)}%`; animacion = requestAnimationFrame(dibujar); };
  dibujar();
  const grabar = caja.querySelector("[data-grabar]");
  grabar.addEventListener("click", async () => {
    // Graba el segundo siguiente a pulsar el botón.
    grabar.disabled = true;
    grabar.classList.add("activo");
    estadoTexto.textContent = t("pruebas.grabando");
    const desde = grabadora.posicion;
    while (grabadora.posicion - desde < grabadora.frecuencia * 1.05) await new Promise((r) => setTimeout(r, 50));
    grabar.disabled = false;
    grabar.classList.remove("activo");
    estadoTexto.textContent = t("pruebas.microfono_ayuda");
    const archivo = new File([grabadora.ultimos(1)], `microfono-${new Date().toLocaleTimeString()}.wav`, { type: "audio/wav" });
    probar({ archivos: [archivo] });
  });
  let pararVivo = null;
  const botonVivo = caja.querySelector("[data-vivo]");
  const cambiarVivo = (activar) => {
    pararVivo?.();
    pararVivo = null;
    if (activar) {
      pararVivo = bucleVivo(async () => {
        if (grabadora.posicion < grabadora.frecuencia) return;
        const archivo = new File([grabadora.ultimos(1)], "microfono.wav", { type: "audio/wav" });
        await probar({ archivos: [archivo], vivo: true });
      }, ocupado);
    }
    grabar.disabled = activar;
    botonVivo.classList.toggle("activo", activar);
    botonVivo.setAttribute("aria-pressed", String(activar));
    botonVivo.textContent = t(activar ? "pruebas.escuchar_parar" : "pruebas.escuchar_iniciar");
  };
  botonVivo.addEventListener("click", () => cambiarVivo(!pararVivo));
  caja.querySelector("[data-cerrar]").addEventListener("click", () => caja.dispatchEvent(new Event("cerrar-captura")));
  return () => { cambiarVivo(false); cancelAnimationFrame(animacion); grabadora.cerrar(); };
}
