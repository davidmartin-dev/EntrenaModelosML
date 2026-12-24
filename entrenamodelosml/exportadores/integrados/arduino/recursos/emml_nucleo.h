// EntrenaModelosML: cálculos del motor para placas (Arduino UNO R4, ESP32-S3, ESP32-P4).
// Hace las mismas cuentas que motor.py, el motor de referencia de la plataforma.
// Solo usa float y no reserva memoria: los tamaños los fija modelo.h.
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

namespace emml {

// ---------------------------------------------------------------- texto

// Letra base de un carácter UTF-8 de 2 bytes (á, É, ñ, ç...); 0 si no es una de ellas.
static inline char letraBase(unsigned char a, unsigned char b) {
  if (a == 0xC3 && b >= 0x80 && b < 0xC0) {
    static const char tabla[64] = {
      'a','a','a', 0 ,'a', 0 , 0 ,'c','e','e','e','e','i','i','i','i',
       0 ,'n','o','o','o', 0 ,'o', 0 , 0 ,'u','u','u','u', 0 , 0 , 0 ,
      'a','a','a', 0 ,'a', 0 , 0 ,'c','e','e','e','e','i','i','i','i',
       0 ,'n','o','o','o', 0 ,'o', 0 , 0 ,'u','u','u','u', 0 , 0 , 0 };
    return tabla[b - 0x80];
  }
  return 0;
}

// Parte la frase en palabras como motor.py: minúsculas, sin tildes, solo letras y cifras.
// Llama a alPalabra(palabra) por cada una; con nullptr si es más larga que `largo`
// (entonces no puede estar en el vocabulario).
template <int largo, typename F>
static void tokenizar(const char* frase, F alPalabra) {
  char palabra[largo + 1];
  int n = 0;
  bool demasiado = false;
  for (const unsigned char* p = (const unsigned char*)frase;; p++) {
    char c = 0;
    if (*p >= 'A' && *p <= 'Z') c = (char)(*p - 'A' + 'a');
    else if ((*p >= 'a' && *p <= 'z') || (*p >= '0' && *p <= '9')) c = (char)*p;
    else if (*p >= 0xC0 && p[1]) { c = letraBase(p[0], p[1]); p++; }
    if (c) {
      if (n < largo) palabra[n++] = c; else demasiado = true;
      continue;
    }
    if (n || demasiado) {
      palabra[n] = 0;
      alPalabra(demasiado ? (const char*)nullptr : (const char*)palabra);
      n = 0;
      demasiado = false;
    }
    if (!*p) break;
  }
}

// Busca una palabra en una lista ordenada (texto seguido, desplazamientos). -1 si no está.
static inline int buscarPalabra(const char* palabra, const char* textos, const uint32_t* desde, int n) {
  int lo = 0, hi = n - 1;
  while (lo <= hi) {
    int mitad = (lo + hi) / 2;
    int c = strcmp(palabra, textos + desde[mitad]);
    if (c == 0) return mitad;
    if (c < 0) hi = mitad - 1; else lo = mitad + 1;
  }
  return -1;
}

// ---------------------------------------------------------------- audio

struct Complejo { float re, im; };

// FFT radix-2 in situ con la tabla de giros cos/sin de n/2 valores.
static void fft(Complejo* x, int n, const float* coseno, const float* seno) {
  for (int i = 1, j = 0; i < n; i++) {
    int bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { Complejo t = x[i]; x[i] = x[j]; x[j] = t; }
  }
  for (int largo = 2; largo <= n; largo <<= 1) {
    int paso = n / largo;
    for (int i = 0; i < n; i += largo) {
      for (int k = 0; k < largo / 2; k++) {
        float c = coseno[k * paso], s = seno[k * paso];
        Complejo a = x[i + k], b = x[i + k + largo / 2];
        Complejo t = {b.re * c - b.im * s, b.re * s + b.im * c};
        x[i + k] = {a.re + t.re, a.im + t.im};
        x[i + k + largo / 2] = {a.re - t.re, a.im - t.im};
      }
    }
  }
}

// Espectrograma log-mel (tramas x bandas) de 1 s de sonido (float entre -1 y 1).
// Banco de filtros mel en forma dispersa: para cada banda, primer coeficiente y cuántos.
struct LogMel {
  int ventana, salto, nfft, bandas, tramas;
  float eps;
  const float* hann;      // ventana
  const float* coseno;    // nfft/2
  const float* seno;      // nfft/2
  const uint16_t* inicio; // bandas
  const uint16_t* largo;  // bandas
  const float* pesos;     // suma de largo
};

static void logMel(const LogMel& m, const float* audio, float* salida, Complejo* buf) {
  for (int t = 0; t < m.tramas; t++) {
    for (int i = 0; i < m.nfft; i++) {
      float v = i < m.ventana ? audio[t * m.salto + i] * m.hann[i] : 0.0f;
      buf[i] = {v, 0.0f};
    }
    fft(buf, m.nfft, m.coseno, m.seno);
    int p = 0;
    for (int b = 0; b < m.bandas; b++) {
      float e = 0.0f;
      for (int k = 0; k < m.largo[b]; k++) {
        const Complejo& c = buf[m.inicio[b] + k];
        e += m.pesos[p + k] * (c.re * c.re + c.im * c.im);
      }
      p += m.largo[b];
      salida[t * m.bandas + b] = logf(e + m.eps);
    }
  }
}

// Resumen MFCC de motor.py: media y desviación de cada coeficiente en todo el segundo y la
// media en `segmentos` tramos (como numpy.array_split). lm: tramas x bandas. dct: coef x bandas.
static void mfcc(const float* lm, int tramas, int bandas, const float* dct, int coef, int segmentos,
                 float* c /* tramas x coef, de trabajo */, float* salida) {
  for (int t = 0; t < tramas; t++)
    for (int k = 0; k < coef; k++) {
      float s = 0.0f;
      for (int b = 0; b < bandas; b++) s += lm[t * bandas + b] * dct[k * bandas + b];
      c[t * coef + k] = s;
    }
  for (int k = 0; k < coef; k++) {
    double s = 0.0, s2 = 0.0;
    for (int t = 0; t < tramas; t++) s += c[t * coef + k];
    double media = s / tramas;
    for (int t = 0; t < tramas; t++) { double d = c[t * coef + k] - media; s2 += d * d; }
    salida[k] = (float)media;
    salida[coef + k] = (float)sqrt(s2 / tramas);
  }
  int base = tramas / segmentos, sobran = tramas % segmentos, desde = 0;
  for (int g = 0; g < segmentos; g++) {
    int n = base + (g < sobran ? 1 : 0);
    for (int k = 0; k < coef; k++) {
      double s = 0.0;
      for (int t = desde; t < desde + n; t++) s += c[t * coef + k];
      salida[(2 + g) * coef + k] = (float)(s / n);
    }
    desde += n;
  }
}

// ---------------------------------------------------------------- red neuronal (float)
// Tensores alto x ancho x canales seguidos en memoria (formato de Keras, una muestra).

enum Activacion { LINEAL = 0, RELU, RELU6, SIGMOIDE, TANH, SOFTMAX };

static void activar(float* x, int filas, int canales, Activacion f) {
  int n = filas * canales;
  switch (f) {
    case RELU: for (int i = 0; i < n; i++) x[i] = x[i] > 0 ? x[i] : 0; break;
    case RELU6: for (int i = 0; i < n; i++) x[i] = x[i] < 0 ? 0 : (x[i] > 6 ? 6 : x[i]); break;
    case SIGMOIDE: for (int i = 0; i < n; i++) x[i] = 1.0f / (1.0f + expf(-x[i])); break;
    case TANH: for (int i = 0; i < n; i++) x[i] = tanhf(x[i]); break;
    case SOFTMAX:
      for (int f0 = 0; f0 < filas; f0++) {
        float* v = x + f0 * canales;
        float m = v[0], s = 0;
        for (int i = 1; i < canales; i++) if (v[i] > m) m = v[i];
        for (int i = 0; i < canales; i++) { v[i] = expf(v[i] - m); s += v[i]; }
        for (int i = 0; i < canales; i++) v[i] /= s;
      }
      break;
    default: break;
  }
}

// Convolución (normal o por canales) con relleno explícito arriba, abajo, izquierda, derecha.
// w: kh x kw x cin x cout (normal) o kh x kw x c x 1 (por canales).
static void conv(const float* x, int H, int W, int C, const float* w, const float* b, int kh, int kw,
                 int cout, int sh, int sw, int pt, int pl, bool porCanales, float* y, int Ho, int Wo) {
  for (int i = 0; i < Ho; i++)
    for (int j = 0; j < Wo; j++) {
      float* o = y + (i * Wo + j) * cout;
      for (int k = 0; k < cout; k++) o[k] = b ? b[k] : 0.0f;
      for (int a = 0; a < kh; a++) {
        int fi = i * sh + a - pt;
        if (fi < 0 || fi >= H) continue;
        for (int c = 0; c < kw; c++) {
          int fj = j * sw + c - pl;
          if (fj < 0 || fj >= W) continue;
          const float* p = x + (fi * W + fj) * C;
          if (porCanales) {
            const float* q = w + (a * kw + c) * C;
            for (int k = 0; k < C; k++) o[k] += p[k] * q[k];
          } else {
            const float* q = w + (a * kw + c) * C * cout;
            for (int e = 0; e < C; e++) {
              float v = p[e];
              const float* qe = q + e * cout;
              for (int k = 0; k < cout; k++) o[k] += v * qe[k];
            }
          }
        }
      }
    }
}

static void maxpool(const float* x, int H, int W, int C, int ph, int pw, int sh, int sw, int pt, int pl,
                    float* y, int Ho, int Wo) {
  for (int i = 0; i < Ho; i++)
    for (int j = 0; j < Wo; j++)
      for (int k = 0; k < C; k++) {
        float m = -INFINITY;
        for (int a = 0; a < ph; a++) {
          int fi = i * sh + a - pt;
          if (fi < 0 || fi >= H) continue;
          for (int c = 0; c < pw; c++) {
            int fj = j * sw + c - pl;
            if (fj < 0 || fj >= W) continue;
            float v = x[(fi * W + fj) * C + k];
            if (v > m) m = v;
          }
        }
        y[(i * Wo + j) * C + k] = m;
      }
}

static void relleno(const float* x, int H, int W, int C, int pt, int pl, float* y, int Ho, int Wo) {
  memset(y, 0, sizeof(float) * Ho * Wo * C);
  for (int i = 0; i < H; i++) memcpy(y + ((i + pt) * Wo + pl) * C, x + i * W * C, sizeof(float) * W * C);
}

// y[f, :] = x[f, :] @ w + b, w: entrada x salida.
static void densa(const float* x, int filas, int cin, const float* w, const float* b, int cout, float* y) {
  for (int f = 0; f < filas; f++) {
    float* o = y + f * cout;
    for (int k = 0; k < cout; k++) o[k] = b ? b[k] : 0.0f;
    for (int e = 0; e < cin; e++) {
      float v = x[f * cin + e];
      if (v == 0.0f) continue;
      const float* q = w + e * cout;
      for (int k = 0; k < cout; k++) o[k] += v * q[k];
    }
  }
}

static void media(const float* x, int filas, int canales, float* y) {
  for (int k = 0; k < canales; k++) {
    float s = 0;
    for (int f = 0; f < filas; f++) s += x[f * canales + k];
    y[k] = s / filas;
  }
}

static void suma(const float* a, const float* b, int n, float* y) { for (int i = 0; i < n; i++) y[i] = a[i] + b[i]; }

static void afin(const float* x, int filas, int canales, const float* a, const float* c, float* y) {
  for (int f = 0; f < filas; f++)
    for (int k = 0; k < canales; k++) y[f * canales + k] = x[f * canales + k] * a[k] + c[k];
}

static void embedding(const float* ids, int n, const float* w, int filas, int dim, float* y) {
  for (int i = 0; i < n; i++) {
    int f = (int)ids[i];
    if (f < 0) f = 0;
    if (f >= filas) f = filas - 1;
    memcpy(y + i * dim, w + f * dim, sizeof(float) * dim);
  }
}

// ---------------------------------------------------------------- cabezas

static void softmax(float* z, int n) { activar(z, 1, n, SOFTMAX); }

// Árbol de decisión de sklearn: nodos con hijos izq/der (-1 en las hojas), rasgo y umbral.
static const float* arbol(const int16_t* izq, const int16_t* der, const int16_t* rasgo, const float* umbral,
                          const float* valor, int columnas, const float* x) {
  int i = 0;
  while (izq[i] >= 0) i = x[rasgo[i]] <= umbral[i] ? izq[i] : der[i];
  return valor + i * columnas;
}

// multiclass_probability de libsvm (Wu, Lin y Weng, 2004). r: k x k. Q, Qp: de trabajo.
static void acoplar(const double* r, int k, double* p, double* Q, double* Qp) {
  for (int t = 0; t < k; t++) {
    p[t] = 1.0 / k;
    Q[t * k + t] = 0;
    for (int j = 0; j < t; j++) { Q[t * k + t] += r[j * k + t] * r[j * k + t]; Q[t * k + j] = Q[j * k + t]; }
    for (int j = t + 1; j < k; j++) { Q[t * k + t] += r[j * k + t] * r[j * k + t]; Q[t * k + j] = -r[j * k + t] * r[t * k + j]; }
  }
  int iteraciones = k > 100 ? k : 100;
  for (int it = 0; it < iteraciones; it++) {
    double pQp = 0;
    for (int t = 0; t < k; t++) {
      Qp[t] = 0;
      for (int j = 0; j < k; j++) Qp[t] += Q[t * k + j] * p[j];
      pQp += p[t] * Qp[t];
    }
    double error = 0;
    for (int t = 0; t < k; t++) { double e = fabs(Qp[t] - pQp); if (e > error) error = e; }
    if (error < 0.005 / k) break;
    for (int t = 0; t < k; t++) {
      double diff = (-Qp[t] + pQp) / Q[t * k + t];
      p[t] += diff;
      pQp = (pQp + diff * (diff * Q[t * k + t] + 2 * Qp[t])) / (1 + diff) / (1 + diff);
      for (int j = 0; j < k; j++) { Qp[j] = (Qp[j] + diff * Q[t * k + j]) / (1 + diff); p[j] /= (1 + diff); }
    }
  }
}

}  // namespace emml
