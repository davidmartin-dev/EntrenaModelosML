// Preprocesado log-mel para el navegador (TurboWarp, App Inventor WebView).
// Misma especificación que referencia.py; las constantes llegan en un objeto
// con el contenido de mel_constantes.json (en la extensión irán incrustadas).

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (-2 * Math.PI) / len;
    for (let i = 0; i < n; i += len) {
      for (let k = 0; k < len / 2; k++) {
        const c = Math.cos(ang * k), s = Math.sin(ang * k);
        const br = re[i + k + len / 2], bi = im[i + k + len / 2];
        const tr = br * c - bi * s, ti = br * s + bi * c;
        re[i + k + len / 2] = re[i + k] - tr;
        im[i + k + len / 2] = im[i + k] - ti;
        re[i + k] += tr;
        im[i + k] += ti;
      }
    }
  }
}

// audio: Int16Array (o Float32Array en [-1, 1] con esFloat=true) de 16000 muestras.
function logMel(audio, C, esFloat = false) {
  const salida = new Float32Array(C.tramas * C.bandas);
  const re = new Float64Array(C.fft), im = new Float64Array(C.fft);
  for (let t = 0; t < C.tramas; t++) {
    re.fill(0); im.fill(0);
    for (let i = 0; i < C.ventana; i++) {
      const m = audio[t * C.salto + i] ?? 0;
      re[i] = (esFloat ? m : m / 32768) * C.hann[i];
    }
    fft(re, im);
    let p = 0;
    for (let b = 0; b < C.bandas; b++) {
      let e = 0;
      for (let k = 0; k < C.mel_longitud[b]; k++) {
        const j = C.mel_inicio[b] + k;
        e += C.mel_pesos[p + k] * (re[j] * re[j] + im[j] * im[j]);
      }
      p += C.mel_longitud[b];
      salida[t * C.bandas + b] = Math.log(e + C.eps);
    }
  }
  return salida;
}

if (typeof module !== "undefined") module.exports = { logMel };
