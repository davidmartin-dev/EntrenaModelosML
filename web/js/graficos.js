// Gráficos de los modelos (ADR 0027). El servidor da el dibujo en SVG y aquí se elige cuál ver, se señala encima
// el recorrido de una fila sin volver a pedirlo y se descarga. Los colores del tema claro van en el SVG; los
// del oscuro, en estilos.css.
import { api } from "./api.js";
import { idioma, t } from "./i18n.js";
import { aviso, avisoError, dialogo, esc, html } from "./ui.js";

const TINTA = "#1d2321";
const PASO = 450;   // ms entre un nodo y el siguiente al recorrer un árbol
const numero = (n, cifras = 4) => Number(n).toLocaleString(document.documentElement.lang, { maximumSignificantDigits: cifras });
const porcentaje = (x) => `${Math.round(x * 100)} %`;
const quieto = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

function leerSvg(texto) {
  const doc = new DOMParser().parseFromString(texto, "image/svg+xml");
  if (doc.querySelector("parsererror")) throw { clave: "error.grafico_no_disponible" };
  return document.importNode(doc.documentElement, true);
}

function descargar(svg, nombre) {
  const copia = svg.cloneNode(true);
  copia.querySelectorAll("[tabindex]").forEach((el) => { el.removeAttribute("tabindex"); el.removeAttribute("role"); });
  const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copia)], { type: "image/svg+xml" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = `${nombre.replace(/[^\p{L}\p{N} _-]+/gu, "").trim() || "modelo"}.svg`;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// --- Señalar sobre el dibujo ---------------------------------------------------------------
// Se cambian atributos, no clases, para que el SVG descargado también los lleve.

function resaltarArbol(raiz, camino, { animar = false } = {}) {
  const grupos = [...raiz.querySelectorAll("[data-nodo]")];
  const ramas = [...raiz.querySelectorAll("[data-rama]")];
  const en = new Set(camino.map(String));
  grupos.forEach((g) => { if (!en.has(g.dataset.nodo)) g.setAttribute("opacity", "0.35"); });
  const encender = (i) => {
    const rama = ramas.find((x) => x.dataset.rama === String(i));
    rama?.setAttribute("stroke", TINTA);
    rama?.setAttribute("class", "g-corte");
    if (rama && Number(rama.getAttribute("stroke-width")) < 3) rama.setAttribute("stroke-width", "3");
    grupos.find((g) => g.dataset.nodo === String(i))?.querySelector("rect")?.setAttribute("stroke-width", "4");
  };
  if (!animar || quieto()) { camino.forEach(encender); return; }
  camino.forEach((i, k) => setTimeout(() => encender(i), k * PASO));
}

function resaltarBosque(svg, caminos) {
  svg.querySelectorAll("[data-arbol]").forEach((g) => resaltarArbol(g, caminos[Number(g.dataset.arbol)] ?? []));
}

function resaltarRed(svg, r) {
  const ultima = r.neuronas.length - 1;
  r.neuronas.forEach((capa, c) => {
    for (const [k, valor] of Object.entries(capa)) {
      const g = svg.querySelector(`[data-neurona="${c}-${k}"]`);
      if (!g) continue;
      const relleno = g.querySelector("[data-relleno]");
      if (relleno) {
        relleno.setAttribute("r", (Math.abs(valor) * Number(relleno.dataset.relleno)).toFixed(1));
        if (valor < 0) relleno.setAttribute("fill-opacity", "0.35");
      }
      const cifra = g.querySelector("[data-cifra]");
      if (cifra) cifra.textContent = c === ultima ? porcentaje(r.probabilidades[k]) : numero(r.valores[k]);
      if (c === ultima && Number(k) === r.clase) g.querySelector("circle").setAttribute("stroke-width", "5");
      // Una neurona apagada no aporta nada: sus conexiones casi desaparecen.
      if (c < ultima && Math.abs(valor) < 0.02) {
        svg.querySelectorAll(`[data-de="${c}-${k}"]`).forEach((l) => l.setAttribute("stroke-opacity", "0.06"));
      }
    }
  });
}

// --- Explicación escrita del recorrido -------------------------------------------------------

function textoRecorrido(r, info, tipo, detalle) {
  const clase = (k) => esc(info.clases[k]);
  const partes = [`<p class="veredicto">${t("grafico.dice", { clase: `<strong>${clase(r.clase)}</strong>`, seguridad: porcentaje(r.probabilidades[r.clase]) })}</p>`];
  if (r.pasos && tipo === "arbol") {
    partes.push(`<ol class="pasos-arbol">${r.pasos.map((p) => `<li>${esc(t(p.si ? "grafico.paso_si" : "grafico.paso_no",
      { columna: p.columna, valor: numero(p.valor), limite: numero(p.limite) }))}</li>`).join("")}</ol>`);
  }
  if (r.votos && info.arboles > 1) {
    const orden = r.votos.map((n, k) => [n, k]).filter(([n]) => n).sort((a, b) => b[0] - a[0]);
    partes.push(`<ul>${orden.map(([n, k]) => `<li>${esc(t("grafico.votos", { n, total: info.arboles, clase: info.clases[k] }))}</li>`).join("")}</ul>`);
  }
  if (r.vecinos) {
    const pesos = r.vecinos.map((v) => 1 / (v.distancia + 1e-6));
    const suma = pesos.reduce((a, b) => a + b, 0);
    partes.push(`<div class="tabla-desplazable"><table class="tabla"><thead><tr><th scope="col">${esc(t("grafico.vecino"))}</th>
      <th scope="col">${esc(t("grafico.distancia"))}</th>${detalle ? `<th scope="col">${esc(t("grafico.cuenta_vecino"))}</th>` : ""}</tr></thead>
      <tbody>${r.vecinos.map((v, i) => `<tr><th scope="row">${clase(v.clase)}</th><td>${esc(numero(v.distancia, 3))}</td>
        ${detalle ? `<td>${porcentaje(pesos[i] / suma)}</td>` : ""}</tr>`).join("")}</tbody></table></div>`);
  }
  if (r.cuenta && tipo === "red" && detalle) {
    const c = r.cuenta;
    partes.push(`<h4>${esc(t("grafico.cuenta_titulo", { clase: info.clases[r.clase] }))}</h4>
      <div class="tabla-desplazable"><table class="tabla"><thead><tr><th scope="col">${esc(t("grafico.neurona"))}</th><th scope="col">${esc(t("grafico.activacion"))}</th>
      <th scope="col">${esc(t("grafico.peso"))}</th><th scope="col">${esc(t("grafico.producto"))}</th></tr></thead><tbody>
      ${c.sumandos.map((x) => `<tr><th scope="row">${x.neurona + 1}</th><td>${numero(x.activacion, 3)}</td><td>× ${numero(x.peso, 3)}</td><td>${numero(x.producto, 3)}</td></tr>`).join("")}
      <tr><th scope="row" colspan="3">${esc(t("grafico.cuenta_resto"))}</th><td>${numero(c.resto, 3)}</td></tr>
      <tr><th scope="row" colspan="3">${esc(t("grafico.cuenta_sesgo"))}</th><td>${numero(c.sesgo, 3)}</td></tr>
      <tr class="fila-total"><th scope="row" colspan="3">${esc(t("pruebas.total"))}</th><td><strong>${numero(c.total, 3)}</strong></td></tr></tbody></table></div>
      <p class="ayuda">${esc(t("grafico.cuenta_nota"))}</p>`);
  }
  return partes.join("");
}

// --- Visor de los dibujos de un modelo ---------------------------------------------------------

// `fila`: valores que se recorren desde el principio (sección Pruebas).
export async function visorGraficos(base, modelo, { fila = null } = {}) {
  const ruta = `${base}/modelos/${modelo.id}`;
  const info = await api.get(`${ruta}/graficos?idioma=${idioma()}`);
  if (!info.tipos.length) return html(`<p class="ayuda">${esc(t("grafico.ninguno"))}</p>`);
  const estado = { tipo: info.tipos[0], x: info.ejes?.[0], y: info.ejes?.[1], niveles: info.niveles?.defecto, arbol: 0, detalle: false, fila, turno: 0 };
  const recorrido = { fila: null, datos: null };
  const caja = document.createElement("div");
  caja.className = "graficos";
  caja.innerHTML = `
    <div class="graficos-tipos" role="group" aria-label="${esc(t("grafico.titulo"))}">${info.tipos.map((x) => `
      <button type="button" class="secundario" data-tipo="${x}">${esc(t(`grafico.tipo.${x}`))}</button>`).join("")}</div>
    <p class="ayuda" data-ayuda></p>
    <div class="graficos-opciones"></div>
    ${info.ejemplos ? `<div class="grafico-fila"><span class="etiqueta-campo">${esc(t("grafico.probar_fila"))}</span>
      <div class="botonera">${info.ejemplos.map((e, i) => `<button type="button" class="secundario" data-ejemplo="${i}">${esc(t("grafico.fila_de", { clase: e.clase }))}</button>`).join("")}
        <button type="button" class="secundario" data-quitar hidden>${esc(t("grafico.quitar_fila"))}</button></div></div>` : ""}
    <div class="grafico-lienzo" tabindex="0"></div>
    <div class="grafico-texto" aria-live="polite"></div>
    ${info.ejemplos ? `<div class="grafico-fila">
      <label><span class="ayuda">${esc(t("grafico.fila_escrita", { columnas: info.columnas.join(", ") }))}</span>
        <input type="text" class="monoespaciada" data-fila inputmode="text" autocomplete="off"></label></div>` : ""}
    <div class="botonera"><button type="button" class="secundario" data-descargar>${esc(t("grafico.descargar"))}</button></div>`;
  const q = (s) => caja.querySelector(s);
  const lienzo = q(".grafico-lienzo");
  const campo = q("[data-fila]");

  function opciones() {
    const { tipo } = estado;
    const lista = (nombre, etiqueta, valores, valor) => `<label><span class="etiqueta-campo">${esc(etiqueta)}</span>
      <select data-opcion="${nombre}">${valores.map(([v, texto]) => `<option value="${esc(v)}" ${v === valor ? "selected" : ""}>${esc(texto)}</option>`).join("")}</select></label>`;
    let salida = "";
    if (tipo === "mapa" && info.columnas.length > 2) {
      const columnas = info.columnas.map((c) => [c, c]);
      salida += lista("x", t("grafico.eje_x"), columnas, estado.x) + lista("y", t("grafico.eje_y"), columnas, estado.y);
    }
    if (tipo === "arbol" && info.profundidad > info.niveles.valores[0]) {
      const valores = info.niveles.valores.filter((n, i, v) => i === 0 || v[i - 1] < info.profundidad);
      salida += lista("niveles", t("grafico.niveles"), valores.map((n) => [n, String(n)]), Math.min(estado.niveles, valores.at(-1)));
    }
    if (tipo === "arbol" && info.arboles > 1) {
      salida += lista("arbol", t("grafico.tipo.arbol"), Array.from({ length: Math.min(info.arboles, 12) }, (_, i) => [i, t("grafico.arbol_n", { n: i + 1 })]), estado.arbol);
      salida += `<button type="button" class="secundario" data-bosque>${esc(t("grafico.todos_los_arboles"))}</button>`;
    }
    if (["arbol", "red"].includes(tipo) || (tipo === "mapa" && estado.fila && !info.arboles && !info.tipos.includes("red"))) {
      salida += `<label class="casilla"><input type="checkbox" data-opcion="detalle" ${estado.detalle ? "checked" : ""}><span>${esc(t("grafico.detalle"))}</span></label>`;
    }
    q(".graficos-opciones").innerHTML = salida;
  }

  async function pintar({ animar = false } = {}) {
    const turno = ++estado.turno;
    const { tipo } = estado;
    caja.querySelectorAll("[data-tipo]").forEach((b) => {
      const activo = b.dataset.tipo === tipo || (b.dataset.tipo === "bosque" && tipo === "arbol");
      b.classList.toggle("activo", activo);
      b.setAttribute("aria-pressed", String(activo));
    });
    q("[data-ayuda]").textContent = t(`grafico.ayuda.${tipo}`);
    if (q("[data-quitar]")) q("[data-quitar]").hidden = !estado.fila;
    opciones();
    const p = new URLSearchParams({ idioma: idioma() });
    if (tipo === "mapa") { p.set("x", estado.x); p.set("y", estado.y); if (estado.fila) p.set("fila", estado.fila.join(",")); }
    if (tipo === "arbol") { p.set("niveles", estado.niveles); p.set("arbol", estado.arbol); }
    if (tipo === "arbol" || tipo === "red") p.set("detalle", estado.detalle);
    lienzo.setAttribute("aria-busy", "true");
    if (!lienzo.firstChild) lienzo.innerHTML = `<p class="ayuda">${esc(t("grafico.cargando"))}</p>`;
    try {
      if (estado.fila && recorrido.fila !== estado.fila) {
        recorrido.datos = await api.post(`${ruta}/recorrido`, { valores: estado.fila });
        recorrido.fila = estado.fila;
      }
      const svg = leerSvg(await api.texto(`${ruta}/graficos/${tipo}.svg?${p}`));
      if (turno !== estado.turno) return;   // se ha pedido otro mientras tanto
      const r = estado.fila ? recorrido.datos : null;
      lienzo.toggleAttribute("data-ancho", tipo === "arbol");
      lienzo.replaceChildren(svg);
      if (r && tipo === "arbol") resaltarArbol(svg, r.caminos[estado.arbol] ?? [], { animar });
      if (r && tipo === "bosque") resaltarBosque(svg, r.caminos);
      if (r && tipo === "red") resaltarRed(svg, r);
      if (tipo === "bosque") {
        svg.querySelectorAll("[data-arbol]").forEach((g) => {
          g.setAttribute("tabindex", "0");
          g.setAttribute("role", "button");
          g.setAttribute("aria-label", t("grafico.arbol_n", { n: Number(g.dataset.arbol) + 1 }));
        });
      }
      q(".grafico-texto").innerHTML = r ? textoRecorrido(r, info, tipo, estado.detalle) : "";
    } catch (e) {
      if (turno !== estado.turno) return;
      if (estado.fila && e.clave === "error.columnas_distintas") estado.fila = null;
      avisoError(e);
    } finally {
      if (turno === estado.turno) lienzo.removeAttribute("aria-busy");
    }
  }

  const abrirArbol = (g) => { estado.tipo = "arbol"; estado.arbol = Number(g.dataset.arbol); pintar({ animar: true }); };
  const seguir = (valores) => {
    estado.fila = valores;
    if (campo) campo.value = valores ? valores.join(", ") : "";
    pintar({ animar: true });
  };
  function seguirEscrita() {
    const valores = campo.value.split(campo.value.includes(";") ? ";" : ",").map((v) => v.trim().replace(",", "."));
    if (valores.length !== info.columnas.length || valores.some((v) => v === "" || !Number.isFinite(Number(v)))) {
      aviso(t("grafico.fila_mal", { n: info.columnas.length }), "error");
      return;
    }
    seguir(valores.map(Number));
  }
  caja.addEventListener("click", (ev) => {
    const b = ev.target.closest("button, [data-arbol]");
    if (!b || !caja.contains(b)) return;
    if (b.dataset.tipo) { estado.tipo = b.dataset.tipo; pintar(); }
    else if (b.dataset.arbol != null) abrirArbol(b);
    else if (b.dataset.bosque != null) { estado.tipo = "bosque"; pintar(); }
    else if (b.dataset.ejemplo != null) seguir(info.ejemplos[Number(b.dataset.ejemplo)].valores);
    else if (b.dataset.quitar != null) seguir(null);
    else if (b.dataset.descargar != null) {
      const svg = lienzo.querySelector("svg");
      if (svg) descargar(svg, `${modelo.nombre} - ${t(`grafico.tipo.${estado.tipo}`)}`);
    }
  });
  caja.addEventListener("keydown", (ev) => {
    if (ev.key !== "Enter" && ev.key !== " ") return;
    const g = ev.target.closest?.("[data-arbol]");
    if (g) { ev.preventDefault(); abrirArbol(g); }
    if (ev.target === campo && ev.key === "Enter") { ev.preventDefault(); seguirEscrita(); }
  });
  caja.addEventListener("change", (ev) => {
    const nombre = ev.target.dataset.opcion;
    if (ev.target === campo) { if (campo.value.trim()) seguirEscrita(); return; }
    if (!nombre) return;
    if (nombre === "detalle") estado.detalle = ev.target.checked;
    else if (nombre === "x" || nombre === "y") {
      const otro = nombre === "x" ? "y" : "x";
      if (estado[otro] === ev.target.value) estado[otro] = estado[nombre];   // se intercambian
      estado[nombre] = ev.target.value;
    } else estado[nombre] = Number(ev.target.value);
    pintar();
  });
  if (campo && fila) campo.value = fila.join(", ");
  await pintar({ animar: true });
  return caja;
}

// --- «¿Por qué?» de una prueba -------------------------------------------------------------------

// La foto, recortada como la ve el modelo, dentro del hueco que deja el dibujo.
async function ponerFoto(svg, archivo) {
  const hueco = svg.querySelector(".g-foto");
  if (!hueco) return;
  try {
    const mapa = await createImageBitmap(archivo, { imageOrientation: "from-image" });
    const lado = Math.min(mapa.width, mapa.height);
    const lienzo = document.createElement("canvas");
    lienzo.width = lienzo.height = Math.min(lado, 840);
    lienzo.getContext("2d").drawImage(mapa, (mapa.width - lado) / 2, (mapa.height - lado) / 2, lado, lado, 0, 0, lienzo.width, lienzo.height);
    const imagen = document.createElementNS("http://www.w3.org/2000/svg", "image");
    for (const [k, v] of Object.entries({ x: hueco.dataset.x, y: hueco.dataset.y, width: hueco.dataset.lado, height: hueco.dataset.lado,
      href: lienzo.toDataURL("image/jpeg", 0.85) })) imagen.setAttribute(k, v);
    hueco.append(imagen);
  } catch { /* formato que el navegador no abre: el dibujo se ve sin la foto */ }
}

export async function abrirPorque(base, tipoProyecto, modelo, resultado, prediccion, archivo) {
  const cuerpo = document.createElement("div");
  cuerpo.className = "graficos";
  cuerpo.innerHTML = `<p class="ayuda" aria-live="polite">${esc(t(tipoProyecto === "numeros" ? "grafico.cargando" : "grafico.preguntando"))}</p>`;
  const cerrado = dialogo({ titulo: t("grafico.porque_titulo", { clase: modelo.clases[prediccion.clase] }), cuerpo, ancho: true,
    aceptar: "comun.cerrar", cancelar: null });
  try {
    if (tipoProyecto === "numeros") {
      cuerpo.replaceChildren(await visorGraficos(base, modelo, { fila: resultado.entrada.texto.split(",").map(Number) }));
    } else {
      const f = new FormData();
      if (tipoProyecto === "texto") f.append("texto", resultado.entrada.texto);
      else {
        f.append("archivo", archivo, archivo.name);
        f.append("fragmento", resultado.entrada.fragmento ?? 0);
      }
      const r = await api.archivos(`${base}/modelos/${modelo.id}/explicar?idioma=${idioma()}`, f);
      const svg = leerSvg(r.svg);
      if (tipoProyecto === "imagen") await ponerFoto(svg, archivo);
      const lienzo = html(`<p class="ayuda">${esc(t(`grafico.ayuda.explicar_${tipoProyecto}`))}</p><div class="grafico-lienzo" tabindex="0"></div>
        <div class="botonera"><button type="button" class="secundario" data-descargar>${esc(t("grafico.descargar"))}</button></div>`);
      lienzo.querySelector(".grafico-lienzo").append(svg);
      lienzo.querySelector("[data-descargar]").addEventListener("click", () => descargar(svg, `${modelo.nombre} - ${t("grafico.porque")}`));
      cuerpo.replaceChildren(lienzo);
    }
  } catch (e) {
    cuerpo.innerHTML = `<p class="texto-aviso">${esc(t(e.clave ?? "error.inesperado", e.datos ?? {}))}</p>`;
  }
  return cerrado;
}
