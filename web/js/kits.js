// Ventanas «Registrar con el kit de Arduino» y «... de micro:bit» (experimentales): eligen sensores, enseñan las conexiones
// y descargan el programa.
import { api } from "./api.js";
import { descargarConProgreso } from "./progreso.js";
import { t } from "./i18n.js";
import { dialogo, esc, html } from "./ui.js";

const casilla = (id, nombre, marcada, detalle = "") => `<label class="casilla pieza-kit"><input type="checkbox" name="pieza" value="${esc(id)}" ${marcada ? "checked" : ""}>
  <span>${esc(nombre)}${detalle ? ` <span class="ayuda">${esc(detalle)}</span>` : ""}</span></label>`;
const grupo = (titulo, casillas) => `<fieldset><legend>${esc(titulo)}</legend>${casillas.join("")}</fieldset>`;

// `revisar(marcada)` devuelve las columnas, lo que se escribe debajo (`textos`) y, si no se puede descargar, el `error`.
async function ventana({ placa, base, resumen, clases, casillas, pasos, revisar }) {
  const idioma = document.documentElement.lang;
  const hayFilas = clases.some((c) => c.num_ejemplos > 0) || resumen.en_papelera > 0;
  const cuerpo = html(`<div class="formulario microbit">
    <p><span class="etiqueta etiqueta-experimental">${esc(t("microbit.experimental"))}</span> ${esc(t(`kits.${placa}.intro`))}</p>
    ${casillas}
    <p class="ayuda" data-parte="columnas" role="status"></p>
    <p class="ayuda" data-parte="montaje"></p>
    <p class="ayuda aviso-columnas" data-parte="otras" role="status" hidden>${esc(t("microbit.otras_columnas"))}</p>
    <p class="ayuda">${esc(clases.length ? t("microbit.clases", { clases: clases.map((c, i) => `${i + 1} = ${c.nombre}`).join(", ") })
      : t("error.microbit_sin_clases"))}</p>
    <ol class="ayuda">${pasos.map((n) => `<li>${esc(t(`kits.${placa}.paso.${n}`))}</li>`).join("")}</ol>
    <div class="descargas-microbit">
      <p data-parte="estado" role="status" hidden></p>
      <div class="botones"><button type="button" data-descarga>${esc(t("kits.arduino.descargar"))}</button></div>
    </div>
  </div>`);
  const raiz = cuerpo.querySelector(".microbit");
  const parte = (nombre) => raiz.querySelector(`[data-parte=${nombre}]`);
  const marcada = (x) => raiz.querySelector(`[name=pieza][value="${x.id}"]`).checked;

  function actualizar() {
    const { columnas, caben, montaje, error } = revisar(marcada);
    const falla = error ?? (columnas.length ? "" : t("error.microbit_sensores"));
    parte("columnas").textContent = falla || `${t("microbit.columnas", { n: columnas.length, nombres: columnas.join(", ") })} ${caben}`;
    parte("columnas").classList.toggle("aviso-columnas", !!error);
    parte("montaje").textContent = falla ? "" : montaje;
    parte("montaje").hidden = !parte("montaje").textContent;
    parte("otras").hidden = !hayFilas || !!falla || columnas.join() === (resumen.columnas ?? []).join();
    raiz.querySelector("[data-descarga]").disabled = !!falla || !clases.length;
    // Junto al botón, que queda siempre a la vista: si no, no se sabría por qué no se puede descargar.
    parte("estado").hidden = true;
    if (error) informar(error, true);
  }

  async function descargar() {
    const piezas = [...raiz.querySelectorAll("[name=pieza]:checked")].map((x) => x.value).join(",");
    const { blob, nombre } = await descargarConProgreso(`${base}/kits/${placa}/programa?${new URLSearchParams({ idioma, sensores: piezas })}`,
      t("microbit.preparando"));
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
  await dialogo({ titulo: t(`kits.${placa}.boton`), cuerpo, ancho: true, cancelar: null, aceptar: "comun.cerrar" });
}

const pedir = (base, placa) => api.get(`${base}/kits/${placa}?idioma=${encodeURIComponent(document.documentElement.lang)}`);

export async function registrarConKitArduino(base, resumen, clases) {
  const info = await pedir(base, "arduino");
  const elegidos = info.elegidos ?? ["acelerometro"];
  const casillas = grupo(t("microbit.sensores"), info.sensores.map((s) => casilla(s.id, s.nombre, elegidos.includes(s.id),
    s.puerto === "I2C" ? t("kits.puerto_i2c") : t("kits.puerto", { puerto: s.puerto }))))
    + grupo(t("kits.arduino.opciones"), info.opciones.map((o) => casilla(o.id, o.nombre, true)));
  await ventana({ placa: "arduino", base, resumen, clases, casillas, pasos: [1, 2, 3], revisar(marcada) {
    const columnas = info.sensores.filter(marcada).flatMap((s) => s.columnas);
    const bibliotecas = [...info.sensores, ...info.opciones].filter(marcada).map((x) => x.biblioteca).filter(Boolean);
    return { columnas, caben: t("kits.arduino.caben", { n: Math.floor(info.memoria / (2 + 2 * columnas.length)) }),
      montaje: bibliotecas.length ? t("kits.arduino.bibliotecas", { lista: bibliotecas.join(", ") }) : "" };
  } });
}

export async function registrarConKitMicrobit(base, resumen, clases) {
  const info = await pedir(base, "microbit");
  const elegidos = info.elegidos ?? ["ldr"];
  const casillas = grupo(t("kits.microbit.kit"), info.kit.filter((s) => s.cables.length).map((s) => casilla(s.id, s.nombre, elegidos.includes(s.id))))
    + grupo(t("kits.microbit.placa"), [...info.placa.map((s) => casilla(s.id, t(`microbit.sensor.${s.id}`), elegidos.includes(s.id))),
      ...info.kit.filter((s) => !s.cables.length).map((s) => casilla(s.id, s.nombre, elegidos.includes(s.id)))]);   // el micrófono, por tonos
  await ventana({ placa: "microbit", base, resumen, clases, casillas, pasos: [1, 2, 3, 4], revisar(marcada) {
    const columnas = [...info.placa, ...info.kit].filter(marcada).flatMap((s) => s.columnas);
    // El mismo reparto que `pines()` en el servidor: por orden, los que queden libres.
    const libres = { a: [...info.analogicos], d: [...info.digitales] };
    let sobran = false;
    const conexiones = info.kit.filter((s) => s.cables.length && marcada(s)).map((s) => {
      const suyos = s.cables.map((c) => [c, libres[s.analogico ? "a" : "d"].shift()]);
      sobran ||= suyos.some(([, pin]) => !pin);
      return `${s.nombre} ${suyos.map(([c, pin]) => (s.cables.length > 1 ? `${c} ${pin}` : pin)).join(", ")}`;
    });
    return { columnas, caben: t("kits.microbit.caben", { n: Math.floor(info.memoria / (12 + 5 * columnas.length) / 100) * 100 }),
      montaje: conexiones.length ? t("kits.microbit.conexiones", { lista: conexiones.join("; ") }) : "",
      error: sobran ? t("error.kits_pines") : undefined };
  } });
}
