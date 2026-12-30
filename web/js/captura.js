// Captura de ejemplos con la cámara (fotos sueltas o en ráfaga) y el micrófono.
// El navegador solo permite usarlos en páginas HTTPS o en http://localhost.
import { t } from "./i18n.js";
import { aviso, avisoError, esc, html } from "./ui.js";

const LADO_FOTO = 512;
const INTERVALO_RAFAGA = 250; // ms entre fotos de la ráfaga
const LOTE_FOTOS = 10;

function comprobarSoporte() {
  if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
    throw { clave: "error.necesita_https" };
  }
}

// Crea un <dialog> propio para la captura y lo elimina al cerrarse.
function ventana(titulo, cuerpo) {
  const d = document.createElement("dialog");
  d.className = "dialogo ancho captura";
  d.append(html(`<h2>${esc(titulo)}</h2>`), cuerpo,
    html(`<div class="botones"><button class="secundario" data-cerrar>${esc(t("comun.cerrar"))}</button></div>`));
  document.body.append(d);
  return d;
}

function errorDispositivo(e) {
  const clave = e?.name === "NotAllowedError" ? "error.permiso_denegado"
    : e?.name === "NotFoundError" ? "error.sin_dispositivo" : (e?.clave ?? "error.inesperado");
  avisoError({ clave });
}

// alSubir(files) recibe lotes de fotos (File) y devuelve una promesa.
export async function abrirCamara(nombreClase, alSubir) {
  comprobarSoporte();
  let flujo;
  try {
    flujo = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
  } catch (e) { errorDispositivo(e); return; }

  const cuerpo = html(`
    <div class="camara">
      <video autoplay playsinline muted></video>
      <div class="controles-captura">
        <label class="oculto-si-uno"><span>${esc(t("captura.camara"))}</span><select></select></label>
        <button data-foto>${esc(t("captura.foto"))}</button>
        <button class="secundario" data-rafaga>${esc(t("captura.rafaga"))}</button>
        <p class="ayuda">${esc(t("captura.rafaga_ayuda"))}</p>
        <p class="contador-captura" aria-live="polite"></p>
        <div class="tira"></div>
      </div>
    </div>`);
  const d = ventana(t("captura.titulo_camara", { clase: nombreClase }), cuerpo);
  const video = d.querySelector("video");
  const selector = d.querySelector("select");
  const contador = d.querySelector(".contador-captura");
  const tira = d.querySelector(".tira");
  const lienzo = document.createElement("canvas");
  let pendientes = [];
  let hechas = 0;
  let enviando = Promise.resolve();
  let rafaga = null;
  video.srcObject = flujo;

  const camaras = (await navigator.mediaDevices.enumerateDevices()).filter((x) => x.kind === "videoinput");
  selector.innerHTML = camaras.map((c, i) => `<option value="${esc(c.deviceId)}">${esc(c.label || t("captura.camara_n", { n: i + 1 }))}</option>`).join("");
  selector.closest("label").hidden = camaras.length < 2;
  selector.addEventListener("change", async () => {
    flujo.getTracks().forEach((x) => x.stop());
    try {
      flujo = await navigator.mediaDevices.getUserMedia({ video: { deviceId: { exact: selector.value } } });
      video.srcObject = flujo;
    } catch (e) { errorDispositivo(e); }
  });

  function enviar() {
    if (!pendientes.length) return enviando;
    const lote = pendientes;
    pendientes = [];
    enviando = enviando.then(() => alSubir(lote)).catch(avisoError);
    return enviando;
  }

  function foto() {
    if (!video.videoWidth) return;
    const escala = Math.min(1, LADO_FOTO / Math.max(video.videoWidth, video.videoHeight));
    lienzo.width = Math.round(video.videoWidth * escala);
    lienzo.height = Math.round(video.videoHeight * escala);
    lienzo.getContext("2d").drawImage(video, 0, 0, lienzo.width, lienzo.height);
    lienzo.toBlob((blob) => {
      if (!blob) return;
      hechas++;
      pendientes.push(new File([blob], `camara-${Date.now()}-${hechas}.jpg`, { type: "image/jpeg" }));
      contador.textContent = t("captura.fotos_hechas", { n: hechas });
      const mini = document.createElement("img");
      mini.src = URL.createObjectURL(blob);
      mini.alt = "";
      mini.addEventListener("load", () => URL.revokeObjectURL(mini.src), { once: true });
      tira.prepend(mini);
      while (tira.children.length > 8) tira.lastElementChild.remove();
      if (pendientes.length >= LOTE_FOTOS) enviar();
    }, "image/jpeg", 0.9);
  }

  const pararRafaga = () => { clearInterval(rafaga); rafaga = null; d.querySelector("[data-rafaga]").classList.remove("activo"); };
  const botonRafaga = d.querySelector("[data-rafaga]");
  botonRafaga.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    // Con la captura del puntero la ráfaga sigue aunque la ventana cambie de tamaño al añadir fotos.
    botonRafaga.setPointerCapture(e.pointerId);
    botonRafaga.classList.add("activo");
    foto();
    rafaga = setInterval(foto, INTERVALO_RAFAGA);
  });
  for (const ev of ["pointerup", "pointercancel", "lostpointercapture"]) botonRafaga.addEventListener(ev, pararRafaga);
  botonRafaga.addEventListener("keydown", (e) => { if ((e.key === " " || e.key === "Enter") && !rafaga && !e.repeat) { botonRafaga.classList.add("activo"); foto(); rafaga = setInterval(foto, INTERVALO_RAFAGA); } });
  botonRafaga.addEventListener("keyup", pararRafaga);
  d.querySelector("[data-foto]").addEventListener("click", foto);

  d.querySelector("[data-cerrar]").addEventListener("click", () => d.close());
  d.addEventListener("close", async () => {
    pararRafaga();
    flujo.getTracks().forEach((x) => x.stop());
    await new Promise((r) => setTimeout(r, 100)); // espera a la última foto
    await enviar();
    if (hechas) aviso(t("captura.fotos_guardadas", { n: hechas }));
    d.remove();
  });
  d.showModal();
}

