// Grabación de sonido sin comprimir para las pruebas: guarda los últimos segundos del micrófono
// y los entrega como WAV de 16 kHz, mono y 16 bits (el mismo formato que los ejemplos).
const FRECUENCIA = 16000;
const SEGUNDOS_GUARDADOS = 3;

export class Grabadora {
  static async abrir() {
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) throw { clave: "error.necesita_https" };
    const flujo = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
    });
    return new Grabadora(flujo);
  }

  constructor(flujo) {
    this.flujo = flujo;
    this.contexto = new AudioContext();
    this.origen = this.contexto.createMediaStreamSource(flujo);
    this.analizador = this.contexto.createAnalyser();
    this.analizador.fftSize = 512;
    this.origen.connect(this.analizador);
    // ScriptProcessor está en desuso pero funciona en todos los navegadores sin archivos extra.
    this.procesador = this.contexto.createScriptProcessor(4096, 1, 1);
    this.capacidad = Math.ceil(this.contexto.sampleRate * SEGUNDOS_GUARDADOS);
    this.anillo = new Float32Array(this.capacidad);
    this.escritas = 0;
    this.procesador.onaudioprocess = (e) => {
      const entrada = e.inputBuffer.getChannelData(0);
      for (let i = 0; i < entrada.length; i++) this.anillo[(this.escritas + i) % this.capacidad] = entrada[i];
      this.escritas += entrada.length;
    };
    this.origen.connect(this.procesador);
    // Hay que conectarlo a la salida para que se ejecute; la salida va en silencio.
    const silencio = this.contexto.createGain();
    silencio.gain.value = 0;
    this.procesador.connect(silencio).connect(this.contexto.destination);
    this.muestrasNivel = new Uint8Array(this.analizador.fftSize);
  }

  // Volumen actual entre 0 y 1 (para el medidor).
  nivel() {
    this.analizador.getByteTimeDomainData(this.muestrasNivel);
    let pico = 0;
    for (const x of this.muestrasNivel) pico = Math.max(pico, Math.abs(x - 128));
    return pico / 128;
  }

  // Muestras grabadas desde el principio (para saber cuándo hay un segundo nuevo).
  get posicion() { return this.escritas; }
  get frecuencia() { return this.contexto.sampleRate; }

  // Último segundo (o los segundos pedidos) como archivo WAV.
  ultimos(segundos = 1) {
    const n = Math.min(Math.round(this.contexto.sampleRate * segundos), this.escritas, this.capacidad);
    const original = new Float32Array(n);
    const inicio = this.escritas - n;
    for (let i = 0; i < n; i++) original[i] = this.anillo[(inicio + i) % this.capacidad];
    return wav(remuestrear(original, this.contexto.sampleRate, FRECUENCIA), FRECUENCIA);
  }

  cerrar() {
    this.procesador.onaudioprocess = null;
    this.flujo.getTracks().forEach((x) => x.stop());
    this.contexto.close();
  }
}

function remuestrear(x, desde, hacia) {
  if (desde === hacia) return x;
  const n = Math.floor((x.length * hacia) / desde);
  const y = new Float32Array(n);
  const paso = desde / hacia;
  for (let i = 0; i < n; i++) {
    // Media de las muestras que caen en cada muestra nueva: evita el ruido de solapamiento al bajar de 48 kHz.
    const a = i * paso;
    const b = Math.min(x.length, a + paso);
    let suma = 0;
    let cuenta = 0;
    for (let j = Math.floor(a); j < b; j++) { suma += x[j]; cuenta++; }
    y[i] = cuenta ? suma / cuenta : 0;
  }
  return y;
}

function wav(muestras, frecuencia) {
  const datos = new DataView(new ArrayBuffer(44 + muestras.length * 2));
  const texto = (pos, s) => [...s].forEach((c, i) => datos.setUint8(pos + i, c.charCodeAt(0)));
  texto(0, "RIFF");
  datos.setUint32(4, 36 + muestras.length * 2, true);
  texto(8, "WAVE");
  texto(12, "fmt ");
  datos.setUint32(16, 16, true);
  datos.setUint16(20, 1, true);
  datos.setUint16(22, 1, true);
  datos.setUint32(24, frecuencia, true);
  datos.setUint32(28, frecuencia * 2, true);
  datos.setUint16(32, 2, true);
  datos.setUint16(34, 16, true);
  texto(36, "data");
  datos.setUint32(40, muestras.length * 2, true);
  for (let i = 0; i < muestras.length; i++) {
    const v = Math.max(-1, Math.min(1, muestras[i]));
    datos.setInt16(44 + i * 2, v < 0 ? v * 0x8000 : v * 0x7fff, true);
  }
  return new Blob([datos.buffer], { type: "audio/wav" });
}
