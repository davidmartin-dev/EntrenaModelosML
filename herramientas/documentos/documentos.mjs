// Qué documentos hay, en qué idiomas y en qué PDF va cada uno.
// En castellano los .md están en docs/ con su nombre en castellano; en los demás idiomas, en docs/<idioma>/ con el nombre en inglés.
import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";

export const IDIOMAS = ["es", "en", "ca", "eu", "gl", "de", "fr", "it", "pt"];
const uno = (es, en) => (i) => [i === "es" ? `${es}.md` : `${i}/${en}.md`];
const varios = (pares) => (i) => pares.flatMap(([es, en]) => uno(es, en)(i));
// Una carpeta entera: primero su README y después lo demás, por orden.
const carpeta = (es, en, sin = []) => (i, docs) => {
  const c = i === "es" ? es : `${i}/${en}`;
  if (!existsSync(join(docs, c))) return [];
  const md = readdirSync(join(docs, c)).filter((x) => x.endsWith(".md") && !sin.includes(x)).sort();
  return [...md.filter((x) => x === "README.md"), ...md.filter((x) => x !== "README.md")].map((x) => `${c}/${x}`);
};

export const CONJUNTOS = [
  { id: "guia-visual", partes: uno("guia-visual", "visual-guide") },
  { id: "manual-docente", partes: uno("manual-docente", "teacher-manual") },
  { id: "guia-alumnado", partes: uno("guia-alumnado", "student-guide") },
  { id: "actividades", partes: carpeta("actividades", "activities") },
  { id: "actividades-microbit", partes: carpeta("actividades/microbit", "activities/microbit") },
  { id: "actividades-cyberpi", partes: carpeta("actividades/cyberpi", "activities/cyberpi") },
  { id: "actividades-kit-arduino", partes: carpeta("actividades/kit-arduino", "activities/kit-arduino") },
  { id: "actividades-kit-microbit", partes: carpeta("actividades/kit-microbit", "activities/kit-microbit") },
  { id: "microbit", partes: uno("microbit", "microbit") },
  { id: "cyberpi", partes: uno("cyberpi", "cyberpi") },
  { id: "kit-arduino", partes: uno("kit-arduino", "arduino-kit") },
  { id: "kit-microbit", partes: uno("kit-microbit", "microbit-kit") },
  { id: "instalacion", partes: varios([["instalacion", "installation"], ["instalacion-clasica", "installation-classic"],
    ["instalacion-docker", "installation-docker"], ["instalacion-servidor-existente", "installation-existing-server"]]) },
  { id: "administracion", partes: uno("administracion", "administration") },
  { id: "multicentro", partes: uno("multicentro", "multi-school") },
  { id: "actualizar", partes: uno("actualizar-2.0", "upgrading-2.0") },
  { id: "prueba-windows", partes: uno("prueba-windows", "windows-trial") },
  // Solo en castellano y en inglés (y las decisiones de arquitectura, solo en castellano).
  { id: "algoritmos-y-modulos", partes: varios([["algoritmos", "algorithms"], ["modulos", "modules"], ["exportadores", "exporters"]]) },
  { id: "desarrollo", partes: varios([["desarrollo", "development"], ["traducir", "translating"]]) },
  { id: "documentacion-tecnica", partes: carpeta("tecnica", "technical") },
  { id: "decisiones-adr", partes: (i, docs) => (i === "es" ? carpeta("adr", "adr")(i, docs) : []) },
];

export const TEXTOS = {
  es: { version: "Versión", licencia: "Licencia MIT" }, en: { version: "Version", licencia: "MIT licence" },
  ca: { version: "Versió", licencia: "Llicència MIT" }, eu: { version: "Bertsioa:", licencia: "MIT lizentzia" },
  gl: { version: "Versión", licencia: "Licenza MIT" }, de: { version: "Version", licencia: "MIT-Lizenz" },
  fr: { version: "Version", licencia: "Licence MIT" }, it: { version: "Versione", licencia: "Licenza MIT" },
  pt: { version: "Versão", licencia: "Licença MIT" },
};
