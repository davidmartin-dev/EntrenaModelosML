// EntrenaModelosML: usar el modelo en la placa.
//
//   emml::iniciar()                         prepara el modelo (false si no hay memoria)
//   emml::clasificarTexto(frase, prob)      texto en UTF-8
//   emml::clasificarImagen(pixeles, prob)   EMML_LADO x EMML_LADO píxeles (RGB o gris) de 0 a 255
//   emml::clasificarAudio(muestras, prob)   1 s de sonido: 16000 muestras de 16 bits
//   emml::clasificarNumeros(valores, prob)  EMML_RASGOS números (columnas en EMML_COLUMNAS)
//   emml::leerNumeros(linea, valores)       texto «1.5, 2, 3» (o «1,5; 2; 3») -> números
//
// Todas rellenan prob[EMML_CLASES] (de 0 a 1) y devuelven el número de la clase más probable;
// su nombre es EMML_NOMBRES[n]. El modelo y sus datos están en modelo.h.
// Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
#pragma once
#include "modelo.h"

#if EMML_TFLITE
#include "emml_tflite.h"
#endif

namespace emml {

static const char* ultimoError = "";
inline const char* error() { return ultimoError; }

static int mejorClase(const float* prob) {
  int mejor = 0;
  for (int c = 1; c < EMML_CLASES; c++) if (prob[c] > prob[mejor]) mejor = c;
  return mejor;
}

inline bool iniciar() {
#if EMML_TFLITE
  if (!tfl::iniciar(&ultimoError)) return false;
#endif
  return true;
}

// ------------------------------------------------ modelo a medida (modelo.h lo escribe entero)
#if !EMML_TFLITE && !EMML_RASGOS_BOLSA && EMML_A_MEDIDA
static int calcular(const float* rasgos, float* prob) {
  modeloAMedida(rasgos, prob);
  return mejorClase(prob);
}
#endif

// ------------------------------------------------ cabeza (después de la red o de los rasgos)
#if !EMML_TFLITE && !EMML_RASGOS_BOLSA && !EMML_A_MEDIDA
static void cabeza(const float* x, float* prob) {
#if EMML_CABEZA_NINGUNA
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = x[c];
#elif EMML_CABEZA_LINEAL
  densa(x, 1, EMML_LIN_ENTRADA, EMML_LIN_W, EMML_LIN_B, EMML_CLASES, prob);
  softmax(prob, EMML_CLASES);
#elif EMML_CABEZA_BOSQUE
  static float parcial[EMML_BOS_COLUMNAS];
  for (int c = 0; c < EMML_BOS_COLUMNAS; c++) parcial[c] = 0;
  for (int a = 0; a < EMML_BOS_ARBOLES; a++) {
    int d = EMML_BOS_DESDE[a];
    const float* v = arbol(EMML_BOS_IZQ + d, EMML_BOS_DER + d, EMML_BOS_RASGO + d, EMML_BOS_UMBRAL + d,
                           EMML_BOS_VALOR + (size_t)d * EMML_BOS_COLUMNAS, EMML_BOS_COLUMNAS, x);
    for (int c = 0; c < EMML_BOS_COLUMNAS; c++) parcial[c] += v[c];
  }
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = 0;
  for (int c = 0; c < EMML_BOS_COLUMNAS; c++) prob[EMML_VISTAS[c]] = parcial[c] / EMML_BOS_ARBOLES;
#elif EMML_CABEZA_KNN
  // Los k ejemplos más cercanos (distancia euclídea); vota cada uno con peso 1 / (distancia + 1e-6).
  static double dk[EMML_KNN_K];
  static int jk[EMML_KNN_K];
  int nk = 0;
  for (int j = 0; j < EMML_KNN_N; j++) {
    const float* m = EMML_KNN_MEMORIA + (size_t)j * EMML_RASGOS;
    double s = 0;
    for (int i = 0; i < EMML_RASGOS; i++) { double e = (double)m[i] - (double)x[i]; s += e * e; }
    double d = sqrt(s);
    if (nk == EMML_KNN_K && d >= dk[nk - 1]) continue;
    int p = nk < EMML_KNN_K ? nk++ : nk - 1;
    while (p > 0 && dk[p - 1] > d) { dk[p] = dk[p - 1]; jk[p] = jk[p - 1]; p--; }
    dk[p] = d;
    jk[p] = j;
  }
  double pk[EMML_CLASES] = {0}, total = 0;
  for (int k = 0; k < nk; k++) { double v = 1.0 / (dk[k] + 1e-6); pk[EMML_KNN_ETIQUETAS[jk[k]]] += v; total += v; }
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = (float)(pk[c] / total);
#elif EMML_CABEZA_SVM
  const int n = EMML_SVM_COLUMNAS;
  static double z[EMML_RASGOS];
  static float k[EMML_SVM_VECTORES];
  static double r[n * n], p[n], Q[n * n], Qp[n];
  for (int i = 0; i < EMML_RASGOS; i++) z[i] = ((double)x[i] - EMML_SVM_MEDIA[i]) / EMML_SVM_ESCALA[i];
  for (int v = 0; v < EMML_SVM_VECTORES; v++) {
    const float* s = EMML_SVM_SV + (size_t)v * EMML_RASGOS;
    double d = 0;
    for (int i = 0; i < EMML_RASGOS; i++) { double e = (double)s[i] - z[i]; d += e * e; }
    k[v] = (float)exp(-EMML_SVM_GAMMA * d);
  }
  int par = 0;
  for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++) {
      double dec = EMML_SVM_SESGO[par];
      for (int v = EMML_SVM_DESDE[i]; v < EMML_SVM_DESDE[i + 1]; v++)
        dec += (double)EMML_SVM_COEF[(size_t)(j - 1) * EMML_SVM_VECTORES + v] * k[v];
      for (int v = EMML_SVM_DESDE[j]; v < EMML_SVM_DESDE[j + 1]; v++)
        dec += (double)EMML_SVM_COEF[(size_t)i * EMML_SVM_VECTORES + v] * k[v];
      double f = dec * EMML_SVM_PROB_A[par] + EMML_SVM_PROB_B[par];
      double q = f >= 0 ? exp(-f) / (1 + exp(-f)) : 1 / (1 + exp(f));
      q = q < 1e-7 ? 1e-7 : (q > 1 - 1e-7 ? 1 - 1e-7 : q);
      r[i * n + j] = q;
      r[j * n + i] = 1 - q;
      par++;
    }
  acoplar(r, n, p, Q, Qp);
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = 0;
  for (int c = 0; c < n; c++) prob[EMML_VISTAS[c]] = (float)p[c];
#endif
}

