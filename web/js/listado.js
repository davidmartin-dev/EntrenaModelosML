// Listados con búsqueda y paginación en el navegador.
//
// El listado se pinta entero (todas las filas en el HTML) y aquí solo se ocultan las que no tocan:
// así la selección de elementos y las búsquedas funcionan sin volver a pedir ni pintar nada.
// Las tablas se ordenan pulsando los títulos de las columnas, también sin volver a pedirlas.
// Las preferencias de cada listado (tamaño de página, búsqueda, página y orden) se guardan en la sesión
// del navegador con la clave del listado y se borran al salir.
import { t } from "./i18n.js";
import { esc } from "./ui.js";

const TAMANOS = [10, 20, 50, 100, 0]; // 0 = todos
const PREFIJO = "emml-listado-";
let enfocado = null; // clave del listado cuya búsqueda tiene el foco (para no perderlo al repintar)

const normalizar = (s) => String(s ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase();

function leer(clave) {
  try {
    return { tam: 10, q: "", pagina: 1, ...JSON.parse(sessionStorage.getItem(PREFIJO + clave) ?? "{}") };
  } catch {
    return { tam: 10, q: "", pagina: 1 };
  }
}

function guardar(clave, prefs) {
  sessionStorage.setItem(PREFIJO + clave, JSON.stringify(prefs));
}

// Se llama al cerrar la sesión.
export function olvidarPreferencias() {
  for (const k of Object.keys(sessionStorage)) if (k.startsWith("emml-")) sessionStorage.removeItem(k);
}

// Valor por el que se ordena una celda: data-orden (fechas, tamaños, porcentajes...) o, si no lo lleva,
// el número entero de las celdas .num y el texto de las demás.
function valorCelda(celda) {
  if (!celda) return "";
  if (celda.dataset.orden !== undefined) {
    const v = celda.dataset.orden;
    return v !== "" && !Number.isNaN(Number(v)) ? Number(v) : v;
  }
  const texto = celda.textContent.trim();
  if (!celda.classList.contains("num")) return texto;
  const cifras = texto.replace(/\D/g, "");
  return cifras === "" ? "" : Number(cifras) * (/^[-−]/.test(texto) ? -1 : 1);
}

// Los valores vacíos («Nunca», «—») van siempre al final.
function comparar(a, b, desc) {
  if (a === "" || b === "") return (a === "") - (b === "");
  const c = typeof a === "number" && typeof b === "number" ? a - b
    : String(a).localeCompare(String(b), document.documentElement.lang, { numeric: true, sensitivity: "base" });
  return desc ? -c : c;
}

/**
 * Ordena una tabla ya pintada al pulsar los títulos de sus columnas (otra pulsación invierte el orden).
 * La elección se recuerda con la clave del listado hasta cerrar la sesión. No hace falta llamarla en las
 * tablas de paginar(). Una columna sin título, o con data-sin-orden en su <th>, no ordena.
 */
export function ordenar(tabla, { clave, alOrdenar } = {}) {
  const cabeceras = [...(tabla.tHead?.rows[0]?.cells ?? [])];
  const cuerpo = tabla.tBodies[0];
  if (!cuerpo) return;
  const original = [...cuerpo.rows].filter((f) => !f.classList.contains("fila-detalle"));
  const detalles = new Map(original.map((f) => {
    const extra = [];
    for (let s = f.nextElementSibling; s?.classList.contains("fila-detalle"); s = s.nextElementSibling) extra.push(s);
    return [f, extra];
  }));

  function aplicar({ col, desc }) {
    cabeceras.forEach((th, i) => {
      if (i === col) th.setAttribute("aria-sort", desc ? "descending" : "ascending");
      else th.removeAttribute("aria-sort");
    });
    const valores = new Map(original.map((f) => [f, valorCelda(f.cells[col])]));
    const filas = [...original].sort((a, b) => comparar(valores.get(a), valores.get(b), desc));
    cuerpo.append(...filas.flatMap((f) => [f, ...detalles.get(f)]));
    alOrdenar?.(filas);
  }

  cabeceras.forEach((th, col) => {
    if (!th.textContent.trim() || th.dataset.sinOrden !== undefined) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "ordenar";
    b.title = t("listado.ordenar");
    b.append(...th.childNodes);
    th.append(b);
    b.addEventListener("click", () => {
      const orden = { col, desc: th.getAttribute("aria-sort") === "ascending" };
      guardar(clave, { ...leer(clave), orden });
      aplicar(orden);
    });
  });
  const { orden } = leer(clave);
  if (orden && cabeceras[orden.col]?.querySelector(".ordenar")) aplicar(orden);
}

// Botones de página: primera, anterior, una ventana de páginas alrededor de la actual, siguiente y última.
function botonesPaginas(actual, total) {
  const paginas = new Set([1, total, actual - 1, actual, actual + 1]);
  if (actual <= 3) [2, 3, 4].forEach((p) => paginas.add(p));
  if (actual >= total - 2) [total - 1, total - 2, total - 3].forEach((p) => paginas.add(p));
  const lista = [...paginas].filter((p) => p >= 1 && p <= total).sort((a, b) => a - b);
  const salida = [];
  let anterior = 0;
  for (const p of lista) {
    if (p - anterior > 1) salida.push(`<span class="puntos" aria-hidden="true">…</span>`);
    salida.push(`<button type="button" class="pagina${p === actual ? " actual" : ""}" data-pagina="${p}"
      ${p === actual ? 'aria-current="page"' : ""} aria-label="${esc(t("listado.pagina", { n: p }))}">${p}</button>`);
    anterior = p;
  }
  return salida.join("");
}

/**
 * Añade búsqueda y paginación a un listado ya pintado.
 * - lista: la tabla o la lista (<ul>) con todos los elementos.
 * - clave: nombre del listado para guardar sus preferencias.
 * - items: selector de los elementos (por defecto, las filas del cuerpo de la tabla o los <li>).
 *   Las filas con la clase «fila-detalle» siguen a la fila anterior.
 * - texto(elemento): texto en el que buscar (por defecto, data-buscar o el texto visible).
 * - alCambiar(): se llama cada vez que cambian los elementos visibles.
 * Devuelve { coincidentes(), aplicar() }.
 */
export function paginar(lista, { clave, items, texto, alCambiar } = {}) {
  const selector = items ?? (lista.tagName === "TABLE" ? ":scope > tbody > tr:not(.fila-detalle)" : ":scope > li");
  let elementos = [...lista.querySelectorAll(selector)];
  const detalles = new Map(elementos.map((el) => {
    const extra = [];
    for (let s = el.nextElementSibling; s && s.classList.contains("fila-detalle"); s = s.nextElementSibling) extra.push(s);
    return [el, extra];
  }));
  const textos = new Map(elementos.map((el) => [el, normalizar(texto ? texto(el) : (el.dataset.buscar ?? el.textContent))]));
  let prefs = leer(clave);
  lista.classList.add("listado");

  const ancla = lista.closest(".tabla-desplazable") ?? lista;
  const barra = document.createElement("div");
  barra.className = "listado-barra";
  barra.innerHTML = `
    <label class="listado-buscar"><span class="oculto-visual">${esc(t("listado.buscar"))}</span>
      <input type="search" placeholder="${esc(t("listado.buscar"))}" data-listado="${esc(clave)}" value="${esc(prefs.q)}"></label>
    <label class="listado-tamano"><span>${esc(t("listado.mostrar"))}</span>
      <select>${TAMANOS.map((n) => `<option value="${n}" ${n === prefs.tam ? "selected" : ""}>${esc(n ? String(n) : t("listado.todos"))}</option>`).join("")}</select></label>`;
  const nav = document.createElement("nav");
  nav.className = "listado-nav";
  nav.setAttribute("aria-label", t("listado.paginas"));
  ancla.before(barra);
  ancla.after(nav);

  const buscador = barra.querySelector("input");
  let coinciden = elementos;

  function aplicar() {
    const terminos = normalizar(prefs.q).split(/\s+/).filter(Boolean);
    coinciden = elementos.filter((el) => terminos.every((x) => textos.get(el).includes(x)));
    const tam = prefs.tam || coinciden.length || 1;
    const paginas = Math.max(1, Math.ceil(coinciden.length / tam));
    prefs.pagina = Math.min(Math.max(1, prefs.pagina), paginas);
    const desde = (prefs.pagina - 1) * tam;
    const visibles = new Set(coinciden.slice(desde, desde + tam));
    let n = 0;
    for (const el of elementos) {
      const ver = visibles.has(el);
      el.hidden = !ver;
      el.classList.toggle("banda", ver && n++ % 2 === 1);
      for (const d of detalles.get(el)) d.hidden = !ver;
    }
    const resumen = coinciden.length
      ? t(prefs.q ? "listado.resumen_filtrado" : "listado.resumen",
        { desde: desde + 1, hasta: Math.min(desde + tam, coinciden.length), total: coinciden.length, de: elementos.length })
      : t("listado.sin_coincidencias", { termino: prefs.q });
    nav.innerHTML = `<span class="listado-resumen" aria-live="polite">${esc(resumen)}</span>
      ${paginas > 1 ? `<span class="listado-paginas">
        <button type="button" class="pagina" data-pagina="${prefs.pagina - 1}" ${prefs.pagina === 1 ? "disabled" : ""} aria-label="${esc(t("listado.anterior"))}" title="${esc(t("listado.anterior"))}">‹</button>
        ${botonesPaginas(prefs.pagina, paginas)}
        <button type="button" class="pagina" data-pagina="${prefs.pagina + 1}" ${prefs.pagina === paginas ? "disabled" : ""} aria-label="${esc(t("listado.siguiente"))}" title="${esc(t("listado.siguiente"))}">›</button>
      </span>` : ""}`;
    guardar(clave, prefs);
    alCambiar?.();
  }

  let espera;
  buscador.addEventListener("input", () => {
    clearTimeout(espera);
    espera = setTimeout(() => { prefs.q = buscador.value; prefs.pagina = 1; aplicar(); }, 150);
  });
  buscador.addEventListener("focus", () => { enfocado = clave; });
  buscador.addEventListener("blur", () => setTimeout(() => { if (buscador.isConnected && enfocado === clave) enfocado = null; }, 0));
  barra.querySelector("select").addEventListener("change", (ev) => {
    prefs.tam = Number(ev.target.value);
    prefs.pagina = 1;
    aplicar();
  });
  nav.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-pagina]");
    if (!b || b.disabled) return;
    prefs.pagina = Number(b.dataset.pagina);
    aplicar();
    nav.querySelector(".pagina.actual")?.focus();
  });

  // Con un orden guardado, ordenar() ya llama a aplicar().
  let pintado = false;
  if (lista.tagName === "TABLE") {
    ordenar(lista, { clave, alOrdenar: (filas) => {
      elementos = filas;
      prefs = { ...leer(clave), pagina: pintado ? 1 : prefs.pagina };
      aplicar();
      pintado = true;
    } });
  }
  if (!pintado) aplicar();
  pintado = true;
  // Si el listado se ha repintado mientras se escribía en su búsqueda, el foco vuelve a ella.
  if (enfocado === clave) {
    buscador.focus();
    buscador.setSelectionRange(buscador.value.length, buscador.value.length);
  }
  return { coincidentes: () => coinciden, aplicar };
}
