// Traducciones: diccionarios clave-valor en /locales/<idioma>.json.
// En el HTML: atributo data-i18n con la clave (texto), data-i18n-placeholder, data-i18n-title, data-i18n-aria-label.

export const IDIOMAS = ["es", "en"];
let textos = {};
let idiomaActual = "es";

export function idioma() {
  return idiomaActual;
}

export async function cargarIdioma(preferido) {
  const pedido = preferido || localStorage.getItem("idioma") || navigator.language.slice(0, 2);
  idiomaActual = IDIOMAS.includes(pedido) ? pedido : "es";
  const respuesta = await fetch(`/locales/${idiomaActual}.json`);
  textos = await respuesta.json();
  document.documentElement.lang = idiomaActual;
  localStorage.setItem("idioma", idiomaActual);
  traducir(document);
}

// t("clave", {nombre: "Ana"}) sustituye {nombre} en el texto.
export function t(clave, datos = {}) {
  const texto = textos[clave] ?? clave;
  return texto.replace(/\{(\w+)\}/g, (_, k) => (k in datos ? String(datos[k]) : `{${k}}`));
}

export function traducir(raiz) {
  for (const el of raiz.querySelectorAll("[data-i18n]")) el.textContent = t(el.dataset.i18n);
  for (const atributo of ["placeholder", "title", "aria-label"]) {
    for (const el of raiz.querySelectorAll(`[data-i18n-${atributo}]`)) {
      el.setAttribute(atributo, t(el.getAttribute(`data-i18n-${atributo}`)));
    }
  }
}