// alSubir(file, porPalabras) recibe la grabación completa; el servidor la trocea en fragmentos de 1 s,
// o en uno por palabra.
export async function abrirMicrofono(nombreClase, alSubir) {
  comprobarSoporte();
  let flujo;
  try {
    flujo = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
  } catch (e) { errorDispositivo(e); return; }

  const cuerpo = html(`
    <div class="microfono">
      <div class="nivel" aria-hidden="true"><span></span></div>
      <p class="tiempo" aria-live="polite">0,0 s</p>
      <div class="botonera">
        <button data-grabar>● ${esc(t("captura.grabar"))}</button>
        <button class="secundario" data-un-segundo>${esc(t("captura.un_segundo"))}</button>
        <button class="secundario" data-palabras>● ${esc(t("captura.palabras"))}</button>
      </div>
      <p class="ayuda">${esc(t("captura.microfono_ayuda"))}</p>
      <p class="ayuda">${esc(t("captura.palabras_ayuda"))}</p>
      <p class="contador-captura" aria-live="polite"></p>
    </div>`);
  const d = ventana(t("captura.titulo_microfono", { clase: nombreClase }), cuerpo);
  const nivel = d.querySelector(".nivel span");
  const tiempo = d.querySelector(".tiempo");
  const contador = d.querySelector(".contador-captura");
  const botonGrabar = d.querySelector("[data-grabar]");
  const botonUno = d.querySelector("[data-un-segundo]");
  const botonPalabras = d.querySelector("[data-palabras]");

  // Medidor de nivel para comprobar que el micrófono capta sonido.
  const contexto = new AudioContext();
  const analizador = contexto.createAnalyser();
  analizador.fftSize = 512;
  contexto.createMediaStreamSource(flujo).connect(analizador);
  const muestras = new Uint8Array(analizador.fftSize);
  let animacion;
  const dibujar = () => {
    analizador.getByteTimeDomainData(muestras);
    let pico = 0;
    for (const x of muestras) pico = Math.max(pico, Math.abs(x - 128));
    nivel.style.width = `${Math.min(100, (pico / 128) * 140)}%`;
    animacion = requestAnimationFrame(dibujar);
  };
  dibujar();

  const tipos = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/mp4", "audio/webm"];
  const mime = tipos.find((x) => window.MediaRecorder?.isTypeSupported?.(x)) ?? "";
  const extension = mime.includes("ogg") ? "ogg" : mime.includes("mp4") ? "m4a" : "webm";
  let grabador = null;
  let inicio = 0;
  let reloj = null;
  let segundos = 0;
  let palabras = 0;
  let enviando = Promise.resolve();

  function empezar(boton, { duracionMs = 0, porPalabras = false } = {}) {
    const trozos = [];
    const texto = boton.textContent;
    grabador = new MediaRecorder(flujo, mime ? { mimeType: mime } : undefined);
    grabador.addEventListener("dataavailable", (e) => e.data.size && trozos.push(e.data));
    grabador.addEventListener("stop", () => {
      clearInterval(reloj);
      boton.textContent = texto;
      boton.classList.remove("activo");
      for (const b of [botonGrabar, botonUno, botonPalabras]) b.disabled = false;
      const duracion = (performance.now() - inicio) / 1000;
      if (duracion < 0.3) return;
      if (!porPalabras) {
        segundos += Math.floor(duracion + 0.75);
        contador.textContent = t("captura.segundos_grabados", { n: segundos });
      }
      const archivo = new File(trozos, `microfono-${Date.now()}.${extension}`, { type: mime || "audio/webm" });
      enviando = enviando.then(() => alSubir(archivo, porPalabras)).then((r) => {
        if (!porPalabras || !r) return;
        palabras += r.anadidas;
        contador.textContent = t("captura.palabras_guardadas", { n: palabras });
      }).catch(avisoError);
    });
    grabador.start();
    inicio = performance.now();
    if (!duracionMs) boton.textContent = `■ ${t("captura.parar")}`;
    boton.classList.add("activo");
    for (const b of [botonGrabar, botonUno, botonPalabras]) b.disabled = b !== boton || duracionMs > 0;
    reloj = setInterval(() => {
      tiempo.textContent = `${((performance.now() - inicio) / 1000).toLocaleString(document.documentElement.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} s`;
    }, 100);
    if (duracionMs) setTimeout(() => grabador?.state === "recording" && grabador.stop(), duracionMs);
  }

  const alternar = (boton, opciones) => boton.addEventListener("click", () => {
    if (grabador?.state === "recording") grabador.stop();
    else empezar(boton, opciones);
  });
  alternar(botonGrabar);
  alternar(botonPalabras, { porPalabras: true });
  botonUno.addEventListener("click", () => empezar(botonUno, { duracionMs: 1150 }));

  d.querySelector("[data-cerrar]").addEventListener("click", () => d.close());
  d.addEventListener("close", async () => {
    if (grabador?.state === "recording") grabador.stop();
    cancelAnimationFrame(animacion);
    await new Promise((r) => setTimeout(r, 150));
    flujo.getTracks().forEach((x) => x.stop());
    contexto.close();
    await enviando;
    d.remove();
  });
  d.showModal();
}
