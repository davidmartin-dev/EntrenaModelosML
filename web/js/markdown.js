// Conversor de Markdown a HTML, pequeño y seguro, sin dependencias.
//
// Todo el texto se escapa antes de aplicar el formato, de modo que no se puede
// colar HTML ni JavaScript. Los enlaces e imágenes solo admiten http(s), rutas
// relativas y mailto. Cubre lo habitual en unas instrucciones de clase:
// títulos, párrafos, negrita, cursiva, tachado, código, citas, listas
// (numeradas, con viñetas y de tareas), tablas, separadores, enlaces e imágenes.

import { esc } from "./ui.js";

function urlSegura(url) {
  const u = url.trim();
  if (/^(https?:|mailto:)/i.test(u) || /^[./#]/.test(u) || !/^[a-z][a-z0-9+.-]*:/i.test(u)) return u;
  return null;
}

// Formato dentro de una línea. Recibe texto ya escapado.
function enLinea(texto) {
  const codigos = [];
  let s = texto.replace(/`([^`]+)`/g, (_, c) => `\u0000${codigos.push(c) - 1}\u0000`);
  s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (todo, alt, url) => {
    const u = urlSegura(url);
    return u ? `<img src="${u}" alt="${alt}" loading="lazy">` : todo;
  });
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (todo, txt, url) => {
    const u = urlSegura(url);
    return u ? `<a href="${u}" target="_blank" rel="noopener noreferrer">${txt}</a>` : todo;
  });
  s = s.replace(/(^|[\s(])(https?:\/\/[^\s<]+[^\s<.,;:)])/g, '$1<a href="$2" target="_blank" rel="noopener noreferrer">$2</a>');
  s = s.replace(/\*\*([^*]+)\*\*|__([^_]+)__/g, (_, a, b) => `<strong>${a ?? b}</strong>`);
  s = s.replace(/(^|[^*\w])\*([^*\s][^*]*)\*(?!\*)/g, "$1<em>$2</em>");
  s = s.replace(/(^|[^\w])_([^_\s][^_]*)_(?!\w)/g, "$1<em>$2</em>");
  s = s.replace(/~~([^~]+)~~/g, "<del>$1</del>");
  s = s.replace(/ {2,}$/gm, "<br>");
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codigos[i]}</code>`);
}

const RE_LISTA = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;

function lista(lineas, i) {
  const ordenada = /\d/.test(lineas[i].match(RE_LISTA)[2]);
  const elementos = [];
  while (i < lineas.length) {
    const m = lineas[i].match(RE_LISTA);
    if (m && /\d/.test(m[2]) === ordenada) {
      elementos.push(m[3]);
    } else if (lineas[i].trim() && /^\s{2,}/.test(lineas[i]) && elementos.length) {
      elementos[elementos.length - 1] += " " + lineas[i].trim();
    } else break;
    i++;
  }
  const items = elementos.map((e) => {
    const tarea = e.match(/^\[([ xX])\]\s+(.*)$/);
    if (tarea) return `<li class="tarea"><input type="checkbox" disabled${tarea[1] === " " ? "" : " checked"}> ${enLinea(tarea[2])}</li>`;
    return `<li>${enLinea(e)}</li>`;
  }).join("");
  return [ordenada ? `<ol>${items}</ol>` : `<ul>${items}</ul>`, i];
}

function celdas(linea) {
  return linea.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
}

export function markdown(fuente) {
  const lineas = esc(fuente ?? "").replace(/\r\n?/g, "\n").split("\n");
  const salida = [];
  let i = 0;
  while (i < lineas.length) {
    const l = lineas[i];
    if (!l.trim()) { i++; continue; }

    const valla = l.match(/^\s*(```|~~~)/);
    if (valla) {
      const codigo = [];
      i++;
      while (i < lineas.length && !lineas[i].trim().startsWith(valla[1])) codigo.push(lineas[i++]);
      i++;
      salida.push(`<pre><code>${codigo.join("\n")}</code></pre>`);
      continue;
    }
    const titulo = l.match(/^(#{1,6})\s+(.*?)\s*#*$/);
    if (titulo) {
      // Los títulos empiezan en h2: el h1 lo usa el diálogo o la página.
      const n = Math.min(titulo[1].length + 1, 6);
      salida.push(`<h${n}>${enLinea(titulo[2])}</h${n}>`);
      i++;
      continue;
    }
    if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(l)) { salida.push("<hr>"); i++; continue; }
    if (/^\s*&gt;/.test(l)) {
      const cita = [];
      while (i < lineas.length && /^\s*&gt;/.test(lineas[i])) cita.push(lineas[i++].replace(/^\s*&gt;\s?/, ""));
      salida.push(`<blockquote>${markdownEscapado(cita.join("\n"))}</blockquote>`);
      continue;
    }
    if (RE_LISTA.test(l)) {
      const [h, j] = lista(lineas, i);
      salida.push(h);
      i = j;
      continue;
    }
    if (l.includes("|") && i + 1 < lineas.length && /^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$/.test(lineas[i + 1])) {
      const cabecera = celdas(l);
      i += 2;
      const filas = [];
      while (i < lineas.length && lineas[i].includes("|") && lineas[i].trim()) filas.push(celdas(lineas[i++]));
      salida.push(`<div class="tabla-desplazable"><table><thead><tr>${cabecera.map((c) => `<th>${enLinea(c)}</th>`).join("")}</tr></thead><tbody>${
        filas.map((f) => `<tr>${f.map((c) => `<td>${enLinea(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`);
      continue;
    }
    const parrafo = [];
    while (i < lineas.length && lineas[i].trim() && !/^(#{1,6}\s|\s*```|\s*~~~|\s*&gt;)/.test(lineas[i]) && !RE_LISTA.test(lineas[i])) {
      parrafo.push(lineas[i++]);
    }
    salida.push(`<p>${enLinea(parrafo.join("\n"))}</p>`);
  }
  return salida.join("\n");
}

// Para las citas: el texto ya viene escapado, así que se desescapa antes de volver a procesarlo.
function markdownEscapado(texto) {
  const sinEscapar = texto.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&");
  return markdown(sinEscapar);
}
