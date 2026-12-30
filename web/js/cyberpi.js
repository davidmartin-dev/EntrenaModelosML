// Ventana «Registrar con CyberPi» (experimental): elige sensores y descarga el programa de mBlock y el lector.
import { api } from "./api.js";
import { descargarConProgreso } from "./progreso.js";
import { t } from "./i18n.js";
import { dialogo, esc, html } from "./ui.js";

const GRUPOS = ["placa", "modulos", "camara", "mbot2"];

export async function registrarConCyberpi(base, resumen, clases) {
  const info = await api.get(`${base}/cyberpi`);
  const elegidos = info.elegidos ?? { acelerometro: 1 };
  const hayFilas = clases.some((c) => c.num_ejemplos > 0) || resumen.en_papelera > 0;
  const fila = (s) => `<div class="sensor-cyberpi"><label class="casilla"><input type="checkbox" name="sensor" value="${esc(s.id)}" ${elegidos[s.id] ? "checked" : ""}>
      <span>${esc(t("cyberpi.sensor." + s.id))}</span></label>
    ${s.maximo > 1 ? `<input type="number" name="cuantos" data-sensor="${esc(s.id)}" min="1" max="${s.maximo}" step="1" value="${elegidos[s.id] ?? 1}"
      aria-label="${esc(t("cyberpi.cuantos", { sensor: t("cyberpi.sensor." + s.id) }))}">` : ""}</div>`;
  const cuerpo = html(`<div class="formulario microbit">
    <p><span class="etiqueta etiqueta-experimental">${esc(t("microbit.experimental"))}</span> ${esc(t("cyberpi.intro"))}</p>
    ${GRUPOS.map((g) => `<fieldset><legend>${esc(t("cyberpi.grupo." + g))}</legend>
      ${info.sensores.filter((s) => s.grupo === g).map(fila).join("")}</fieldset>`).join("")}
    <p class="ayuda" data-parte="columnas" role="status"></p>
    <p class="ayuda aviso-columnas" data-parte="otras" role="status" hidden>${esc(t("microbit.otras_columnas"))}</p>
    <p class="ayuda">${esc(clases.length ? t("microbit.clases", { clases: clases.map((c, i) => `${i + 1} = ${c.nombre}`).join(", ") })
      : t("error.microbit_sin_clases"))}</p>
    <ol class="ayuda">${[1, 2, 3, 4].map((n) => `<li>${esc(t("cyberpi.paso." + n))}</li>`).join("")}</ol>
    <div class="descargas-microbit">
      <p data-parte="estado" role="status" hidden></p>
      <div class="botones">
        <button type="button" data-descarga="programa">${esc(t("cyberpi.descargar_programa"))}</button>
        <button type="button" data-descarga="lector">${esc(t("cyberpi.descargar_lector"))}</button>
      </div>
    </div>
  </div>`);
  const raiz = cuerpo.querySelector(".microbit");
  const parte = (nombre) => raiz.querySelector(`[data-parte=${nombre}]`);
  const cuantos = (s) => raiz.querySelector(`[data-sensor="${s.id}"]`);
  const marcados = () => info.sensores.filter((s) => raiz.querySelector(`[name=sensor][value="${s.id}"]`).checked)
    .map((s) => ({ ...s, n: Number(cuantos(s)?.value ?? 1), valido: cuantos(s)?.validity.valid !== false && cuantos(s)?.value !== "" }));

  function actualizar() {
    for (const s of info.sensores) {
      const n = cuantos(s);
      if (n) n.hidden = !raiz.querySelector(`[name=sensor][value="${s.id}"]`).checked;
    }
    const lista = marcados();
    const validos = lista.every((s) => s.valido);
    const columnas = validos ? lista.flatMap((s) => Array.from({ length: s.n }, (_, i) => s.columnas.map((c) => (i ? `${c}_${i + 1}` : c))).flat()) : [];
    const caben = columnas.length <= info.max_columnas;
    parte("columnas").textContent = !validos ? t("cyberpi.cantidad") : !columnas.length ? t("error.microbit_sensores")
      : !caben ? t("error.cyberpi_columnas") : t("microbit.columnas", { n: columnas.length, nombres: columnas.join(", ") });
    parte("otras").hidden = !hayFilas || !columnas.length || columnas.join() === (resumen.columnas ?? []).join();
    raiz.querySelector("[data-descarga=programa]").disabled = !columnas.length || !caben || !clases.length;
  }

  async function descargar(que) {
    const datos = new URLSearchParams({ idioma: document.documentElement.lang });
    if (que === "programa") datos.set("sensores", marcados().map((s) => `${s.id}:${s.n}`).join(","));
    const { blob, nombre } = await descargarConProgreso(`${base}/cyberpi/${que}?${datos}`, t("microbit.preparando"));
    const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: nombre ?? que });
    document.body.append(enlace);
    enlace.click();
    enlace.remove();
    setTimeout(() => URL.revokeObjectURL(enlace.href), 10_000);
    informar(t(`cyberpi.descargado_${que}`, { archivo: enlace.download }));
  }

  // Los avisos de la página quedan debajo de esta ventana: el resultado se escribe en ella.
  function informar(texto, error = false) {
    parte("estado").textContent = texto;
    parte("estado").hidden = false;
    parte("estado").classList.toggle("error", error);
  }

  raiz.addEventListener("input", actualizar);
  raiz.addEventListener("click", (e) => {
    const que = e.target.closest("[data-descarga]")?.dataset.descarga;
    if (que) descargar(que).catch((err) => informar(t(err?.clave ?? "error.inesperado", err?.datos ?? {}), true));
  });
  actualizar();
  await dialogo({ titulo: t("cyberpi.boton"), cuerpo, ancho: true, cancelar: null, aceptar: "comun.cerrar" });
}
