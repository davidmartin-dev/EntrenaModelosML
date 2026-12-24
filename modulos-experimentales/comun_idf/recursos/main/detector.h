// {{detector.cabecera}}
#pragma once
#include "modelo.h"

struct Evento {
  enum Tipo { NADA, INICIO, FIN } tipo;
  int clase;
  float prob;        // {{detector.prob}}
  int duracionMs;    // {{detector.duracion}}
};

class Detector {
 public:
  // {{detector.nuevo}}
  Evento nuevo(const float *prob, int ms) {
    if (activa_ >= 0) {
      const float p = prob ? prob[activa_] : 0.0f;
      if (p > mejor_) mejor_ = p;
      seguidas_ = p < EMML_UMBRAL_FIN ? seguidas_ + 1 : 0;
      if (seguidas_ < EMML_CONFIRMAR_FIN) return {Evento::NADA, activa_, p, 0};
      const Evento e = {Evento::FIN, activa_, mejor_, ms - inicio_};
      activa_ = candidata_ = -1;
      seguidas_ = 0;
      return e;
    }
    int c = -1;
    if (prob) {
      c = 0;
      for (int k = 1; k < EMML_CLASES; k++) if (prob[k] > prob[c]) c = k;
      if (c == EMML_CLASE_FONDO || prob[c] < EMML_UMBRAL) c = -1;
    }
    if (c < 0 || c != candidata_) {
      candidata_ = c;
      seguidas_ = 0;
      inicio_ = ms;
    }
    if (c < 0 || ++seguidas_ < EMML_CONFIRMAR) return {Evento::NADA, c, c < 0 ? 0.0f : prob[c], 0};
    activa_ = c;
    mejor_ = prob[c];
    seguidas_ = 0;
    return {Evento::INICIO, c, prob[c], 0};
  }
  int activa() const { return activa_; }

 private:
  int activa_ = -1, candidata_ = -1, seguidas_ = 0, inicio_ = 0;
  float mejor_ = 0;
};
