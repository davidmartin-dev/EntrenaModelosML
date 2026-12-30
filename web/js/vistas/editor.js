// Editor de clases y ejemplos de un proyecto. Lo usan el alumnado (su proyecto) y
// los docentes (cualquier proyecto de sus grupos).
import { api } from "../api.js";
import { descargarConProgreso, subirConProgreso } from "../progreso.js";
import { t } from "../i18n.js";
import { instruccionesDocente, verInstrucciones } from "../instrucciones.js";
import { aviso, avisoError, dialogo, esc, formatosAdmitidos, html, tamano } from "../ui.js";
import { abrirCamara, abrirMicrofono } from "../captura.js";
import { renombrarProyecto } from "../acciones.js";
import { botonIcono, dibujo } from "../iconos.js";
import { paginar } from "../listado.js";
import { registrarConCyberpi } from "../cyberpi.js";
import { registrarConKitArduino, registrarConKitMicrobit } from "../kits.js";
import { registrarConMicrobit } from "../microbit.js";

const MINIMO_RECOMENDADO = 10;
const NOMBRES_FONDO = ["fondo", "otros", "otro", "ruido", "nada", "reposo", "quieto", "background", "other", "noise", "none", "rest", "idle", "still",
  "otras", "altres", "outras", "beste", "andere", "autres", "altre"];
const ACEPTA = {
  imagen: "image/*,.zip",
  audio: "audio/*,.wav,.ogg,.webm,.mp3,.flac,.m4a,.zip",
  texto: ".txt,.csv,.zip,text/plain",
  numeros: ".csv,.txt,.zip,text/csv,text/plain",
};
const CON_FORMULARIO = new Set(["texto", "numeros"]);
const numero = (n) => Number(n).toLocaleString(document.documentElement.lang);
const numeroFila = (x) => Number(x).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 6 });

// esDocente: muestra las acciones del docente (editar instrucciones, volver a la lista).
// Botón «Registrar con...» de una placa: su dibujo y, si es la del kit escolar, «+kit».
function botonPlaca(id, placa, titulo, kit = false) {
  return `<button type="button" class="secundario boton-placa" id="${id}" title="${esc(titulo)}" aria-label="${esc(titulo)}">${dibujo(`exportadores/${placa}`, 28)}${kit ? "<span>+kit</span>" : ""}</button>`;
}

