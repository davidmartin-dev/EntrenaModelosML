// Escucha de varias palabras: rasgos del sonido y red pequeña (ADR 0022 y 0023). Aquí no hay nada de la placa, para
// poder probarlo en un ordenador (tests/test_microbit_palabras.py).
#include "palabras.h"
#include "palabrastablas.h"
#include "palabrasred.h"
#include <math.h>
#include <string.h>

#if !defined(__arm__) || defined(__ARM_FP)  // MakeCode compila también para la V1, donde esto no cabe

#if PAL_C % 4 || PAL_T % 8
#error "Las cuentas van de cuatro en cuatro"
#endif

namespace palabrasML {

static float log_[PAL_T][PAL_B];  // últimas T filas de bandas (anillo)
static int fila, filas;
static float re_[PAL_N / 2], im_[PAL_N / 2];
static float a_[PAL_C][PAL_T / 2], b_[PAL_C][PAL_T / 2];

static void fft256(float *re, float *im) {
    const int n = PAL_N / 2;
    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) {
            float t = re[i]; re[i] = re[j]; re[j] = t;
            t = im[i]; im[i] = im[j]; im[j] = t;
        }
    }
    for (int l = 2; l <= n; l <<= 1) {
        const int h = l >> 1, paso = PAL_N / l;
        for (int k = 0; k < h; k++) {
            const float c = COSENO[k * paso], s = -SENO[k * paso];
            for (int i = k; i < n; i += l) {
                const int j = i + h;
                const float tr = re[j] * c - im[j] * s, ti = re[j] * s + im[j] * c;
                re[j] = re[i] - tr; im[j] = im[i] - ti;
                re[i] += tr; im[i] += ti;
            }
        }
    }
}

void reiniciar() { fila = 0; filas = 0; }

// Una fila de bandas a partir de PAL_N muestras; «anillo» tiene PAL_ANILLO muestras y se empieza en «desde»
void trama(const int16_t *anillo, unsigned desde) {
    const int n = PAL_N / 2;
    float media = 0;
    for (int i = 0; i < PAL_N; i++) media += anillo[(desde + i) & (PAL_ANILLO - 1)];
    media /= PAL_N;
    for (int i = 0; i < n; i++) {
        const int p = 2 * i;
        // ventana de Hann: 0,5 - 0,5 cos(2 pi i / N)
        re_[i] = (anillo[(desde + p) & (PAL_ANILLO - 1)] - media) * ventana(p);
        im_[i] = (anillo[(desde + p + 1) & (PAL_ANILLO - 1)] - media) * ventana(p + 1);
    }
    fft256(re_, im_);
    // potencia de cada frecuencia de la señal real
    float *pot = re_;  // se reutiliza el sitio de dos en dos
    for (int k = 1; k <= n / 2; k++) {
        const int m = n - k;
        const float er = 0.5f * (re_[k] + re_[m]), ei = 0.5f * (im_[k] - im_[m]);
        const float or_ = 0.5f * (im_[k] + im_[m]), oi = -0.5f * (re_[k] - re_[m]);
        const float c = COSENO[k], s = -SENO[k];
        const float tr = or_ * c - oi * s, ti = or_ * s + oi * c;
        const float pk = (er + tr) * (er + tr) + (ei + ti) * (ei + ti);
        const float pm = (er - tr) * (er - tr) + (ei - ti) * (ei - ti);
        pot[k] = pk;
        if (m != k) pot[m] = pm;
    }
    float *sal = log_[fila];
    const float *w = FILTRO;
    for (int b = 0; b < PAL_B; b++) {
        float s = 1e-3f;
        for (int k = FILTRO_DESDE[b]; k < FILTRO_HASTA[b]; k++) s += pot[k] * *w++;
        sal[b] = logf(s);
    }
    fila = (fila + 1) % PAL_T;
    if (filas < PAL_T) filas++;
}

bool lista() { return filas >= PAL_T; }

