// Motor de EntrenaModelosML para usar un modelo exportado (formato «portable», versión 1).
// JavaScript puro, sin dependencias: funciona en el navegador, en TurboWarp y en Node.
// Hace las mismas cuentas que motor.py (el motor de referencia).
//
//   const m = new EntrenaModelosML.Modelo(json);
//   m.predecir("hola, ¿qué tal?")                 // texto
//   m.predecir(imageData)                        // imagen: {data (RGBA), width, height}
//   m.predecir(muestras)                         // sonido: Float32Array de 1 s a 16 kHz
//   → { clase, confianza (0 a 1), confianzas: { clase: probabilidad } }
//
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
var EntrenaModelosML = (function () {
  "use strict";
  const VERSION_FORMATO = 1;
  const FS = 16000;

  // --- Tablas --------------------------------------------------------------------------

  function base64ABytes(b64) {
    if (typeof atob === "function") {
      const s = atob(b64);
      const bytes = new Uint8Array(s.length);
      for (let i = 0; i < s.length; i++) bytes[i] = s.charCodeAt(i);
      return bytes;
    }
    return new Uint8Array(Buffer.from(b64, "base64"));
  }

  function mediaAFloat(h) {
    const s = (h & 0x8000) ? -1 : 1, e = (h >> 10) & 0x1f, f = h & 0x3ff;
    if (e === 0) return s * Math.pow(2, -14) * (f / 1024);
    if (e === 31) return f ? NaN : s * Infinity;
    return s * Math.pow(2, e - 15) * (1 + f / 1024);
  }

  // {tipo, forma, b64} → Float32Array (o Int32Array para enteros) con .forma
  function tabla(d) {
    if (d == null) return null;
    const bytes = base64ABytes(d.b64);
    const vista = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const n = d.forma.reduce((a, b) => a * b, 1);
    let a;
    if (d.tipo === "f32") { a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = vista.getFloat32(4 * i, true); }
    else if (d.tipo === "f16") { a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = mediaAFloat(vista.getUint16(2 * i, true)); }
    else if (d.tipo === "i32") { a = new Int32Array(n); for (let i = 0; i < n; i++) a[i] = vista.getInt32(4 * i, true); }
    else if (d.tipo === "i16") { a = new Int32Array(n); for (let i = 0; i < n; i++) a[i] = vista.getInt16(2 * i, true); }
    else if (d.tipo === "u8") { a = Int32Array.from(bytes); }
    else if (d.tipo === "i8") { a = Int32Array.from(new Int8Array(bytes.buffer, bytes.byteOffset, bytes.byteLength)); }
    else throw new Error("tipo de tabla desconocido: " + d.tipo);
    a.forma = d.forma;
    return a;
  }

  // --- Texto ---------------------------------------------------------------------------

  const MAPA = { "á": "a", "à": "a", "ä": "a", "â": "a", "é": "e", "è": "e", "ë": "e", "ê": "e", "í": "i", "ì": "i",
    "ï": "i", "î": "i", "ó": "o", "ò": "o", "ö": "o", "ô": "o", "ú": "u", "ù": "u", "ü": "u", "û": "u", "ñ": "n", "ç": "c" };

  function tokenizar(texto) {
    const tokens = [];
    let actual = "";
    for (let ch of String(texto).toLowerCase()) {
      ch = MAPA[ch] || ch;
      const c = ch.charCodeAt(0);
      if (ch.length === 1 && ((c >= 97 && c <= 122) || (c >= 48 && c <= 57))) actual += ch;
      else if (actual) { tokens.push(actual); actual = ""; }
    }
    if (actual) tokens.push(actual);
    return tokens;
  }

  // --- Frases (2.0): subpalabras como BERT multilingüe y media de vectores --------------

  const CONTROL = /[\p{Cc}\p{Cf}\p{Cn}\p{Co}]/u, ESPACIO = /\s/u, PUNTUACION = /\p{P}/u, MARCA = /\p{Mn}/gu;
  const esCJK = (c) => (c >= 0x4E00 && c <= 0x9FFF) || (c >= 0x3400 && c <= 0x4DBF) || (c >= 0x20000 && c <= 0x2A6DF) ||
    (c >= 0x2A700 && c <= 0x2B73F) || (c >= 0x2B740 && c <= 0x2B81F) || (c >= 0x2B820 && c <= 0x2CEAF) ||
    (c >= 0xF900 && c <= 0xFAFF) || (c >= 0x2F800 && c <= 0x2FA1F);
  const esPuntuacion = (ch) => { const c = ch.codePointAt(0); return (c >= 33 && c <= 126 && !/[A-Za-z0-9]/.test(ch)) || PUNTUACION.test(ch); };

  function palabrasBert(texto) {
    let limpio = "";
    for (const ch of String(texto)) {
      const c = ch.codePointAt(0);
      if (c === 0 || c === 0xFFFD || (CONTROL.test(ch) && ch !== "\t" && ch !== "\n" && ch !== "\r")) continue;
      if (ESPACIO.test(ch)) limpio += " ";
      else if (esCJK(c)) limpio += " " + ch + " ";
      else limpio += ch;
    }
    const t = limpio.normalize("NFD").replace(MARCA, "").toLowerCase();
    const palabras = [];
    let actual = "";
    for (const ch of t) {
      if (ESPACIO.test(ch) || esPuntuacion(ch)) {
        if (actual) { palabras.push(actual); actual = ""; }
        if (!ESPACIO.test(ch)) palabras.push(ch);
      } else actual += ch;
    }
    if (actual) palabras.push(actual);
    return palabras;
  }

  function subpalabras(texto, indice, desconocida, maxCaracteres = 100) {
    const ids = [];
    for (const palabra of palabrasBert(texto)) {
      const letras = Array.from(palabra);
      if (letras.length > maxCaracteres) { ids.push(desconocida); continue; }
      let trozos = [], inicio = 0;
      while (inicio < letras.length) {
        let fin = letras.length, hallado;
        while (inicio < fin) {
          const trozo = (inicio === 0 ? "" : "##") + letras.slice(inicio, fin).join("");
          if (indice.has(trozo)) { hallado = indice.get(trozo); break; }
          fin--;
        }
        if (hallado === undefined) { trozos = [desconocida]; break; }
        trozos.push(hallado);
        inicio = fin;
      }
      ids.push(...trozos);
    }
    return ids;
  }

  function vectorFrase(texto, r) {
    const ids = subpalabras(texto, r._indice, r.desconocida, r.max_caracteres || 100);
    const d = r.dimension, x = new Float64Array(d);
    for (const i of ids) { const e = r._escalas[i]; for (let k = 0; k < d; k++) x[k] += r._vectores[i * d + k] * e; }
    if (ids.length) for (let k = 0; k < d; k++) x[k] /= ids.length;
    let n = 0; for (let k = 0; k < d; k++) n += x[k] * x[k];
    n = Math.sqrt(n);
    if (n > 0) for (let k = 0; k < d; k++) x[k] /= n;
    return x;
  }

  // --- Imagen (igual que ImageOps.fit de Pillow con BICUBIC) --------------------------------

  const PRECISION = 22;

  function cubica(x) {
    const a = -0.5;
    if (x < 0) x = -x;
    if (x < 1) return ((a + 2) * x - (a + 3)) * x * x + 1;
    if (x < 2) return (((x - 5) * x + 8) * x - 4) * a;
    return 0;
  }

  function coeficientes(tamEntrada, ini, fin, tamSalida) {
    const escala = (fin - ini) / tamSalida;
    const escalaFiltro = Math.max(escala, 1);
    const soporte = 2 * escalaFiltro;
    const lista = [];
    for (let xx = 0; xx < tamSalida; xx++) {
      const centro = ini + (xx + 0.5) * escala;
      const xmin = Math.max(Math.trunc(centro - soporte + 0.5), 0);
      const xmax = Math.min(Math.trunc(centro + soporte + 0.5), tamEntrada) - xmin;
      const k = new Float64Array(xmax);
      let ww = 0;
      for (let x = 0; x < xmax; x++) { k[x] = cubica((x + xmin - centro + 0.5) / escalaFiltro); ww += k[x]; }
      const ki = new Int32Array(xmax);
      for (let x = 0; x < xmax; x++) {
        const v = ww !== 0 ? k[x] / ww : 0;
        ki[x] = Math.trunc(v * (1 << PRECISION) + (v < 0 ? -0.5 : 0.5));
      }
      lista.push({ xmin, k: ki });
    }
    return lista;
  }

  function recortar8(v) {
    v = Math.floor(v / (1 << PRECISION));
    return v < 0 ? 0 : v > 255 ? 255 : v;
  }

  // canales: Uint8Array (alto × ancho × c) → (lado × lado × c) con recorte centrado
  function ajustar(pix, ancho, alto, c, lado) {
    const razon = ancho / alto;
    let rw, rh;
    if (razon === 1) { rw = ancho; rh = alto; } else if (razon >= 1) { rw = alto; rh = alto; } else { rw = ancho; rh = ancho; }
    const x0 = (ancho - rw) * 0.5, y0 = (alto - rh) * 0.5;
    const ch = coeficientes(ancho, x0, x0 + rw, lado);
    const cv = coeficientes(alto, y0, y0 + rh, lado);
    // Pasada horizontal solo de las filas que usa la vertical (como Pillow).
    const fila0 = cv[0].xmin, fila1 = cv[lado - 1].xmin + cv[lado - 1].k.length;
    const necesitaH = rw !== ancho || x0 !== 0 || lado !== ancho;
    const necesitaV = rh !== alto || y0 !== 0 || lado !== alto;
    let tmp = pix, tw = ancho, desp = 0;
    if (necesitaH) {
      const filas = necesitaV ? fila1 - fila0 : alto;
      desp = necesitaV ? fila0 : 0;
      tmp = new Uint8Array(filas * lado * c);
      for (let y = 0; y < filas; y++) {
        for (let xx = 0; xx < lado; xx++) {
          const { xmin, k } = ch[xx];
          for (let ci = 0; ci < c; ci++) {
            let s = 1 << (PRECISION - 1);
            for (let x = 0; x < k.length; x++) s += pix[((y + desp) * ancho + xmin + x) * c + ci] * k[x];
            tmp[(y * lado + xx) * c + ci] = recortar8(s);
          }
        }
      }
      tw = lado;
    }
    if (!necesitaV) return tmp;
    const salida = new Uint8Array(lado * lado * c);
    for (let yy = 0; yy < lado; yy++) {
      const { xmin, k } = cv[yy];
      for (let x = 0; x < lado; x++) {
        for (let ci = 0; ci < c; ci++) {
          let s = 1 << (PRECISION - 1);
          for (let y = 0; y < k.length; y++) s += tmp[((xmin - desp + y) * tw + x) * c + ci] * k[y];
          salida[(yy * lado + x) * c + ci] = recortar8(s);
        }
      }
    }
    return salida;
  }

  // imagen: {data: RGBA, width, height} (ImageData de un canvas o equivalente)
  function prepararImagen(imagen, lado, gris) {
    const { width: ancho, height: alto, data } = imagen;
    const c = gris ? 1 : 3;
    const pix = new Uint8Array(ancho * alto * c);
    for (let i = 0; i < ancho * alto; i++) {
      const r = data[4 * i], g = data[4 * i + 1], b = data[4 * i + 2];
      if (gris) pix[i] = (r * 19595 + g * 38470 + b * 7471 + 0x8000) >> 16;
      else { pix[3 * i] = r; pix[3 * i + 1] = g; pix[3 * i + 2] = b; }
    }
    return ajustar(pix, ancho, alto, c, lado);
  }

  // --- Audio -----------------------------------------------------------------------------

  function ajustarAudio(x) {
    const s = new Float32Array(FS);
    s.set(x.length > FS ? x.subarray(0, FS) : x);
    return s;
  }

  function fft(re, im) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = -2 * Math.PI / len;
      for (let k = 0; k < len / 2; k++) {
        const c = Math.cos(ang * k), s = Math.sin(ang * k);
        for (let i = 0; i < n; i += len) {
          const a = i + k, b = a + len / 2;
          const tr = re[b] * c - im[b] * s, ti = re[b] * s + im[b] * c;
          re[b] = re[a] - tr; im[b] = im[a] - ti;
          re[a] += tr; im[a] += ti;
        }
      }
    }
  }

  const cacheMel = {};

  function bancoMel(bandas, nfft, fmin, fmax) {
    const clave = [bandas, nfft, fmin, fmax].join(",");
    if (cacheMel[clave]) return cacheMel[clave];
    const aMel = (f) => 2595 * Math.log10(1 + f / 700);
    const aHz = (m) => 700 * (Math.pow(10, m / 2595) - 1);
    const m0 = aMel(fmin), m1 = aMel(fmax);
    const puntos = [];
    for (let i = 0; i < bandas + 2; i++) puntos.push(aHz(m0 + (m1 - m0) * i / (bandas + 1)));
    const bins = nfft / 2 + 1;
    const banco = [];
    for (let b = 0; b < bandas; b++) {
      const fila = new Float32Array(bins);
      for (let k = 0; k < bins; k++) {
        const f = k * FS / nfft;
        const sube = (f - puntos[b]) / (puntos[b + 1] - puntos[b]);
        const baja = (puntos[b + 2] - f) / (puntos[b + 2] - puntos[b + 1]);
        fila[k] = Math.max(0, Math.min(sube, baja));
      }
      banco.push(fila);
    }
    return (cacheMel[clave] = banco);
  }

  function hann(n) {
    const w = new Float32Array(n);
    for (let i = 0; i < n; i++) w[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / n);
    return w;
  }

  // → Float32Array tramas × bandas
  function logMel(x, r) {
    const tramas = 1 + Math.floor((x.length - r.ventana) / r.salto);
    const w = hann(r.ventana), banco = bancoMel(r.bandas, r.fft, r.fmin, r.fmax);
    const salida = new Float32Array(tramas * r.bandas);
    const re = new Float64Array(r.fft), im = new Float64Array(r.fft);
    for (let t = 0; t < tramas; t++) {
      re.fill(0); im.fill(0);
      for (let i = 0; i < r.ventana; i++) re[i] = Math.fround(x[t * r.salto + i] * w[i]);
      fft(re, im);
      for (let b = 0; b < r.bandas; b++) {
        const fila = banco[b];
        let e = 0;
        for (let k = 0; k <= r.fft / 2; k++) if (fila[k]) e += fila[k] * (re[k] * re[k] + im[k] * im[k]);
        salida[t * r.bandas + b] = Math.log(e + r.eps);
      }
    }
    salida.tramas = tramas;
    return salida;
  }

  function mfcc(x, r) {
    const lm = logMel(x, r), B = r.bandas, N = r.coeficientes, T = lm.tramas;
    const c = new Float64Array(T * N);
    for (let k = 0; k < N; k++) {
      const f = Math.sqrt(2 / B) / (k === 0 ? Math.SQRT2 : 1);
      for (let t = 0; t < T; t++) {
        let s = 0;
        for (let n = 0; n < B; n++) s += lm[t * B + n] * Math.fround(Math.cos(Math.PI / B * (n + 0.5) * k) * f);
        c[t * N + k] = s;
      }
    }
    const salida = [];
    const media = (t0, t1) => { const m = new Float64Array(N); for (let t = t0; t < t1; t++) for (let k = 0; k < N; k++) m[k] += c[t * N + k]; return m.map((v) => v / (t1 - t0)); };
    const todo = media(0, T);
    const desv = new Float64Array(N);
    for (let t = 0; t < T; t++) for (let k = 0; k < N; k++) desv[k] += (c[t * N + k] - todo[k]) ** 2;
    salida.push(...todo, ...desv.map((v) => Math.sqrt(v / T)));
    // Tramos como numpy.array_split: los primeros llevan una trama más.
    const base = Math.floor(T / r.segmentos), extra = T % r.segmentos;
    let t0 = 0;
    for (let s = 0; s < r.segmentos; s++) {
      const largo = base + (s < extra ? 1 : 0);
      salida.push(...media(t0, t0 + largo));
      t0 += largo;
    }
    return Float32Array.from(salida);
  }

  function parchesYamnet(x, r, mel) {
    const minimo = (r.parche - 1) * r.salto + r.ventana;
    const saltoMuestras = r.salto_parche * r.salto;
    let n = Math.max(x.length, minimo);
    n = minimo + saltoMuestras * Math.ceil((n - minimo) / saltoMuestras);
    const s = new Float32Array(n); s.set(x);
    const tramas = 1 + Math.floor((n - r.ventana) / r.salto);
    const w = hann(r.ventana), bandas = mel.forma[1], bins = mel.forma[0];
    const lm = new Float32Array(tramas * bandas);
    const re = new Float64Array(r.fft), im = new Float64Array(r.fft), mag = new Float64Array(bins);
    for (let t = 0; t < tramas; t++) {
      re.fill(0); im.fill(0);
      for (let i = 0; i < r.ventana; i++) re[i] = Math.fround(s[t * r.salto + i] * w[i]);
      fft(re, im);
      for (let k = 0; k < bins; k++) mag[k] = Math.sqrt(re[k] * re[k] + im[k] * im[k]);
      for (let b = 0; b < bandas; b++) {
        let e = 0;
        for (let k = 0; k < bins; k++) e += mag[k] * mel[k * bandas + b];
        lm[t * bandas + b] = Math.log(e + r.eps);
      }
    }
    const total = 1 + Math.floor((tramas - r.parche) / r.salto_parche);
    const parches = [];
    for (let i = 0; i < total; i++) parches.push(lm.slice(i * r.salto_parche * bandas, (i * r.salto_parche + r.parche) * bandas));
    return parches;
  }

  // --- Red -----------------------------------------------------------------------------

  function activar(x, f) {
    if (!f || f === "lineal") return x;
    if (f === "relu") { for (let i = 0; i < x.length; i++) if (x[i] < 0) x[i] = 0; }
    else if (f === "relu6") { for (let i = 0; i < x.length; i++) x[i] = x[i] < 0 ? 0 : x[i] > 6 ? 6 : x[i]; }
    else if (f === "sigmoide") { for (let i = 0; i < x.length; i++) x[i] = 1 / (1 + Math.exp(-x[i])); }
    else if (f === "tanh") { for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i]); }
    else if (f === "softmax") {
      const C = x.forma[x.forma.length - 1];
      for (let o = 0; o < x.length; o += C) {
        let m = -Infinity, s = 0;
        for (let i = 0; i < C; i++) m = Math.max(m, x[o + i]);
        for (let i = 0; i < C; i++) { x[o + i] = Math.exp(x[o + i] - m); s += x[o + i]; }
        for (let i = 0; i < C; i++) x[o + i] /= s;
      }
    } else throw new Error("activación desconocida: " + f);
    return x;
  }

  function tensor(forma) { const t = new Float32Array(forma.reduce((a, b) => a * b, 1)); t.forma = forma; return t; }

  function conv(x, n, profundidad) {
    const [H, W, C] = x.forma, w = n.w, [kh, kw] = w.forma, [sh, sw] = n.paso, [rt, rb, rl, rr] = n.relleno;
    const Ho = Math.floor((H + rt + rb - kh) / sh) + 1, Wo = Math.floor((W + rl + rr - kw) / sw) + 1;
    const CO = profundidad ? C : w.forma[3];
    const y = tensor([Ho, Wo, CO]);
    const b = n.b;
    for (let oy = 0; oy < Ho; oy++) {
      for (let ox = 0; ox < Wo; ox++) {
        const o = (oy * Wo + ox) * CO;
        if (b) for (let co = 0; co < CO; co++) y[o + co] = b[co];
        for (let ky = 0; ky < kh; ky++) {
          const iy = oy * sh - rt + ky;
          if (iy < 0 || iy >= H) continue;
          for (let kx = 0; kx < kw; kx++) {
            const ix = ox * sw - rl + kx;
            if (ix < 0 || ix >= W) continue;
            const i = (iy * W + ix) * C;
            if (profundidad) {
              const wb = (ky * kw + kx) * C;
              for (let c = 0; c < C; c++) y[o + c] += x[i + c] * w[wb + c];
            } else {
              for (let ci = 0; ci < C; ci++) {
                const v = x[i + ci];
                if (v === 0) continue;
                const wb = ((ky * kw + kx) * C + ci) * CO;
                for (let co = 0; co < CO; co++) y[o + co] += v * w[wb + co];
              }
            }
          }
        }
      }
    }
    return y;
  }

  function maxpool(x, n) {
    const [H, W, C] = x.forma, [ph, pw] = n.tam, [sh, sw] = n.paso, [rt, rb, rl, rr] = n.relleno;
    const Ho = Math.floor((H + rt + rb - ph) / sh) + 1, Wo = Math.floor((W + rl + rr - pw) / sw) + 1;
    const y = tensor([Ho, Wo, C]).fill(-Infinity);
    for (let oy = 0; oy < Ho; oy++) for (let ox = 0; ox < Wo; ox++) {
      const o = (oy * Wo + ox) * C;
      for (let ky = 0; ky < ph; ky++) {
        const iy = oy * sh - rt + ky;
        if (iy < 0 || iy >= H) continue;
        for (let kx = 0; kx < pw; kx++) {
          const ix = ox * sw - rl + kx;
          if (ix < 0 || ix >= W) continue;
          const i = (iy * W + ix) * C;
          for (let c = 0; c < C; c++) if (x[i + c] > y[o + c]) y[o + c] = x[i + c];
        }
      }
    }
    return y;
  }

  function ejecutarNodo(n, xs) {
    const x = xs[0];
    switch (n.op) {
      case "conv": return conv(x, n, false);
      case "dwconv": return conv(x, n, true);
      case "densa": {
        const [I, O] = n.w.forma, y = tensor([O]);
        for (let o = 0; o < O; o++) y[o] = n.b ? n.b[o] : 0;
        for (let i = 0; i < I; i++) { const v = x[i]; if (v === 0) continue; for (let o = 0; o < O; o++) y[o] += v * n.w[i * O + o]; }
        return y;
      }
      case "suma": { const y = tensor(x.forma); for (let i = 0; i < y.length; i++) y[i] = xs[0][i] + xs[1][i]; return y; }
      case "media": {
        const C = x.forma[x.forma.length - 1], y = tensor([C]), m = x.length / C;
        const acc = new Float64Array(C);
        for (let i = 0; i < x.length; i++) acc[i % C] += x[i];
        for (let c = 0; c < C; c++) y[c] = acc[c] / m;
        return y;
      }
      case "maxpool": return maxpool(x, n);
      case "relleno": {
        const [H, W, C] = x.forma, [t, b, l, r] = n.relleno, y = tensor([H + t + b, W + l + r, C]);
        for (let i = 0; i < H; i++) y.set(x.subarray(i * W * C, (i + 1) * W * C), ((i + t) * (W + l + r) + l) * C);
        return y;
      }
      case "afin": {
        const y = tensor(x.forma), C = x.forma[x.forma.length - 1];
        const a = n.a, c = n.c;
        for (let i = 0; i < x.length; i++) {
          const k = i % C;
          y[i] = x[i] * (typeof a === "number" ? a : a[k]) + (typeof c === "number" ? c : c[k]);
        }
        return y;
      }
      case "embedding": {
        const [V, D] = n.w.forma, L = x.length, y = tensor([L, D]);
        for (let i = 0; i < L; i++) { const id = Math.min(Math.max(Math.trunc(x[i]), 0), V - 1); y.set(n.w.subarray(id * D, (id + 1) * D), i * D); }
        return y;
      }
      case "forma": { const y = Float32Array.from(x); y.forma = n.forma; return y; }
      case "act": { const y = Float32Array.from(x); y.forma = x.forma; return y; }
      default: throw new Error("operación desconocida: " + n.op);
    }
  }

  class Red {
    constructor(d) {
      this.entrada = d.entrada;
      this.nodos = d.nodos.map((n) => {
        const m = Object.assign({}, n);
        for (const k of ["w", "b", "a", "c"]) if (m[k] && typeof m[k] === "object") m[k] = tabla(m[k]);
        return m;
      });
    }
    ejecutar(x) {
      const entrada = Float32Array.from(x);
      entrada.forma = this.entrada;
      const valores = [entrada];
      for (const n of this.nodos) {
        const y = ejecutarNodo(n, n.x.map((i) => valores[i]));
        valores.push(activar(y, n.act));
      }
      return valores[valores.length - 1];
    }
  }

  // --- Cabezas ---------------------------------------------------------------------------

  function softmax(z) {
    const m = Math.max(...z);
    const e = z.map((v) => Math.exp(v - m));
    const s = e.reduce((a, b) => a + b, 0);
    return e.map((v) => v / s);
  }

  function svm(c, x) {
    const D = c.media.length, nv = c.vectores.forma[0], n = c.n_vectores.length;
    const xs = new Float64Array(D);
    for (let d = 0; d < D; d++) xs[d] = (x[d] - c.media[d]) / c.escala[d];
    const k = new Float64Array(nv);
    for (let v = 0; v < nv; v++) {
      let s = 0;
      for (let d = 0; d < D; d++) { const t = c.vectores[v * D + d] - xs[d]; s += t * t; }
      k[v] = Math.exp(-c.gamma * s);
    }
    const inicio = [0];
    for (const m of c.n_vectores) inicio.push(inicio[inicio.length - 1] + m);
    const r = [...Array(n)].map(() => new Float64Array(n));
    let p = 0;
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      let dec = c.sesgo[p];
      for (let v = inicio[i]; v < inicio[i + 1]; v++) dec += c.coef[(j - 1) * nv + v] * k[v];
      for (let v = inicio[j]; v < inicio[j + 1]; v++) dec += c.coef[i * nv + v] * k[v];
      const f = dec * c.prob_a[p] + c.prob_b[p];
      const q = f >= 0 ? Math.exp(-f) / (1 + Math.exp(-f)) : 1 / (1 + Math.exp(f));
      r[i][j] = Math.min(Math.max(q, 1e-7), 1 - 1e-7);
      r[j][i] = 1 - r[i][j];
      p++;
    }
    // multiclass_probability de libsvm
    const Q = [...Array(n)].map(() => new Float64Array(n));
    for (let t = 0; t < n; t++) for (let j = 0; j < n; j++) if (j !== t) { Q[t][t] += r[j][t] * r[j][t]; Q[t][j] = -r[j][t] * r[t][j]; }
    const pr = new Float64Array(n).fill(1 / n), Qp = new Float64Array(n);
    for (let it = 0; it < Math.max(100, n); it++) {
      let pQp = 0;
      for (let t = 0; t < n; t++) { Qp[t] = 0; for (let j = 0; j < n; j++) Qp[t] += Q[t][j] * pr[j]; pQp += pr[t] * Qp[t]; }
      let error = 0;
      for (let t = 0; t < n; t++) error = Math.max(error, Math.abs(Qp[t] - pQp));
      if (error < 0.005 / n) break;
      for (let t = 0; t < n; t++) {
        const diff = (-Qp[t] + pQp) / Q[t][t];
        pr[t] += diff;
        pQp = (pQp + diff * (diff * Q[t][t] + 2 * Qp[t])) / (1 + diff) / (1 + diff);
        for (let j = 0; j < n; j++) { Qp[j] = (Qp[j] + diff * Q[t][j]) / (1 + diff); pr[j] /= (1 + diff); }
      }
    }
    return Array.from(pr);
  }

  // --- Números ---------------------------------------------------------------------------

  // Fila de números: array, texto («1.5,2,3»; con «;» o tabulador, coma decimal: «1,5;2;3»).
  function leerNumeros(entrada) {
    if (typeof entrada === "string") {
      let t = entrada.trim().split(/\r?\n/)[0].trim(), celdas;
      if (t.includes(";") || t.includes("\t")) celdas = t.replace(/\t/g, ";").split(";").map((c) => c.replace(",", "."));
      else celdas = t.includes(",") ? t.split(",") : t.split(/\s+/);
      entrada = celdas.map((c) => { const v = Number(c.trim()); if (c.trim() === "" || !isFinite(v)) throw new Error("no es un número: " + c); return v; });
    }
    return Float32Array.from(entrada);
  }

  // --- Modelo ----------------------------------------------------------------------------

  class Modelo {
    constructor(d) {
      if (typeof d === "string") d = JSON.parse(d);
      if (d.formato !== "entrenamodelosml" || d.version > VERSION_FORMATO) throw new Error("No es un modelo de EntrenaModelosML compatible con este motor");
      this.tipo = d.tipo;
      this.clases = d.clases.slice();
      this.rasgos = Object.assign({}, d.rasgos);
      this.red = d.red ? new Red(d.red) : null;
      const c = Object.assign({}, d.cabeza);
      if (c.tipo === "bosque") c.arboles = c.arboles.map((a) => ({ izq: tabla(a.izq), der: tabla(a.der), rasgo: tabla(a.rasgo), umbral: tabla(a.umbral), valor: tabla(a.valor) }));
      else for (const k of Object.keys(c)) if (c[k] && typeof c[k] === "object" && c[k].b64) c[k] = tabla(c[k]);
      this.cabeza = c;
      const r = this.rasgos;
      if (r.tipo === "bolsa") { r._indice = new Map(r.vocabulario.map((w, i) => [w, i])); r._idf = tabla(r.idf); }
      if (r.tipo === "secuencia") r._indice = new Map(Object.entries(r.vocabulario));
      if (r.tipo === "frases") { r._indice = new Map(r.vocabulario.map((w, i) => [w, i])); r._vectores = tabla(r.vectores); r._escalas = tabla(r.escalas); }
      if (r.tipo === "yamnet") r._mel = tabla(r.mel);
      if (r.tipo === "vector") { r._media = tabla(r.media); r._escala = tabla(r.escala); }
    }

    // Lo que necesita cada tipo de modelo: "texto", "imagen" (con el lado), "audio" o "numeros"
    // (con cuántos y sus nombres).
    get entrada() {
      if (this.tipo === "imagen") return { tipo: "imagen", lado: this.rasgos.lado, gris: this.rasgos.gris };
      if (this.tipo === "numeros") return { tipo: "numeros", dimension: this.rasgos.dimension, columnas: this.rasgos.columnas.slice() };
      return { tipo: this.tipo };
    }

    rasgosDe(entrada) {
      const r = this.rasgos;
      switch (r.tipo) {
        case "bolsa": {
          const cuenta = new Map();
          for (const t of tokenizar(entrada)) { const i = r._indice.get(t); if (i !== undefined) cuenta.set(i, (cuenta.get(i) || 0) + 1); }
          if (r._idf) for (const [i, v] of cuenta) cuenta.set(i, v * r._idf[i]);
          if (r.norma_l2 && cuenta.size) {
            let n = 0; for (const v of cuenta.values()) n += v * v;
            n = Math.sqrt(n);
            for (const [i, v] of cuenta) cuenta.set(i, v / n);
          }
          return cuenta;
        }
        case "frases": return vectorFrase(entrada, r);
        case "secuencia": {
          const ids = tokenizar(entrada).map((t) => (r._indice.has(t) ? r._indice.get(t) : r.desconocida)).slice(0, r.largo);
          while (ids.length < r.largo) ids.push(r.relleno);
          return Float32Array.from(ids);
        }
        case "imagen": {
          // Ya preparada (Float32Array lado × lado × c de 0 a 255) o ImageData.
          const pix = entrada.data ? prepararImagen(entrada, r.lado, r.gris) : entrada;
          const x = new Float32Array(pix.length);
          for (let i = 0; i < pix.length; i++) x[i] = Math.fround(pix[i] * Math.fround(r.escala)) + Math.fround(r.desplazamiento);
          return x;
        }
        case "log_mel": {
          const x = logMel(ajustarAudio(entrada), r);
          if (r.media !== undefined) for (let i = 0; i < x.length; i++) x[i] = (x[i] - r.media) / r.desviacion;
          return x;
        }
        case "mfcc": return mfcc(ajustarAudio(entrada), r);
        case "yamnet": return parchesYamnet(ajustarAudio(entrada), r, r._mel);
        case "vector": {
          const v = leerNumeros(entrada);
          if (v.length !== r.dimension) throw new Error("la fila debe tener " + r.dimension + " números");
          const x = new Float32Array(v.length);
          for (let i = 0; i < v.length; i++) x[i] = Math.fround(Math.fround(v[i] - r._media[i]) / r._escala[i]);
          return x;
        }
        default: throw new Error("rasgos desconocidos: " + r.tipo);
      }
    }

    probabilidades(entrada) {
      let x = this.rasgosDe(entrada);
      if (this.red) {
        if (this.rasgos.tipo === "yamnet") {
          const salidas = x.map((p) => this.red.ejecutar(p));
          const m = new Float32Array(salidas[0].length);
          for (const s of salidas) for (let i = 0; i < m.length; i++) m[i] += s[i] / salidas.length;
          x = m;
        } else x = this.red.ejecutar(x);
      }
      const c = this.cabeza, nc = this.clases.length;
      switch (c.tipo) {
        case "ninguna": return Array.from(x);
        case "lineal": {
          const z = Array.from(c.b);
          if (x instanceof Map) { for (const [i, v] of x) for (let k = 0; k < nc; k++) z[k] += v * c.w[i * nc + k]; }
          else for (let i = 0; i < x.length; i++) { if (x[i] === 0) continue; for (let k = 0; k < nc; k++) z[k] += x[i] * c.w[i * nc + k]; }
          return softmax(z);
        }
        case "knn": {
          const [N, D] = c.memoria.forma;
          if (c.metrica === "euclidea") {
            const d = new Float64Array(N);
            for (let j = 0; j < N; j++) { let s = 0; for (let i = 0; i < D; i++) { const e = c.memoria[j * D + i] - x[i]; s += e * e; } d[j] = Math.sqrt(s); }
            const orden = Array.from(d.keys()).sort((a, b) => d[a] - d[b] || a - b).slice(0, Math.min(c.k, N));
            const p = new Array(nc).fill(0);
            for (const j of orden) p[c.etiquetas[j]] += 1 / (d[j] + 1e-6);
            const s = p.reduce((a, b) => a + b, 0);
            return p.map((v) => v / s);
          }
          let norma = 0; for (let i = 0; i < D; i++) norma += x[i] * x[i];
          norma = Math.max(Math.sqrt(norma), 1e-9);
          const sim = new Float32Array(N);
          for (let j = 0; j < N; j++) { let s = 0; for (let i = 0; i < D; i++) s += c.memoria[j * D + i] * x[i]; sim[j] = s / norma; }
          const orden = Array.from(sim.keys()).sort((a, b) => sim[b] - sim[a] || a - b).slice(0, Math.min(c.k, N));
          const p = new Array(nc).fill(0);
          for (const j of orden) p[c.etiquetas[j]] += Math.max(sim[j], 0) + 1e-6;
          const s = p.reduce((a, b) => a + b, 0);
          return p.map((v) => v / s);
        }
        case "bosque": {
          const vistas = c.clases_vistas, parcial = new Array(vistas.length).fill(0);
          for (const a of c.arboles) {
            let i = 0;
            while (a.izq[i] >= 0) i = x[a.rasgo[i]] <= a.umbral[i] ? a.izq[i] : a.der[i];
            for (let k = 0; k < vistas.length; k++) parcial[k] += a.valor[i * vistas.length + k] / c.arboles.length;
          }
          const p = new Array(nc).fill(0);
          vistas.forEach((v, k) => { p[v] = parcial[k]; });
          return p;
        }
        case "svm": {
          const parcial = svm(c, x), p = new Array(nc).fill(0);
          c.clases_vistas.forEach((v, k) => { p[v] = parcial[k]; });
          return p;
        }
        default: throw new Error("cabeza desconocida: " + c.tipo);
      }
    }

    predecir(entrada) {
      const p = this.probabilidades(entrada);
      let mejor = 0;
      const confianzas = {};
      p.forEach((v, i) => { confianzas[this.clases[i]] = v; if (v > p[mejor]) mejor = i; });
      return { clase: this.clases[mejor], confianza: p[mejor], confianzas };
    }
  }

  return { Modelo, tokenizar, subpalabras, prepararImagen, logMel, leerNumeros, VERSION_FORMATO };
})();
if (typeof module !== "undefined" && module.exports) module.exports = EntrenaModelosML;
