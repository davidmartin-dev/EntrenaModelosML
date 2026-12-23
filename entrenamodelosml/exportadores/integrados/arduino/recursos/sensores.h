// {{sensores.titulo}}
//
// {{sensores.explicacion}}
// {{sensores.orden}}
{{=columnas}}
//
// {{sensores.ejemplo}}
#pragma once

static const unsigned long PAUSA_SENSORES_MS = 500;   // {{sensores.pausa}}

// {{sensores.ejemplo_acelerometro}}
//
// #include <Adafruit_MPU6050.h>
// static Adafruit_MPU6050 mpu;

bool iniciarSensores() {
  // return mpu.begin();
  return true;
}

// {{sensores.leer}}
bool leerSensores(float* valores) {
  // const int N = 20;                               // {{sensores.muestras}}
  // float suma[3] = {0, 0, 0};
  // for (int i = 0; i < N; i++) {
  //   sensors_event_t a, g, t;
  //   mpu.getEvent(&a, &g, &t);
  //   suma[0] += a.acceleration.x;
  //   suma[1] += a.acceleration.y;
  //   suma[2] += a.acceleration.z;
  //   delay(1000 / N);
  // }
  // valores[0] = suma[0] / N;
  // valores[1] = suma[1] / N;
  // valores[2] = suma[2] / N;
  // return true;
  (void)valores;
  return false;   // {{sensores.sin_hacer}}
}