export async function vistaEditor(proyecto, { esDocente = false } = {}) {
  const base = `/api/proyectos/${proyecto.id}`;
  const tipo = proyecto.tipo;
  const estado = { clases: [], seleccionada: null, ejemplos: [], marcados: new Set(), papelera: false, resumen: null };

  const v = html(`
    <div class="barra-titulo">
      <div>
        ${esDocente ? `<a href="#/docente" class="volver">← ${esc(t("editor.volver_grupos"))}</a>` : ""}
        <h1><span id="nombre-proyecto">${esc(proyecto.nombre)}</span> <span class="etiqueta">${esc(t("tipo." + tipo))}</span>
          ${esDocente ? botonIcono("renombrar-proyecto", "renombrar", t("docente.renombrar")) : ""}</h1>
      </div>
      <div class="botonera">
        <button class="secundario" id="b-instrucciones">${esc(t("instrucciones.ver"))}</button>
        ${tipo === "numeros" ? `${botonPlaca("b-microbit", "microbit", t("microbit.boton"))}
        ${botonPlaca("b-cyberpi", "cyberpi", t("cyberpi.boton"))}
        ${botonPlaca("b-kit-arduino", "arduino", t("kits.arduino.boton"), true)}
        ${botonPlaca("b-kit-microbit", "microbit", t("kits.microbit.boton"), true)}` : ""}
        ${botonIcono("importar", "importar", t(tipo === "numeros" ? "editor.importar_zip_csv" : "editor.importar_zip"), { clase: "contorno", extra: 'id="b-importar"' })}
        ${botonIcono("exportar", "exportar", t("editor.exportar_zip"), { clase: "contorno", extra: 'id="b-exportar"' })}
        <button class="secundario" id="b-papelera"></button>
        <input type="file" id="i-importar" accept="${tipo === "numeros" ? ".zip,.csv,.txt,application/zip,text/csv,text/plain" : ".zip,application/zip"}" hidden>
      </div>
    </div>
    <p class="ayuda" id="ocupacion"></p>
    ${tipo === "numeros" ? `<p class="ayuda columnas-proyecto"><span id="columnas"></span>
      ${botonIcono("columnas", "renombrar", t("editor.cambiar_columnas"))}</p>` : ""}
    <ul class="consejos" id="consejos"></ul>
    <div class="panel-lateral editor">
      <aside class="tarjeta">
        <h2>${esc(t("editor.clases"))}</h2>
        <ul id="lista-clases" class="lista-seleccion lista-clases"></ul>
        <form id="f-clase" class="formulario en-linea">
          <label class="oculto-visual" for="nueva-clase">${esc(t("editor.nueva_clase"))}</label>
          <input id="nueva-clase" name="nombre" required maxlength="60" placeholder="${esc(t("editor.nueva_clase_ejemplo." + tipo))}">
          ${botonIcono("anadir", "anadir", t("editor.anadir_clase"), { tipo: "submit", clase: "principal" })}
        </form>
      </aside>
      <section class="tarjeta" id="panel-clase"></section>
    </div>`);

  const listaClases = v.querySelector("#lista-clases");
  const panel = v.querySelector("#panel-clase");
  const botonPapelera = v.querySelector("#b-papelera");
  const entradaImportar = v.querySelector("#i-importar");

  // --- Datos -------------------------------------------------------------------------
  async function cargarClases() {
    estado.resumen = await api.get(`${base}/clases`);
    estado.clases = estado.resumen.clases;
    if (!estado.clases.some((c) => c.id === estado.seleccionada)) estado.seleccionada = estado.clases[0]?.id ?? null;
    pintarClases();
    pintarCabecera();
  }

  async function cargarEjemplos() {
    estado.marcados.clear();
    if (estado.papelera) estado.ejemplos = await api.get(`${base}/papelera`);
    else if (estado.seleccionada) estado.ejemplos = await api.get(`${base}/clases/${estado.seleccionada}/ejemplos`);
    else estado.ejemplos = [];
    pintarPanel();
  }

  async function recargar() {
    await cargarClases();
    await cargarEjemplos();
  }

  // --- Cabecera: ocupación, papelera y consejos ------------------------------------------
  function pintarCabecera() {
    const r = estado.resumen;
    ocupacion.textContent = t("editor.ocupacion", { usado: tamano(r.ocupado), cuota: tamano(r.cuota) });
    if (tipo === "numeros") {
      columnasTexto.textContent = r.columnas?.length
        ? t("editor.columnas", { n: r.columnas.length, nombres: r.columnas.join(", ") })
        : t("editor.columnas_sin_definir");
    }
    botonPapelera.textContent = t("editor.papelera_n", { n: numero(r.en_papelera) });
    botonPapelera.classList.toggle("activo", estado.papelera);
    const consejos = [];
    if (estado.clases.length < 2) consejos.push(t("editor.consejo_dos_clases"));
    const pocas = estado.clases.filter((c) => c.num_ejemplos < MINIMO_RECOMENDADO).map((c) => c.nombre);
    if (pocas.length) consejos.push(t("editor.consejo_pocos", { minimo: MINIMO_RECOMENDADO, clases: pocas.join(", ") }));
    const cuentas = estado.clases.map((c) => c.num_ejemplos).filter((n) => n > 0);
    if (cuentas.length >= 2 && Math.max(...cuentas) > 3 * Math.min(...cuentas)) consejos.push(t("editor.consejo_desequilibrio"));
    if (tipo !== "texto" && estado.clases.length >= 1 &&
        !estado.clases.some((c) => NOMBRES_FONDO.includes(c.nombre.toLocaleLowerCase().split(" ")[0]))) {
      consejos.push(t("editor.consejo_fondo." + tipo));
    }
    if (r.ocupado > 0.9 * r.cuota) consejos.push(t("editor.consejo_cuota"));
    consejosLista.replaceChildren(...consejos.map((c) => Object.assign(document.createElement("li"), { textContent: c })));
  }
  const ocupacion = v.querySelector("#ocupacion");
  const columnasTexto = v.querySelector("#columnas");
  const consejosLista = v.querySelector("#consejos");

  // --- Lista de clases ---------------------------------------------------------------
  function pintarClases() {
    listaClases.replaceChildren();
    if (!estado.clases.length) listaClases.append(html(`<li class="vacio">${esc(t("editor.sin_clases"))}</li>`));
    estado.clases.forEach((c, i) => {
      const activa = !estado.papelera && c.id === estado.seleccionada;
      const li = html(`<li draggable="true" data-id="${c.id}">
        <button class="${activa ? "seleccionado" : ""}" aria-current="${activa}">
          <span class="nombre-clase">${esc(c.nombre)}</span>
          <span class="contador ${c.num_ejemplos < MINIMO_RECOMENDADO ? "pocos" : ""}">${numero(c.num_ejemplos)}</span>
        </button>
        <span class="orden">
          <button class="icono" data-mover="-1" ${i === 0 ? "disabled" : ""} aria-label="${esc(t("editor.subir_clase", { nombre: c.nombre }))}">↑</button>
          <button class="icono" data-mover="1" ${i === estado.clases.length - 1 ? "disabled" : ""} aria-label="${esc(t("editor.bajar_clase", { nombre: c.nombre }))}">↓</button>
        </span>
      </li>`).firstElementChild;
      li.querySelector("button").addEventListener("click", () => {
        estado.seleccionada = c.id;
        estado.papelera = false;
        pintarClases();
        pintarCabecera();
        cargarEjemplos().catch(avisoError);
      });
      for (const b of li.querySelectorAll("[data-mover]")) {
        b.addEventListener("click", () => reordenar(c.id, i + Number(b.dataset.mover)).catch(avisoError));
      }
      // Arrastrar una clase la reordena; soltar ejemplos sobre ella los mueve.
      li.addEventListener("dragstart", (e) => e.dataTransfer.setData("application/x-clase", String(c.id)));
      li.addEventListener("dragover", (e) => {
        if ([...e.dataTransfer.types].some((x) => x === "application/x-ejemplos" || x === "application/x-clase")) {
          e.preventDefault();
          li.classList.add("destino");
        }
      });
      li.addEventListener("dragleave", () => li.classList.remove("destino"));
      li.addEventListener("drop", (e) => {
        e.preventDefault();
        li.classList.remove("destino");
        const ejemplos = e.dataTransfer.getData("application/x-ejemplos");
        const clase = e.dataTransfer.getData("application/x-clase");
        if (ejemplos) moverA(JSON.parse(ejemplos), c.id).catch(avisoError);
        else if (clase && Number(clase) !== c.id) reordenar(Number(clase), i).catch(avisoError);
      });
      listaClases.append(li);
    });
  }

  async function reordenar(id, posicion) {
    const ids = estado.clases.map((c) => c.id).filter((x) => x !== id);
    ids.splice(Math.max(0, Math.min(posicion, ids.length)), 0, id);
    await api.put(`${base}/clases/orden`, { ids });
    aviso(t("editor.orden_guardado"));
    await cargarClases();
  }

  async function moverA(ids, claseId) {
    if (!ids.length || (claseId === estado.seleccionada && !estado.papelera)) return;
    await api.post(`${base}/ejemplos/mover`, { ids, clase_id: claseId });
    const destino = estado.clases.find((c) => c.id === claseId);
    aviso(t("editor.movidos", { n: ids.length, clase: destino?.nombre ?? "" }));
    await recargar();
  }

  // --- Panel de la clase o de la papelera ----------------------------------------------
  function pintarPanel() {
    if (estado.papelera) return pintarPapelera();
    const c = estado.clases.find((x) => x.id === estado.seleccionada);
    if (!c) {
      panel.replaceChildren(html(`<p class="vacio">${esc(t("editor.crea_primera_clase." + tipo))}</p>`));
      return;
    }
    const fuentes = {
      imagen: `<button class="secundario" data-captura="camara">📷 ${esc(t("editor.camara"))}</button>`,
      audio: `<button class="secundario" data-captura="microfono">🎤 ${esc(t("editor.microfono"))}</button>`,
      texto: "",
      numeros: "",
    };
    const contenido = html(`
      <div class="barra-titulo">
        <h2>${esc(c.nombre)} <span class="contador">${esc(t("editor.n_ejemplos", { n: numero(c.num_ejemplos) }))}</span></h2>
        <div class="botonera">
          ${botonIcono("renombrar", "renombrar", t("editor.renombrar_esta_clase"))}
          ${botonIcono("borrar-clase", "borrar", t("editor.borrar_clase"), { peligro: true })}
        </div>
      </div>
      ${CON_FORMULARIO.has(tipo) ? `
      <form class="formulario" id="f-frases">
        <label><span>${esc(t(tipo === "numeros" ? "editor.filas_etiqueta" : "editor.frases_etiqueta"))}</span>
          <textarea name="texto" rows="4" required ${tipo === "numeros" ? 'class="monoespaciada"' : ""}
            placeholder="${esc(t(tipo === "numeros" ? "editor.filas_ejemplo" : "editor.frases_ejemplo"))}"></textarea></label>
        <div class="botonera">${botonIcono("anadir-frases", "anadir", t(tipo === "numeros" ? "editor.anadir_filas" : "editor.anadir_frases"), { tipo: "submit", clase: "principal" })}</div>
      </form>` : ""}
      <div class="zona-subida" id="zona-subida" tabindex="0">
        <p>${esc(t("editor.arrastra_aqui." + tipo))}</p>
        <div class="botonera">
          <button class="secundario" data-accion="elegir">${esc(t("editor.elegir_archivos"))}</button>
          ${fuentes[tipo]}
        </div>
        ${tipo === "audio" ? `<label class="casilla"><input type="checkbox" id="c-palabras" ${estado.porPalabras ? "checked" : ""}> <span>${esc(t("editor.cortar_palabras"))}</span></label>` : ""}
        ${formatosAdmitidos(estado.resumen.extensiones, estado.resumen.max_archivo, estado.resumen.max_zip)}
        <input type="file" id="i-archivos" multiple accept="${ACEPTA[tipo]}" hidden>
        <progress id="progreso" max="1" value="0" hidden></progress>
      </div>
      <div class="barra-seleccion" id="barra-seleccion"></div>
      <div id="ejemplos"></div>`);
    const zona = contenido.querySelector("#zona-subida");
    const entrada = contenido.querySelector("#i-archivos");
    const progreso = contenido.querySelector("#progreso");
    contenido.querySelector("#c-palabras")?.addEventListener("change", (e) => { estado.porPalabras = e.target.checked; });
    contenido.querySelector("[data-accion=elegir]").addEventListener("click", () => entrada.click());
    entrada.addEventListener("change", () => {
      subir([...entrada.files], "archivo", progreso, true, estado.porPalabras).catch(avisoError);
      entrada.value = "";
    });
    zona.addEventListener("dragover", (e) => {
      if ([...e.dataTransfer.types].includes("Files")) { e.preventDefault(); zona.classList.add("encima"); }
    });
    zona.addEventListener("dragleave", () => zona.classList.remove("encima"));
    zona.addEventListener("drop", (e) => {
      e.preventDefault();
      zona.classList.remove("encima");
      if (e.dataTransfer.files.length) subir([...e.dataTransfer.files], "archivo", progreso, true, estado.porPalabras).catch(avisoError);
    });
    contenido.querySelector("[data-captura=camara]")?.addEventListener("click", () =>
      abrirCamara(c.nombre, (fotos) => subir(fotos, "camara", null, false)).catch(avisoError));
    contenido.querySelector("[data-captura=microfono]")?.addEventListener("click", () =>
      abrirMicrofono(c.nombre, (grabacion, palabras) => subir([grabacion], "microfono", null, true, palabras)).catch(avisoError));
    contenido.querySelector("#f-frases")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const area = e.target.elements.texto;
      try {
        const r = await api.post(`${base}/clases/${c.id}/frases`, { texto: area.value });
        mostrarResultado(r);
        area.value = "";
        await recargar();
      } catch (err) { avisoError(err); }
    });
    contenido.querySelector("[data-accion=renombrar]").addEventListener("click", () => renombrar(c).catch(avisoError));
    contenido.querySelector("[data-accion=borrar-clase]").addEventListener("click", () => borrarClase(c).catch(avisoError));
    panel.replaceChildren(contenido);
    pintarEjemplos();
  }

  function pintarPapelera() {
    const contenido = html(`
      <div class="barra-titulo">
        <h2>${esc(t("editor.papelera"))}</h2>
        ${botonIcono("vaciar", "borrar", t("editor.vaciar_papelera"), { peligro: true, extra: estado.ejemplos.length ? "" : "disabled" })}
      </div>
      <p class="ayuda">${esc(t("editor.papelera_ayuda"))}</p>
      <div class="barra-seleccion" id="barra-seleccion"></div>
      <div id="ejemplos"></div>`);
    contenido.querySelector("[data-accion=vaciar]").addEventListener("click", async () => {
      const ok = await dialogo({ titulo: t("editor.vaciar_papelera"), cuerpo: `<p>${esc(t("editor.confirmar_vaciar", { n: numero(estado.ejemplos.length) }))}</p>`, aceptar: "comun.borrar", peligro: true });
      if (!ok) return;
      try {
        const r = await api.delete(`${base}/papelera`);
        aviso(t("editor.papelera_vaciada", { n: numero(r.borrados) }));
        await recargar();
      } catch (e) { avisoError(e); }
    });
    panel.replaceChildren(contenido);
    pintarEjemplos();
  }

  function urlArchivo(m, miniatura = false) {
    return `${base}/ejemplos/${m.id}/${miniatura ? "miniatura" : "archivo"}`;
  }

  // Texto en el que busca el listado: la frase, el nombre del archivo, el origen y la clase.
  function buscable(m) {
    return [m.texto, m.nombre_original, t("origen_ejemplo." + m.origen), m.id, m.clase_nombre].filter(Boolean).join(" ");
  }

  function tarjetaEjemplo(m) {
    const marcado = estado.marcados.has(m.id);
    const etiqueta = estado.papelera ? `<span class="de-clase">${esc(m.clase_nombre)}</span>` : "";
    if (tipo === "imagen") {
      return `<li class="ejemplo imagen ${marcado ? "marcado" : ""}" data-id="${m.id}" data-buscar="${esc(buscable(m))}" draggable="${!estado.papelera}">
        <label><input type="checkbox" ${marcado ? "checked" : ""} aria-label="${esc(t("editor.seleccionar_ejemplo", { n: m.id }))}">
        <img src="${urlArchivo(m, true)}" alt="" loading="lazy" width="${m.ancho ?? 96}" height="${m.alto ?? 96}"></label>${etiqueta}</li>`;
    }
    if (tipo === "audio") {
      return `<li class="ejemplo sonido ${marcado ? "marcado" : ""}" data-id="${m.id}" data-buscar="${esc(buscable(m))}" draggable="${!estado.papelera}">
        <label><input type="checkbox" ${marcado ? "checked" : ""} aria-label="${esc(t("editor.seleccionar_ejemplo", { n: m.id }))}"></label>
        <button class="icono reproducir" data-reproducir="${m.id}" aria-label="${esc(t("editor.escuchar"))}">▶</button>
        <span class="nombre-ejemplo">${esc(m.origen === "archivo" || m.origen === "zip" ? m.nombre_original : `${t("origen_ejemplo." + m.origen)} ${m.id}`)}</span>${etiqueta}</li>`;
    }
    if (tipo === "numeros") {
      const valores = (m.texto ?? "").split(",");
      const nombres = estado.resumen.columnas ?? [];
      const detalle = valores.map((x, i) => `${nombres[i] ?? i + 1}: ${numeroFila(x)}`).join("; ");
      return `<li class="ejemplo frase fila-numeros ${marcado ? "marcado" : ""}" data-id="${m.id}" data-buscar="${esc(buscable(m))}" draggable="${!estado.papelera}" title="${esc(detalle)}">
        <label><input type="checkbox" ${marcado ? "checked" : ""} aria-label="${esc(detalle)}"> <span>${valores.map((x) => `<span class="valor">${esc(numeroFila(x))}</span>`).join("")}</span></label>${etiqueta}</li>`;
    }
    return `<li class="ejemplo frase ${marcado ? "marcado" : ""}" data-id="${m.id}" data-buscar="${esc(buscable(m))}" draggable="${!estado.papelera}">
      <label><input type="checkbox" ${marcado ? "checked" : ""}> <span>${esc(m.texto)}</span></label>${etiqueta}</li>`;
  }

  let listado = null;
  function pintarEjemplos() {
    listado = null;
    const caja = panel.querySelector("#ejemplos");
    if (!estado.ejemplos.length) {
      caja.replaceChildren(html(`<p class="vacio">${esc(t(estado.papelera ? "editor.papelera_vacia" : "editor.sin_ejemplos"))}</p>`));
    } else {
      // Se pintan todos los ejemplos; el listado enseña una página y filtra con la búsqueda.
      caja.replaceChildren(html(`<ul class="ejemplos ejemplos-${tipo}">${estado.ejemplos.map(tarjetaEjemplo).join("")}</ul>`));
      const ul = caja.querySelector("ul");
      listado = paginar(ul, { clave: `editor-ejemplos-${tipo}`, alCambiar: () => listado && pintarSeleccion() });
      ul.addEventListener("change", (e) => {
        const li = e.target.closest("li");
        if (!li) return;
        const id = Number(li.dataset.id);
        if (e.target.checked) estado.marcados.add(id); else estado.marcados.delete(id);
        li.classList.toggle("marcado", e.target.checked);
        pintarSeleccion();
      });
      ul.addEventListener("click", (e) => {
        const id = e.target.dataset?.reproducir;
        if (id) new Audio(`${base}/ejemplos/${id}/archivo`).play().catch(() => {});
      });
      ul.addEventListener("dragstart", (e) => {
        const li = e.target.closest("li");
        if (!li) return;
        const id = Number(li.dataset.id);
        const ids = estado.marcados.has(id) ? [...estado.marcados] : [id];
        e.dataTransfer.setData("application/x-ejemplos", JSON.stringify(ids));
        e.dataTransfer.effectAllowed = "move";
      });
    }
    pintarSeleccion();
  }

  function idsCoincidentes() {
    return listado ? listado.coincidentes().map((li) => Number(li.dataset.id)) : estado.ejemplos.map((m) => m.id);
  }
  function todosMarcados() {
    const ids = idsCoincidentes();
    return ids.length > 0 && ids.every((id) => estado.marcados.has(id));
  }

  function pintarSeleccion() {
    const barra = panel.querySelector("#barra-seleccion");
    if (!barra) return;
    const n = estado.marcados.size;
    const opciones = estado.clases.filter((c) => estado.papelera || c.id !== estado.seleccionada)
      .map((c) => `<option value="${c.id}">${esc(c.nombre)}</option>`).join("");
    const contenido = html(`
      <button class="enlace" data-accion="todos" ${estado.ejemplos.length ? "" : "disabled"}>${esc(t(todosMarcados() ? "editor.quitar_seleccion" : "editor.seleccionar_todos"))}</button>
      <span class="ayuda">${esc(t("editor.n_seleccionados", { n: numero(n) }))}</span>
      ${estado.papelera ? `
        <button class="secundario" data-accion="restaurar" ${n ? "" : "disabled"}>${esc(t("editor.restaurar"))}</button>
        <button class="peligro" data-accion="borrar-def" ${n ? "" : "disabled"}>${esc(t("editor.borrar_definitivamente"))}</button>` : `
        ${opciones ? `<label class="mover-a"><span>${esc(t("editor.mover_a"))}</span><select ${n ? "" : "disabled"}>${opciones}</select></label>
        ${botonIcono("mover", "mover", t("editor.mover_seleccion"), { clase: "contorno", extra: n ? "" : "disabled" })}` : ""}
        ${botonIcono("papelera", "papelera", t("editor.a_la_papelera"), { clase: "contorno peligro-suave", extra: n ? "" : "disabled" })}`}`);
    contenido.querySelector("[data-accion=todos]").addEventListener("click", () => {
      // «Seleccionar todos» marca los que coinciden con la búsqueda (en todas las páginas).
      const ids = idsCoincidentes();
      const todos = todosMarcados();
      for (const id of ids) if (todos) estado.marcados.delete(id); else estado.marcados.add(id);
      for (const li of panel.querySelectorAll("#ejemplos li[data-id]")) {
        const marcado = estado.marcados.has(Number(li.dataset.id));
        li.classList.toggle("marcado", marcado);
        li.querySelector("input[type=checkbox]").checked = marcado;
      }
      pintarSeleccion();
    });
    const ids = () => [...estado.marcados];
    contenido.querySelector("[data-accion=mover]")?.addEventListener("click", () =>
      moverA(ids(), Number(barra.querySelector("select").value)).catch(avisoError));
    contenido.querySelector("[data-accion=papelera]")?.addEventListener("click", async () => {
      try {
        await api.post(`${base}/ejemplos/papelera`, { ids: ids() });
        aviso(t("editor.a_papelera_n", { n: ids().length }));
        await recargar();
      } catch (e) { avisoError(e); }
    });
    contenido.querySelector("[data-accion=restaurar]")?.addEventListener("click", async () => {
      try {
        const r = await api.post(`${base}/papelera/restaurar`, { ids: ids() });
        aviso(t("editor.restaurados", { n: ids().length }));
        if (r.clases_creadas.length) aviso(t("editor.clases_creadas", { clases: r.clases_creadas.join(", ") }));
        await recargar();
      } catch (e) { avisoError(e); }
    });
    contenido.querySelector("[data-accion=borrar-def]")?.addEventListener("click", async () => {
      const ok = await dialogo({ titulo: t("editor.borrar_definitivamente"), cuerpo: `<p>${esc(t("editor.confirmar_borrar_def", { n: numero(n) }))}</p>`, aceptar: "comun.borrar", peligro: true });
      if (!ok) return;
      try {
        await api.post(`${base}/papelera/borrar`, { ids: ids() });
        aviso(t("editor.borrados_def", { n: numero(n) }));
        await recargar();
      } catch (e) { avisoError(e); }
    });
    barra.replaceChildren(contenido);
  }

  // --- Acciones ----------------------------------------------------------------------
  // Sube archivos a la clase seleccionada en lotes, para mostrar el progreso y no superar límites.
  async function subir(archivos, origen, progreso, avisar = true, porPalabras = false) {
    const claseId = estado.seleccionada;
    if (!archivos.length || !claseId) return;
    // Los .zip pueden tardar en procesarse: cada uno se sube aparte con su ventana de progreso.
    const zips = archivos.filter((a) => a.name.toLowerCase().endsWith(".zip"));
    archivos = archivos.filter((a) => !zips.includes(a));
    const lotes = [];
    for (let i = 0; i < archivos.length; i += 20) lotes.push(archivos.slice(i, i + 20));
    const total = { anadidas: 0, duplicadas: 0, rechazadas: [], clases_creadas: [] };
    if (progreso) progreso.hidden = false;
    try {
      for (const zip of zips) {
        const f = new FormData();
        f.append("origen", origen);
        f.append("archivos", zip, zip.name);
        const r = await subirConProgreso(`${base}/clases/${claseId}/ejemplos`, f, t("progreso.titulo_importar", { nombre: zip.name }));
        total.anadidas += r.anadidas;
        total.duplicadas += r.duplicadas;
        total.rechazadas.push(...r.rechazadas);
        total.clases_creadas.push(...r.clases_creadas);
      }
      for (const [i, lote] of lotes.entries()) {
        const f = new FormData();
        f.append("origen", origen);
        if (porPalabras) f.append("por_palabras", "true");
        for (const a of lote) f.append("archivos", a, a.name);
        const r = await api.archivos(`${base}/clases/${claseId}/ejemplos`, f,
          (x) => progreso && (progreso.value = (i + x) / lotes.length));
        total.anadidas += r.anadidas;
        total.duplicadas += r.duplicadas;
        total.rechazadas.push(...r.rechazadas);
        total.clases_creadas.push(...r.clases_creadas);
      }
    } finally {
      if (progreso) progreso.hidden = true;
    }
    if (avisar) mostrarResultado(total);
    await recargar();
    return total;
  }

  function mostrarResultado(r) {
    const partes = [t("editor.resultado_anadidos", { n: numero(r.anadidas) })];
    if (r.duplicadas) partes.push(t("editor.resultado_duplicados", { n: numero(r.duplicadas) }));
    if (r.clases_creadas?.length) partes.push(t("editor.clases_creadas", { clases: r.clases_creadas.join(", ") }));
    aviso(partes.join(" "), r.anadidas ? "info" : "error");
    if (r.rechazadas.length) {
      dialogo({
        titulo: t("editor.rechazados_titulo", { n: numero(r.rechazadas.length) }), cancelar: null, aceptar: "comun.cerrar",
        cuerpo: `<ul class="rechazados">${r.rechazadas.map((x) => `<li><strong>${esc(x.archivo)}</strong>: ${esc(t(x.motivo))}</li>`).join("")}</ul>`,
      });
    }
  }

  // Nombres de las columnas (proyectos de números). Sin filas también se puede cambiar su número.
  async function cambiarColumnas() {
    const actuales = estado.resumen.columnas ?? [];
    const hayFilas = estado.clases.some((c) => c.num_ejemplos > 0) || estado.resumen.en_papelera > 0;
    const d = await dialogo({ titulo: t("editor.cambiar_columnas"),
      cuerpo: `<p class="ayuda">${esc(t(hayFilas ? "editor.columnas_ayuda_fijas" : "editor.columnas_ayuda", { n: actuales.length }))}</p>
        <label class="formulario"><span>${esc(t("editor.columnas_nombres"))}</span>
        <input name="nombres" required value="${esc(actuales.join(", "))}" placeholder="${esc(t("editor.columnas_ejemplo"))}"></label>` });
    if (!d) return;
    const nombres = d.nombres.split(/[,;]/).map((x) => x.trim()).filter(Boolean);
    const r = await api.put(`${base}/columnas`, { nombres });
    aviso(t("editor.columnas_guardadas", { nombres: r.columnas.join(", ") }));
    await recargar();
  }

  async function renombrar(c) {
    const d = await dialogo({ titulo: t("editor.renombrar_clase", { nombre: c.nombre }),
      cuerpo: `<label class="formulario"><span>${esc(t("editor.nombre_clase"))}</span><input name="nombre" required maxlength="60" value="${esc(c.nombre)}"></label>` });
    if (!d || !d.nombre.trim() || d.nombre.trim() === c.nombre) return;
    const nueva = await api.patch(`${base}/clases/${c.id}`, { nombre: d.nombre });
    aviso(t("editor.clase_renombrada", { antes: c.nombre, nombre: nueva.nombre }));
    await cargarClases();
    pintarPanel();
  }

  async function borrarClase(c) {
    const ok = await dialogo({ titulo: t("editor.borrar_clase"), cuerpo: `<p>${esc(t("editor.confirmar_borrar_clase", { nombre: c.nombre, n: numero(c.num_ejemplos) }))}</p>`, aceptar: "comun.borrar", peligro: true });
    if (!ok) return;
    await api.delete(`${base}/clases/${c.id}`);
    aviso(t("editor.clase_borrada", { nombre: c.nombre }));
    estado.seleccionada = null;
    await recargar();
  }

  // --- Eventos generales -------------------------------------------------------------
  v.querySelector("#f-clase").addEventListener("submit", async (e) => {
    e.preventDefault();
    const campo = e.target.elements.nombre;
    try {
      const c = await api.post(`${base}/clases`, { nombre: campo.value });
      aviso(t("editor.clase_creada", { nombre: c.nombre }));
      campo.value = "";
      estado.seleccionada = c.id;
      estado.papelera = false;
      await recargar();
    } catch (err) { avisoError(err); }
  });
  botonPapelera.addEventListener("click", () => {
    estado.papelera = !estado.papelera;
    pintarClases();
    pintarCabecera();
    cargarEjemplos().catch(avisoError);
  });
  v.querySelector("#b-instrucciones").addEventListener("click", async () => {
    try {
      if (esDocente) await instruccionesDocente(proyecto);
      else {
        const { texto } = await api.get("/api/proyecto/instrucciones");
        await verInstrucciones(proyecto.nombre, texto);
      }
    } catch (e) { avisoError(e); }
  });
  v.querySelector("#b-importar").addEventListener("click", () => entradaImportar.click());
  v.querySelector("#b-microbit")?.addEventListener("click", () => {
    registrarConMicrobit(base, estado.resumen, estado.clases).catch(avisoError);
  });
  v.querySelector("#b-cyberpi")?.addEventListener("click", () => {
    registrarConCyberpi(base, estado.resumen, estado.clases).catch(avisoError);
  });
  v.querySelector("#b-kit-arduino")?.addEventListener("click", () => {
    registrarConKitArduino(base, estado.resumen, estado.clases).catch(avisoError);
  });
  v.querySelector("#b-kit-microbit")?.addEventListener("click", () => {
    registrarConKitMicrobit(base, estado.resumen, estado.clases).catch(avisoError);
  });
  v.querySelector("[data-accion=columnas]")?.addEventListener("click", () => cambiarColumnas().catch(avisoError));
  // La exportación se descarga con fetch para poder avisar del resultado.
  v.querySelector("#b-exportar").addEventListener("click", async (e) => {
    const boton = e.currentTarget;
    boton.disabled = true;
    try {
      const { blob, nombre } = await descargarConProgreso(`${base}/exportar`, t("progreso.titulo_exportar", { nombre: proyecto.nombre }));
      const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: nombre ?? `${proyecto.nombre}.zip` });
      document.body.append(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(enlace.href), 10_000);
      aviso(t("editor.exportado", { tamano: tamano(blob.size) }));
    } catch (err) { avisoError(err); } finally { boton.disabled = false; }
  });
  v.querySelector("[data-accion=renombrar-proyecto]")?.addEventListener("click", async () => {
    const nuevo = await renombrarProyecto(proyecto);
    if (nuevo) {
      proyecto.nombre = nuevo.nombre;
      nombreProyecto.textContent = nuevo.nombre;
    }
  });
  const nombreProyecto = v.querySelector("#nombre-proyecto");
  entradaImportar.addEventListener("change", async () => {
    const archivo = entradaImportar.files[0];
    entradaImportar.value = "";
    if (!archivo) return;
    const f = new FormData();
    f.append("archivo", archivo, archivo.name);
    try {
      mostrarResultado(await subirConProgreso(`${base}/importar`, f, t("progreso.titulo_importar", { nombre: archivo.name })));
      await recargar();
    } catch (e) { avisoError(e); }
  });

  await recargar();
  return v;
}
