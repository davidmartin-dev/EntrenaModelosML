// Ventanas de instrucciones del proyecto: lectura (todos) y edición (docentes).
import { api } from "./api.js";
import { t } from "./i18n.js";
import { markdown } from "./markdown.js";
import { aviso, dialogo, esc, html } from "./ui.js";

export const MAX_INSTRUCCIONES = 60000;

export function cuerpoInstrucciones(texto) {
  const caja = document.createElement("div");
  caja.className = "markdown";
  caja.innerHTML = texto.trim() ? markdown(texto) : `<p class="vacio">${esc(t("instrucciones.vacias"))}</p>`;
  return caja;
}

// Ventana de solo lectura. Si se pasa «editar», añade un botón para pasar a edición.
export async function verInstrucciones(nombre, texto, editar = null) {
  const cuerpo = cuerpoInstrucciones(texto);
  if (!editar) {
    await dialogo({ titulo: t("instrucciones.de", { nombre }), cuerpo, aceptar: "comun.cerrar", cancelar: null, ancho: true });
    return;
  }
  const r = await dialogo({ titulo: t("instrucciones.de", { nombre }), cuerpo, aceptar: "instrucciones.editar", cancelar: "comun.cerrar", ancho: true });
  if (r) await editar();
}

// Campo de texto con contador de caracteres y vista previa.
export function campoInstrucciones(valor = "", nombre = "instrucciones") {
  const f = html(`
    <div class="campo-instrucciones">
      <div class="pestanas" role="tablist">
        <button type="button" class="pestana activa" data-modo="escribir">${esc(t("instrucciones.escribir"))}</button>
        <button type="button" class="pestana" data-modo="vista">${esc(t("instrucciones.vista_previa"))}</button>
      </div>
      <textarea name="${nombre}" aria-label="${esc(t("instrucciones.campo"))}" rows="10" maxlength="${MAX_INSTRUCCIONES}" placeholder="${esc(t("instrucciones.ejemplo"))}"></textarea>
      <div class="vista-previa markdown" hidden></div>
      <p class="ayuda contador-caracteres"></p>
    </div>`);
  const raiz = f.firstElementChild;
  const area = raiz.querySelector("textarea");
  const vista = raiz.querySelector(".vista-previa");
  const contador = raiz.querySelector(".contador-caracteres");
  area.value = valor;
  const contar = () => {
    contador.textContent = t("instrucciones.contador", { n: area.value.length.toLocaleString(document.documentElement.lang), max: MAX_INSTRUCCIONES.toLocaleString(document.documentElement.lang) });
  };
  area.addEventListener("input", contar);
  contar();
  for (const b of raiz.querySelectorAll(".pestana")) {
    b.addEventListener("click", () => {
      const previa = b.dataset.modo === "vista";
      raiz.querySelectorAll(".pestana").forEach((x) => x.classList.toggle("activa", x === b));
      area.hidden = previa;
      vista.hidden = !previa;
      if (previa) vista.replaceChildren(cuerpoInstrucciones(area.value));
    });
  }
  return raiz;
}

// Flujo completo para un docente: leer, mostrar y, si quiere, editar y guardar.
export async function instruccionesDocente(proyecto, alGuardar) {
  const { texto } = await api.get(`/api/proyectos/${proyecto.id}/instrucciones`);
  const editar = async () => {
    const r = await dialogo({ titulo: t("instrucciones.editar_de", { nombre: proyecto.nombre }),
      cuerpo: campoInstrucciones(texto, "texto"), aceptar: "comun.guardar", ancho: true });
    if (!r) return;
    await api.put(`/api/proyectos/${proyecto.id}/instrucciones`, { texto: r.texto });
    aviso(t("instrucciones.guardadas"));
    if (alGuardar) await alGuardar();
  };
  if (!texto.trim()) return editar();
  return verInstrucciones(proyecto.nombre, texto, editar);
}
