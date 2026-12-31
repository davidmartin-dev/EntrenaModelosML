// PDF de la documentación: docs/pdf/<idioma>/<documento>.pdf a partir de los .md de docs/.
// Uso: node pdf.mjs [idiomas|todos] [documentos]     (p. ej. «node pdf.mjs es,fr guia-visual,manual-docente»)
//   Con DOCS=carpeta y SALIDA=carpeta se usan otras carpetas; REF=v1.0.0, la etiqueta a la que apuntan los enlaces al
//   repositorio; VERSION, el número de la cubierta. Así se hacen los del histórico (docs/historico/README.md).
// Hacen falta playwright, marked y marked-gfm-heading-id (npm install) y ffmpeg.
import { chromium } from "playwright";
import { Marked } from "marked";
import { gfmHeadingId } from "marked-gfm-heading-id";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, normalize, relative, resolve } from "node:path";
import { CONJUNTOS, IDIOMAS, TEXTOS } from "./documentos.mjs";

const RAIZ = resolve(new URL("../../", import.meta.url).pathname);
const DOCS = resolve(process.env.DOCS ?? `${RAIZ}/docs`);
const SALIDA = resolve(process.env.SALIDA ?? `${RAIZ}/docs/pdf`);
const REF = process.env.REF ?? "main";
const VERSION = process.env.VERSION ?? readFileSync(`${RAIZ}/pyproject.toml`, "utf8").match(/^version = "([^"]+)"/m)[1];
const REPO = "https://github.com/davidmartin-dev/EntrenaModelosML";
const [quienes = "todos", cuales] = process.argv.slice(2);
const idiomas = quienes === "todos" ? IDIOMAS : quienes.split(",");
const temporal = mkdtempSync(join(tmpdir(), "emml-pdf-"));
const icono = `data:image/svg+xml;base64,${readFileSync(`${RAIZ}/web/img/icono.svg`).toString("base64")}`;
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

const CSS = `
@page { size: A4; margin: 18mm 17mm 18mm; }
* { box-sizing: border-box; }
body { font: 10.5pt/1.5 Inter, "Noto Sans", "Liberation Sans", Arial, sans-serif; color: #1f2a27; margin: 0; }
.cubierta { border-bottom: 2px solid #2d7d6a; padding-bottom: 5mm; margin-bottom: 7mm; display: flex; align-items: center; gap: 5mm; }
.cubierta img { width: 15mm; height: 15mm; } .cubierta strong { display: block; font-size: 12pt; color: #2d7d6a; } .cubierta span { color: #5c6965; font-size: 9.5pt; }
h1 { font-size: 22pt; line-height: 1.2; margin: 0 0 5mm; } h2 { font-size: 15.5pt; margin: 9mm 0 3mm; color: #1f5c4d; border-bottom: 1px solid #cfdcd7; padding-bottom: 1mm; }
h3 { font-size: 12.5pt; margin: 6mm 0 2mm; } h4 { font-size: 11pt; margin: 5mm 0 1.5mm; }
h1, h2, h3, h4 { break-after: avoid; } p { margin: 0 0 2.6mm; orphans: 3; widows: 3; } ul, ol { margin: 0 0 3mm; padding-left: 6mm; } li { margin-bottom: 1mm; }
a { color: #1f6f5c; } code { font: 0.88em "JetBrains Mono", "Liberation Mono", "DejaVu Sans Mono", monospace; background: #eef3f1; padding: 0 1mm; border-radius: 1mm; overflow-wrap: anywhere; }
pre { background: #f3f6f5; border: 1px solid #dbe4e0; border-radius: 1.5mm; padding: 3mm; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 9pt; } pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 0 0 4mm; font-size: 9.3pt; } th, td { border: 1px solid #cfdcd7; padding: 1.4mm 2mm; text-align: left; vertical-align: top; overflow-wrap: break-word; }
th { background: #e6f0ec; } tr { break-inside: avoid; } blockquote { margin: 0 0 3mm; padding: 1mm 4mm; border-left: 1mm solid #2d7d6a; background: #f3f8f6; }
blockquote p { margin: 1mm 0; } hr { border: 0; border-top: 1px solid #cfdcd7; margin: 6mm 0; }
figure { margin: 2mm 0 6mm; text-align: center; break-inside: avoid; } figure img { max-width: 100%; max-height: 175mm; border: 1px solid #cfd8d5; border-radius: 1.5mm; }
p:has(+ figure) { break-after: avoid; }
figcaption { font-size: 8.8pt; color: #5c6965; margin-top: 1mm; }
section.parte + section.parte { break-before: page; }`;

// Todos los .md que van a algún PDF del idioma: {archivo: {pdf, parte}}. Sirve para enlazar un PDF con otro.
function mapa(idioma) {
  const m = new Map();
  for (const c of CONJUNTOS) {
    const partes = c.partes(idioma, DOCS).filter((x) => existsSync(join(DOCS, x)));
    partes.forEach((archivo, i) => m.set(normalize(archivo), { pdf: c.id, parte: partes.length > 1 ? `p${i + 1}-` : "" }));
  }
  return m;
}

// Las capturas pasan a JPEG: un PDF no admite WebP y Chrome las metería sin comprimir.
function imagen(ruta) {
  if (ruta.endsWith(".svg")) return ruta;
  const base = join(temporal, createHash("md5").update(ruta).digest("hex"));
  if (!existsSync(`${base}.jpg`)) execFileSync("ffmpeg", ["-v", "error", "-y", "-i", ruta, "-vf", "scale='min(1000,iw)':-2:flags=lanczos,format=yuvj420p", "-q:v", "11", `${base}.jpg`]);
  return `${base}.jpg`;
}

