// Traducciones: diccionarios clave-valor en /locales/<idioma>.json.
// En el HTML: atributo data-i18n con la clave (texto), data-i18n-placeholder, data-i18n-title, data-i18n-aria-label.

// Lista de idiomas que publica el servidor (un .json por idioma en /locales).
let IDIOMAS = ["es"];
let textos = {};
let idiomaActual = "es";

export function idioma() {
  return idiomaActual;
}

export function definirIdiomas(codigos) {
  if (codigos?.length) IDIOMAS = codigos;
}

export async function cargarIdioma(pedido) {
  const elegido = IDIOMAS.includes(pedido) ? pedido : IDIOMAS.includes(pedido?.slice(0, 2)) ? pedido.slice(0, 2) : "es";
  if (elegido === idiomaActual && Object.keys(textos).length) return;
  // Si a un idioma le falta algún texto, se usa el castellano.
  // «no-cache» pregunta siempre al servidor si han cambiado: con un diccionario de la versión
  // anterior, los textos nuevos se verían como su clave («recursos.numeros_n»).
  const leer = async (i) => (await fetch(`/locales/${i}.json`, { cache: "no-cache" })).json();
  textos = elegido === "es" ? await leer("es") : { ...(await leer("es")), ...(await leer(elegido)) };
  idiomaActual = elegido;
  document.documentElement.lang = idiomaActual;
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