static int calcular(const float* rasgos, float* prob) {
#if EMML_RED
  static float salida[EMML_RED_SALIDA];
  red(rasgos, salida);
  cabeza(salida, prob);
#else
  cabeza(rasgos, prob);
#endif
  return mejorClase(prob);
}
#endif

#if EMML_TFLITE
static int calcular(const float* rasgos, float* prob) {
  if (!tfl::ejecutar(rasgos, EMML_RASGOS, prob, EMML_CLASES)) {
    for (int c = 0; c < EMML_CLASES; c++) prob[c] = 0;
    return 0;
  }
  return mejorClase(prob);
}
#endif

// ------------------------------------------------ texto
#if EMML_RASGOS_BOLSA
inline int clasificarTexto(const char* frase, float* prob) {
  static int indice[EMML_MAX_PALABRAS];
  static float valor[EMML_MAX_PALABRAS];
  int n = 0;
  tokenizar<EMML_LARGO_PALABRA>(frase, [&](const char* palabra) {
    if (!palabra) return;
    int i = buscarPalabra(palabra, EMML_PALABRAS, EMML_DESDE, EMML_VOCABULARIO);
    if (i < 0) return;
    i = EMML_INDICE[i];
    for (int k = 0; k < n; k++) if (indice[k] == i) { valor[k] += 1; return; }
    if (n < EMML_MAX_PALABRAS) { indice[n] = i; valor[n++] = 1; }
  });
#if EMML_IDF
  for (int k = 0; k < n; k++) valor[k] *= EMML_IDF_VALORES[indice[k]];
#endif
#if EMML_NORMA_L2
  float s = 0;
  for (int k = 0; k < n; k++) s += valor[k] * valor[k];
  if (s > 0) { s = sqrtf(s); for (int k = 0; k < n; k++) valor[k] /= s; }
#endif
  for (int c = 0; c < EMML_CLASES; c++) prob[c] = EMML_LIN_B[c];
  for (int k = 0; k < n; k++) {
    const float* w = EMML_LIN_W + (size_t)indice[k] * EMML_CLASES;
    for (int c = 0; c < EMML_CLASES; c++) prob[c] += valor[k] * w[c];
  }
  softmax(prob, EMML_CLASES);
  return mejorClase(prob);
}
#endif