// Probabilidad (0 a 1) de que cada palabra esté en el último segundo
void evaluar(float *salida) {
    const int M = PAL_T / 2;
    float tope = -1e9f, med[PAL_B];
    for (int t = 0; t < PAL_T; t++)
        for (int b = 0; b < PAL_B; b++) if (log_[t][b] > tope) tope = log_[t][b];
    tope -= PAL_SUELO;
    for (int b = 0; b < PAL_B; b++) {
        float s = 0;
        for (int t = 0; t < PAL_T; t++) s += log_[t][b] > tope ? log_[t][b] : tope;
        med[b] = s / PAL_T;
    }
    // primera capa: ventana de 5, de dos en dos
    memset(a_, 0, sizeof a_);
    for (int c = 0; c < PAL_C; c++) for (int t = 0; t < M; t++) a_[c][t] = SESGO0[c];
    float x[PAL_B];
    for (int t = 0; t < PAL_T; t++) {
        const float *l = log_[(fila + t) % PAL_T];
        for (int b = 0; b < PAL_B; b++) x[b] = ((l[b] > tope ? l[b] : tope) - med[b]) * 0.5f;
        for (int s = 0; s < M; s++) {
            const int k = t - 2 * s + 2;
            if (k < 0 || k > 4) continue;
            // de cuatro en cuatro canales, para leer menos veces la entrada
            const float *w = PESO0 + k * PAL_B;
            for (int c = 0; c < PAL_C; c += 4, w += 4 * 5 * PAL_B) {
                const float *w0 = w, *w1 = w + 5 * PAL_B, *w2 = w1 + 5 * PAL_B, *w3 = w2 + 5 * PAL_B;
                float v0 = 0, v1 = 0, v2 = 0, v3 = 0;
                for (int b = 0; b < PAL_B; b++) {
                    const float e = x[b];
                    v0 += *w0++ * e; v1 += *w1++ * e; v2 += *w2++ * e; v3 += *w3++ * e;
                }
                a_[c][s] += v0; a_[c + 1][s] += v1; a_[c + 2][s] += v2; a_[c + 3][s] += v3;
            }
        }
        if (t % 4 == 3) ceder();
    }
    for (int c = 0; c < PAL_C; c++) for (int t = 0; t < M; t++) if (a_[c][t] < 0) a_[c][t] = 0;
    // capas por canal (ventana de 7) y punto a punto, sumadas a la entrada
    for (int n = 0; n < 3; n++) {
        const float *wd = PESOD + n * PAL_C * 7, *bd = SESGOD + n * PAL_C;
        const float *wp = PESOP + n * PAL_C * PAL_C, *bp = SESGOP + n * PAL_C;
        for (int c = 0; c < PAL_C; c++, wd += 7)
            for (int t = 0; t < M; t++) {
                float v = bd[c];
                for (int k = 0; k < 7; k++) {
                    const int u = t + k - 3;
                    if (u >= 0 && u < M) v += wd[k] * a_[c][u];
                }
                b_[c][t] = v;
            }
        for (int c = 0; c < PAL_C; c++, wp += PAL_C) {
            // se puede sumar ya en «a_»: esta capa solo lee «b_»
            for (int t = 0; t < M; t += 4) {
                const float *z = &b_[0][t];
                float v0 = bp[c], v1 = v0, v2 = v0, v3 = v0;
                for (int e = 0; e < PAL_C; e++, z += M) {
                    const float w = wp[e];
                    v0 += w * z[0]; v1 += w * z[1]; v2 += w * z[2]; v3 += w * z[3];
                }
                float *y = &a_[c][t];
                if (v0 > 0) y[0] += v0;
                if (v1 > 0) y[1] += v1;
                if (v2 > 0) y[2] += v2;
                if (v3 > 0) y[3] += v3;
            }
            if (c % 8 == 7) ceder();
        }
    }
    for (int k = 0; k < PAL_K; k++) salida[k] = SESGOF[k];
    for (int c = 0; c < PAL_C; c++) {
        float s = 0, m = a_[c][0];
        for (int t = 0; t < M; t++) { s += a_[c][t]; if (a_[c][t] > m) m = a_[c][t]; }
        for (int k = 0; k < PAL_K; k++) {
            const float *w = PESOF + k * 2 * PAL_C;
            salida[k] += w[c] * s / M + w[PAL_C + c] * m;
        }
    }
    for (int k = 0; k < PAL_K; k++) salida[k] = 1.0f / (1.0f + expf(-salida[k]));
}
}  // namespace palabrasML

#endif
