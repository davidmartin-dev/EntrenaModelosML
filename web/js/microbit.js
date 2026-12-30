// Ventana «Registrar con micro:bit» (experimental): elige sensores y descarga los programas de MakeCode.
import { api } from "./api.js";
import { descargarConProgreso } from "./progreso.js";
import { t } from "./i18n.js";
import { dialogo, esc, html } from "./ui.js";

export async function registrarConMicrobit(base, resumen, clases) {
  const info = await api.get(`${base}/microbit`);
  const elegidos = new Set(info.elegidos ?? ["acelerometro"]);
  const hayFilas = clases.some((c) => c.num_ejemplos > 0) || resumen.en_papelera > 0;
  const conBotones = info.sensores.some((s) => s.solo_radio && elegidos.has(s.id));
  const cuerpo = html(`<div class="formulario microbit">
    <p><span class="etiqueta etiqueta-experimental">${esc(t("microbit.experimental"))}</span> ${esc(t("microbit.intro"))}</p>
    <label><span>${esc(t("microbit.modo"))}</span>
      <select name="modo">
        <option value="una">${esc(t("microbit.modo_una"))}</option>
        <option value="dos" ${conBotones ? "selected" : ""}>${esc(t("microbit.modo_dos"))}</option>
      </select></label>
    <fieldset><legend>${esc(t("microbit.sensores"))}</legend>
      ${info.sensores.map((s) => `<label class="casilla"><input type="checkbox" name="sensor" value="${esc(s.id)}" ${elegidos.has(s.id) ? "checked" : ""}>
        <span>${esc(t("microbit.sensor." + s.id))}</span></label>`).join("")}
    </fieldset>
    <label data-parte="radio"><span>${esc(t("microbit.radio"))}</span>
      <input type="number" name="radio" min="0" max="255" step="1" value="${info.radio}">
      <span class="ayuda">${esc(t("microbit.radio_ayuda"))}</span></label>
    <p class="ayuda" data-parte="columnas"></p>
    <p class="ayuda aviso-columnas" data-parte="otras" role="status" hidden>${esc(t("microbit.otras_columnas"))}</p>
    <p class="ayuda">${esc(clases.length ? t("microbit.clases", { clases: clases.map((c, i) => `${i + 1} = ${c.nombre}`).join(", ") })
      : t("error.microbit_sin_clases"))}</p>
    <p class="ayuda">${esc(t("microbit.pasos"))}</p>
    <div class="descargas-microbit">
      <p data-parte="estado" role="status" hidden></p>
      <div class="botones">
      ${["registro", "emisora", "receptora"].map((papel) => `<button type="button" data-papel="${papel}">${esc(t("microbit.descargar_" + papel))}</button>`).join("")}
      </div>
    </div>
  </div>`);
  const raiz = cuerpo.querySelector(".microbit");
  const parte = (nombre) => raiz.querySelector(`[data-parte=${nombre}]`);
  const modo = raiz.querySelector("[name=modo]");
  const radio = raiz.querySelector("[name=radio]");
  const casillas = [...raiz.querySelectorAll("[name=sensor]")];
  const marcados = () => info.sensores.filter((s, i) => casillas[i].checked && !casillas[i].disabled);

  function actualizar() {
    const dos = modo.value === "dos";
    info.sensores.forEach((s, i) => { casillas[i].disabled = s.solo_radio && !dos; });
    const columnas = marcados().flatMap((s) => s.columnas);
    parte("radio").hidden = !dos;
    radio.disabled = !dos;
    parte("columnas").textContent = columnas.length ? t("microbit.columnas", { n: columnas.length, nombres: columnas.join(", ") })
      : t("error.microbit_sensores");
    parte("otras").hidden = !hayFilas || !columnas.length || columnas.join() === (resumen.columnas ?? []).join();
    for (const b of raiz.querySelectorAll("[data-papel]")) {
      b.hidden = (b.dataset.papel === "registro") === dos;
      b.disabled = !columnas.length || (!clases.length && b.dataset.papel !== "emisora") || (dos && !(radio.value !== "" && radio.validity.valid));
    }
  }

  async function descargar(papel) {
    const datos = new URLSearchParams({ sensores: marcados().map((s) => s.id).join(","), radio: modo.value === "dos" ? radio.value : 1,
      idioma: document.documentElement.lang });
    const { blob, nombre } = await descargarConProgreso(`${base}/microbit/${papel}?${datos}`, t("microbit.preparando"));
    const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: nombre ?? `${papel}.mkcd` });
    document.body.append(enlace);
    enlace.click();
    enlace.remove();
    setTimeout(() => URL.revokeObjectURL(enlace.href), 10_000);
    informar(t("microbit.descargado", { archivo: enlace.download }));
  }

  // Los avisos de la página quedan debajo de esta ventana: el resultado se escribe en ella.
  function informar(texto, error = false) {
    parte("estado").textContent = texto;
    parte("estado").hidden = false;
    parte("estado").classList.toggle("error", error);
  }

  raiz.addEventListener("input", actualizar);
  raiz.addEventListener("click", (e) => {
    const papel = e.target.closest("[data-papel]")?.dataset.papel;
    if (papel) descargar(papel).catch((err) => informar(t(err?.clave ?? "error.inesperado", err?.datos ?? {}), true));
  });
  actualizar();
  await dialogo({ titulo: t("microbit.boton"), cuerpo, ancho: true, cancelar: null, aceptar: "comun.cerrar" });
}
