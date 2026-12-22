// Listados con búsqueda y paginación en el navegador.
//
// El listado se pinta entero (todas las filas en el HTML) y aquí solo se ocultan las que no tocan:
// así la selección de elementos y las búsquedas funcionan sin volver a pedir ni pintar nada.
// Las preferencias de cada listado (tamaño de página, búsqueda y página) se guardan en la sesión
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
  const elementos = [...lista.querySelectorAll(selector)];
  const detalles = new Map(elementos.map((el) => {
    const extra = [];
    for (let s = el.nextElementSibling; s && s.classList.contains("fila-detalle"); s = s.nextElementSibling) extra.push(s);
    return [el, extra];
  }));
  const textos = new Map(elementos.map((el) => [el, normalizar(texto ? texto(el) : (el.dataset.buscar ?? el.textContent))]));
  const prefs = leer(clave);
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

  aplicar();
  // Si el listado se ha repintado mientras se escribía en su búsqueda, el foco vuelve a ella.
  if (enfocado === clave) {
    buscador.focus();
    buscador.setSelectionRange(buscador.value.length, buscador.value.length);
  }
  return { coincidentes: () => coinciden, aplicar };
}
