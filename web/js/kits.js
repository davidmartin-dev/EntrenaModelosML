// Ventana «Registrar con el kit de Arduino» (experimental): elige sensores, enseña las conexiones y descarga el programa.
import { api } from "./api.js";
import { descargarConProgreso } from "./progreso.js";
import { t } from "./i18n.js";
import { dialogo, esc, html } from "./ui.js";

export async function registrarConKitArduino(base, resumen, clases) {
  const idioma = document.documentElement.lang;
  const info = await api.get(`${base}/kits/arduino?idioma=${encodeURIComponent(idioma)}`);
  const elegidos = info.elegidos ?? ["acelerometro"];
  const hayFilas = clases.some((c) => c.num_ejemplos > 0) || resumen.en_papelera > 0;
  const casilla = (x, marcada, detalle = "") => `<label class="casilla pieza-kit"><input type="checkbox" name="pieza" value="${esc(x.id)}" ${marcada ? "checked" : ""}>
    <span>${esc(x.nombre)}${detalle ? ` <span class="ayuda">${esc(detalle)}</span>` : ""}</span></label>`;
  const cuerpo = html(`<div class="formulario microbit">
    <p><span class="etiqueta etiqueta-experimental">${esc(t("microbit.experimental"))}</span> ${esc(t("kits.arduino.intro"))}</p>
    <fieldset><legend>${esc(t("microbit.sensores"))}</legend>
      ${info.sensores.map((s) => casilla(s, elegidos.includes(s.id), s.puerto === "I2C" ? t("kits.puerto_i2c") : t("kits.puerto", { puerto: s.puerto }))).join("")}</fieldset>
    <fieldset><legend>${esc(t("kits.arduino.opciones"))}</legend>${info.opciones.map((o) => casilla(o, true)).join("")}</fieldset>
    <p class="ayuda" data-parte="columnas" role="status"></p>
    <p class="ayuda" data-parte="bibliotecas"></p>
    <p class="ayuda aviso-columnas" data-parte="otras" role="status" hidden>${esc(t("microbit.otras_columnas"))}</p>
    <p class="ayuda">${esc(clases.length ? t("microbit.clases", { clases: clases.map((c, i) => `${i + 1} = ${c.nombre}`).join(", ") })
      : t("error.microbit_sin_clases"))}</p>
    <ol class="ayuda">${[1, 2, 3].map((n) => `<li>${esc(t("kits.arduino.paso." + n))}</li>`).join("")}</ol>
    <div class="descargas-microbit">
      <p data-parte="estado" role="status" hidden></p>
      <div class="botones"><button type="button" data-descarga>${esc(t("kits.arduino.descargar"))}</button></div>
    </div>
  </div>`);
  const raiz = cuerpo.querySelector(".microbit");
  const parte = (nombre) => raiz.querySelector(`[data-parte=${nombre}]`);
  const marcada = (x) => raiz.querySelector(`[name=pieza][value="${x.id}"]`).checked;

  function actualizar() {
    const columnas = info.sensores.filter(marcada).flatMap((s) => s.columnas);
    const bibliotecas = [...info.sensores, ...info.opciones].filter(marcada).map((x) => x.biblioteca).filter(Boolean);
    parte("columnas").textContent = !columnas.length ? t("error.microbit_sensores")
      : `${t("microbit.columnas", { n: columnas.length, nombres: columnas.join(", ") })} ${t("kits.arduino.caben", { n: Math.floor(info.memoria / (2 + 2 * columnas.length)) })}`;
    parte("bibliotecas").textContent = t("kits.arduino.bibliotecas", { lista: bibliotecas.join(", ") });
    parte("bibliotecas").hidden = !bibliotecas.length;
    parte("otras").hidden = !hayFilas || !columnas.length || columnas.join() === (resumen.columnas ?? []).join();
    raiz.querySelector("[data-descarga]").disabled = !columnas.length || !clases.length;
  }

  async function descargar() {
    const datos = new URLSearchParams({ idioma, sensores: [...info.sensores, ...info.opciones].filter(marcada).map((x) => x.id).join(",") });
    const { blob, nombre } = await descargarConProgreso(`${base}/kits/arduino/programa?${datos}`, t("microbit.preparando"));
    const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: nombre ?? "kit.zip" });
    document.body.append(enlace);
    enlace.click();
    enlace.remove();
    setTimeout(() => URL.revokeObjectURL(enlace.href), 10_000);
    informar(t("kits.arduino.descargado", { archivo: enlace.download }));
  }

  // Los avisos de la página quedan debajo de esta ventana: el resultado se escribe en ella.
  function informar(texto, error = false) {
    parte("estado").textContent = texto;
    parte("estado").hidden = false;
    parte("estado").classList.toggle("error", error);
  }

  raiz.addEventListener("input", actualizar);
  raiz.querySelector("[data-descarga]").addEventListener("click", () => {
    descargar().catch((err) => informar(t(err?.clave ?? "error.inesperado", err?.datos ?? {}), true));
  });
  actualizar();
  await dialogo({ titulo: t("kits.arduino.boton"), cuerpo, ancho: true, cancelar: null, aceptar: "comun.cerrar" });
}
