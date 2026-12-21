// Captura de cámara y micrófono para los modelos exportados (página HTML y TurboWarp).
// Entrega lo que espera motor.js: ImageData para imágenes y 1 s de sonido a 16 kHz.
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
var CapturaEMML = (function () {
  "use strict";
  const FS = 16000;
  // Las fotos se usan a su tamaño (como en el servidor) salvo las enormes, que se reducen.
  const LADO_MAXIMO = 4096;

  // Imagen (img, video, canvas o ImageBitmap) → ImageData, reducida si es muy grande.
  function imagenDe(fuente) {
    const ancho = fuente.videoWidth || fuente.naturalWidth || fuente.width;
    const alto = fuente.videoHeight || fuente.naturalHeight || fuente.height;
    if (!ancho || !alto) return null;
    const f = Math.min(1, LADO_MAXIMO / Math.max(ancho, alto));
    const lienzo = document.createElement("canvas");
    lienzo.width = Math.max(1, Math.round(ancho * f));
    lienzo.height = Math.max(1, Math.round(alto * f));
    const ctx = lienzo.getContext("2d", { willReadFrequently: true });
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(fuente, 0, 0, lienzo.width, lienzo.height);
    return ctx.getImageData(0, 0, lienzo.width, lienzo.height);
  }

  // Archivo de imagen → ImageData
  function leerImagen(archivo) {
    return new Promise((resolver, rechazar) => {
      const img = new Image();
      const url = URL.createObjectURL(archivo);
      img.onload = () => { URL.revokeObjectURL(url); resolver(imagenDe(img)); };
      img.onerror = () => { URL.revokeObjectURL(url); rechazar(new Error("imagen")); };
      img.src = url;
    });
  }

  function remuestrear(x, desde, hacia) {
    if (desde === hacia) return Float32Array.from(x);
    const n = Math.floor((x.length * hacia) / desde);
    const y = new Float32Array(n);
    const paso = desde / hacia;
    for (let i = 0; i < n; i++) {
      // Media de las muestras que caen en cada muestra nueva (evita el solapamiento al bajar de 48 kHz).
      const a = i * paso, b = Math.min(x.length, a + paso);
      let suma = 0, cuenta = 0;
      for (let j = Math.floor(a); j < b; j++) { suma += x[j]; cuenta++; }
      y[i] = cuenta ? suma / cuenta : 0;
    }
    return y;
  }

  // Archivo de sonido (wav, mp3, ogg...) → primer segundo a 16 kHz, mono.
  // Un contexto de 16 kHz decodifica y remuestrea a la vez (un .wav de 16 kHz queda tal cual).
  async function leerSonido(archivo) {
    const datos = await archivo.arrayBuffer();
    const Contexto = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const audio = await new Contexto(1, FS, FS).decodeAudioData(datos);
    const mezcla = new Float32Array(Math.min(audio.length, FS));
    for (let c = 0; c < audio.numberOfChannels; c++) {
      const canal = audio.getChannelData(c);
      for (let i = 0; i < mezcla.length; i++) mezcla[i] += canal[i] / audio.numberOfChannels;
    }
    return mezcla;
  }

  class Microfono {
    static async abrir() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) throw new Error("microfono");
      const flujo = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
      });
      return new Microfono(flujo);
    }

    constructor(flujo) {
      this.flujo = flujo;
      this.contexto = new (window.AudioContext || window.webkitAudioContext)();
      const origen = this.contexto.createMediaStreamSource(flujo);
      this.analizador = this.contexto.createAnalyser();
      this.analizador.fftSize = 512;
      origen.connect(this.analizador);
      this.procesador = this.contexto.createScriptProcessor(4096, 1, 1);
      this.capacidad = Math.ceil(this.contexto.sampleRate * 2);
      this.anillo = new Float32Array(this.capacidad);
      this.escritas = 0;
      this.procesador.onaudioprocess = (e) => {
        const entrada = e.inputBuffer.getChannelData(0);
        for (let i = 0; i < entrada.length; i++) this.anillo[(this.escritas + i) % this.capacidad] = entrada[i];
        this.escritas += entrada.length;
      };
      origen.connect(this.procesador);
      const silencio = this.contexto.createGain();
      silencio.gain.value = 0;
      this.procesador.connect(silencio).connect(this.contexto.destination);
      this.muestrasNivel = new Uint8Array(this.analizador.fftSize);
    }

    get frecuencia() { return this.contexto.sampleRate; }
    get posicion() { return this.escritas; }

    nivel() {
      this.analizador.getByteTimeDomainData(this.muestrasNivel);
      let pico = 0;
      for (const x of this.muestrasNivel) pico = Math.max(pico, Math.abs(x - 128));
      return pico / 128;
    }

    // Último segundo grabado, a 16 kHz.
    ultimoSegundo() {
      const n = Math.min(Math.round(this.contexto.sampleRate), this.escritas, this.capacidad);
      const x = new Float32Array(n);
      const inicio = this.escritas - n;
      for (let i = 0; i < n; i++) x[i] = this.anillo[(inicio + i) % this.capacidad];
      return remuestrear(x, this.contexto.sampleRate, FS);
    }

    // Espera a tener un segundo nuevo y lo devuelve.
    async grabarSegundo() {
      if (this.contexto.state === "suspended") await this.contexto.resume();
      const objetivo = this.escritas + this.contexto.sampleRate;
      while (this.escritas < objetivo) await new Promise((r) => setTimeout(r, 50));
      return this.ultimoSegundo();
    }

    cerrar() {
      this.procesador.onaudioprocess = null;
      this.flujo.getTracks().forEach((p) => p.stop());
      this.contexto.close();
    }
  }

  return { imagenDe, leerImagen, leerSonido, remuestrear, Microfono, FS };
})();
if (typeof module !== "undefined" && module.exports) module.exports = CapturaEMML;
