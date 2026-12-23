// Idioma y estilo visual. Orden de prioridad:
// 1) lo que se eligió en este navegador (pie de página), 2) el perfil del docente (o el del docente del grupo,
// para el alumnado), 3) lo que indica el servidor (idioma) o el sistema (estilo).
import { cargarIdioma } from "./i18n.js";

const CLAVES = { idioma: "pref.idioma", estilo_base: "pref.estilo_base", estilo_color: "pref.estilo_color" };
export const BASES = ["sistema", "claro", "oscuro"];
export const COLORES = ["monocromo", "color"];

// Las versiones anteriores guardaban siempre el idioma mostrado; no era una elección.
localStorage.removeItem("idioma");

export function elegida(nombre) {
  return localStorage.getItem(CLAVES[nombre]);
}

export function elegir(nombre, valor) {
  if (valor) localStorage.setItem(CLAVES[nombre], valor);
  else localStorage.removeItem(CLAVES[nombre]);
}

export function olvidarElecciones() {
  for (const c of Object.values(CLAVES)) localStorage.removeItem(c);
}

function delPerfil(sesion) {
  if (sesion?.tipo === "usuario") return sesion.usuario;
  if (sesion?.tipo === "proyecto") return sesion.proyecto?.preferencias ?? {};
  return {};
}

export function efectivas(servidor, sesion) {
  const perfil = delPerfil(sesion) ?? {};
  const valor = (n, defecto, validos) => {
    for (const v of [elegida(n), perfil[n], defecto]) if (v && (!validos || validos.includes(v))) return v;
    return defecto;
  };
  return {
    idioma: valor("idioma", servidor?.idioma || "es"),
    estilo_base: valor("estilo_base", "sistema", BASES),
    estilo_color: valor("estilo_color", "monocromo", COLORES),
  };
}

export function aplicarEstilo(base, color) {
  document.documentElement.dataset.base = base;
  document.documentElement.dataset.color = color;
  const oscuro = base === "oscuro" || (base === "sistema" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.querySelector('meta[name="color-scheme"]')?.setAttribute("content", oscuro ? "dark" : "light");
}

// Aplica idioma y estilo; devuelve las preferencias efectivas.
export async function aplicar(servidor, sesion) {
  const p = efectivas(servidor, sesion);
  aplicarEstilo(p.estilo_base, p.estilo_color);
  await cargarIdioma(p.idioma);
  return p;
}

// Estilo antes de pintar nada (evita el destello claro en modo oscuro).
aplicarEstilo(elegida("estilo_base") || "sistema", elegida("estilo_color") || "monocromo");