#if EMML_RASGOS_SECUENCIA
inline int clasificarTexto(const char* frase, float* prob) {
  static float ids[EMML_LARGO];
  int n = 0;
  tokenizar<EMML_LARGO_PALABRA>(frase, [&](const char* palabra) {
    if (n >= EMML_LARGO) return;
    int i = palabra ? buscarPalabra(palabra, EMML_PALABRAS, EMML_DESDE, EMML_VOCABULARIO) : -1;
    ids[n++] = (float)(i < 0 ? EMML_DESCONOCIDA : EMML_INDICE[i]);
  });
  while (n < EMML_LARGO) ids[n++] = (float)EMML_RELLENO;
  return calcular(ids, prob);
}
#endif

// ------------------------------------------------ imagen
#if EMML_RASGOS_IMAGEN
inline int clasificarImagen(const uint8_t* pixeles, float* prob) {
  static float x[EMML_RASGOS];
  for (int i = 0; i < EMML_RASGOS; i++) x[i] = pixeles[i] * EMML_ESCALA + EMML_DESPLAZAMIENTO;
  return calcular(x, prob);
}
#endif

// ------------------------------------------------ números
#if EMML_RASGOS_VECTOR
// Lee una fila de números como la plataforma: separados por comas, espacios o tabuladores;
// con punto y coma (o tabuladores), la coma es decimal. Devuelve cuántos ha leído (-1 si algo
// no es un número o hay más de EMML_RASGOS).
inline int leerNumeros(const char* linea, float* valores) {
  char celda[48];
  bool coma_decimal = strchr(linea, ';') || strchr(linea, '\t');
  bool por_comas = !coma_decimal && strchr(linea, ',');
  int n = 0;
  const char* p = linea;
  while (true) {
    while (*p == ' ' || (!por_comas && !coma_decimal && *p == '\t')) p++;
    if (!*p) break;
    int largo = 0;
    while (*p && !(coma_decimal ? (*p == ';' || *p == '\t') : por_comas ? *p == ',' : (*p == ' ' || *p == '\t'))) {
      if (largo < (int)sizeof(celda) - 1) celda[largo++] = (coma_decimal && *p == ',') ? '.' : *p;
      p++;
    }
    while (largo && celda[largo - 1] == ' ') largo--;
    celda[largo] = 0;
    char* fin;
    double v = strtod(celda, &fin);
    if (!largo || *fin || !isfinite(v) || n >= EMML_RASGOS) return -1;
    valores[n++] = (float)v;
    if (*p) p++;
    else break;
  }
  return n;
}

inline int clasificarNumeros(const float* valores, float* prob) {
  static float x[EMML_RASGOS];
  for (int i = 0; i < EMML_RASGOS; i++) x[i] = (valores[i] - EMML_VEC_MEDIA[i]) / EMML_VEC_ESCALA[i];
  return calcular(x, prob);
}
#endif

// ------------------------------------------------ audio
#if EMML_RASGOS_LOGMEL || EMML_RASGOS_MFCC
static const LogMel MEL = {EMML_MEL_VENTANA, EMML_MEL_SALTO, EMML_MEL_FFT, EMML_MEL_BANDAS, EMML_MEL_TRAMAS,
                           EMML_MEL_EPS, EMML_MEL_HANN, EMML_MEL_COS, EMML_MEL_SIN, EMML_MEL_INICIO,
                           EMML_MEL_LARGO, EMML_MEL_PESOS};

inline int clasificarAudio(const int16_t* muestras, float* prob) {
  static float audio[16000];
  static Complejo buf[EMML_MEL_FFT];
  static float lm[EMML_MEL_TRAMAS * EMML_MEL_BANDAS];
  for (int i = 0; i < 16000; i++) audio[i] = muestras[i] / 32768.0f;
  logMel(MEL, audio, lm, buf);
#if EMML_RASGOS_LOGMEL
#if EMML_MEL_NORMALIZAR
  for (int i = 0; i < EMML_MEL_TRAMAS * EMML_MEL_BANDAS; i++) lm[i] = (lm[i] - EMML_MEL_MEDIA) / EMML_MEL_DESVIACION;
#endif
  return calcular(lm, prob);
#else
  static float c[EMML_MEL_TRAMAS * EMML_MFCC_COEF];
  static float x[EMML_RASGOS];
  mfcc(lm, EMML_MEL_TRAMAS, EMML_MEL_BANDAS, EMML_MFCC_DCT, EMML_MFCC_COEF, EMML_MFCC_SEGMENTOS, c, x);
  return calcular(x, prob);
#endif
}
#endif

}  // namespace emml