const avisos = [];
function pagina(idioma, conjunto, partes, enlaces) {
  const cuerpo = partes.map((archivo, i) => {
    const prefijo = partes.length > 1 ? `p${i + 1}-` : "";
    const md = new Marked(gfmHeadingId({ prefix: prefijo }));
    const local = (href) => normalize(join(dirname(archivo), decodeURI(href)));
    const externo = (href) => {
      const [ruta, ancla] = href.split("#");
      const destino = local(ruta);
      const otro = enlaces.get(destino) ?? enlaces.get(join(destino, "README.md"));
      if (otro) return otro.pdf === conjunto.id ? `#${otro.parte}${ancla ?? ""}` : `${otro.pdf}.pdf`;
      const enRepo = relative(RAIZ_ENLACES, join(DOCS, destino));
      if (!existsSync(join(DOCS, destino))) avisos.push(`${archivo}: enlace roto ${href}`);
      return `${REPO}/${/\.\w+$/.test(ruta) ? "blob" : "tree"}/${REF}/${enRepo}${ancla ? `#${ancla}` : ""}`;
    };
    md.use({ renderer: {
      link({ href, tokens }) {
        const texto = this.parser.parseInline(tokens);
        const h = /^(https?:|mailto:)/.test(href) ? href : href.startsWith("#") ? `#${prefijo}${href.slice(1)}` : externo(href);
        return `<a href="${esc(h)}">${texto}</a>`;
      },
      image({ href, text }) {
        if (/^https?:/.test(href)) return "";
        const ruta = join(DOCS, local(href));
        if (!existsSync(ruta)) { avisos.push(`${archivo}: falta la imagen ${href}`); return ""; }
        return `<figure><img src="file://${imagen(ruta)}" alt="${esc(text)}"><figcaption>${esc(text)}</figcaption></figure>`;
      },
      paragraph({ tokens }) {                       // una imagen suelta no va dentro de un párrafo
        const x = this.parser.parseInline(tokens);
        return x.trim().startsWith("<figure>") && x.trim().endsWith("</figure>") ? x : `<p>${x}</p>\n`;
      },
    } });
    const texto = readFileSync(join(DOCS, archivo), "utf8");
    return `<section class="parte"><a id="${prefijo}"></a>${md.parse(texto)}</section>`;
  }).join("\n");
  const t = TEXTOS[idioma];
  return `<!doctype html><html lang="${idioma}"><head><meta charset="utf-8"><title>${esc(titulo(partes[0]))}</title><style>${CSS}</style></head><body>
    <div class="cubierta"><img src="${icono}" alt=""><div><strong>EntrenaModelosML</strong><span>${esc(t.version)} ${esc(VERSION)} · ${esc(t.licencia)} · <a href="${REPO}">github.com/davidmartin-dev/EntrenaModelosML</a></span></div></div>
    ${cuerpo}</body></html>`;
}
const titulo = (archivo) => readFileSync(join(DOCS, archivo), "utf8").match(/^# (.+)$/m)[1].replace(/[*`]/g, "");
const RAIZ_ENLACES = resolve(DOCS, "..");

const navegador = await chromium.launch();
const tareas = idiomas.flatMap((idioma) => {
  const enlaces = mapa(idioma);
  return CONJUNTOS.filter((c) => !cuales || cuales.split(",").includes(c.id)).map((c) => ({ idioma, c, enlaces }));
});
let total = 0;
const trabajar = async () => {
  const p = await navegador.newPage();
  for (let x; (x = tareas.shift());) {
    const partes = x.c.partes(x.idioma, DOCS).filter((y) => existsSync(join(DOCS, y)));
    if (!partes.length) continue;
    const html = join(temporal, `${x.idioma}-${x.c.id}.html`);
    writeFileSync(html, pagina(x.idioma, x.c, partes, x.enlaces));
    await p.goto(`file://${html}`);
    // Dos pantallas apaisadas por página; las ventanas pequeñas, a su escala y no a todo el ancho.
    await p.evaluate(() => { for (const i of document.querySelectorAll("figure img")) {
      if (i.naturalWidth > i.naturalHeight * 1.15) i.style.maxHeight = "92mm";
      i.style.maxWidth = `min(100%, ${Math.round(i.naturalWidth * 0.16)}mm)`;
    } });
    const rotas = await p.evaluate(() => [...document.querySelectorAll('a[href^="#"]')].map((a) => decodeURIComponent(a.getAttribute("href").slice(1))).filter((id) => id && !document.getElementById(id)));
    for (const r of rotas) avisos.push(`${x.idioma}/${x.c.id}: no existe el apartado #${r}`);
    const destino = join(SALIDA, x.idioma, `${x.c.id}.pdf`);
    mkdirSync(dirname(destino), { recursive: true });
    const pie = `<div style="font:7.5pt Arial,sans-serif;color:#777;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>${esc(titulo(partes[0]))} · EntrenaModelosML ${esc(VERSION)}</span><span class="pageNumber"></span></div>`;
    await p.pdf({ path: destino, format: "A4", preferCSSPageSize: true, printBackground: true, outline: true, tagged: true,
      displayHeaderFooter: true, headerTemplate: "<span></span>", footerTemplate: pie });
    total += statSync(destino).size;
    console.log(`✓ ${x.idioma}/${x.c.id}.pdf ${(statSync(destino).size / 1024).toFixed(0)} KB`);
  }
  await p.close();
};
await Promise.all(Array.from({ length: 4 }, trabajar));
await navegador.close();
console.log(`${(total / 1048576).toFixed(1)} MB`);
if (avisos.length) { console.log(`AVISOS:\n${[...new Set(avisos)].join("\n")}`); process.exit(1); }
