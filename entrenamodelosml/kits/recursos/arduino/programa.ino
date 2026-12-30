// {{t.programa}}
// EntrenaModelosML - Arduino UNO R4 WiFi (experimental)
//
{{conexiones}}
//
{{bibliotecas}}

#include "sensores.h"
#include "medida.h"
#include "memoria.h"
#include "pantalla.h"

const int KIT_POTE = A1, KIT_PULSADOR = 2, KIT_LED = 3, KIT_ZUMBADOR = 5;
const int FILAS_POR_GRABACION = {{filas}};

int clase = 0;
int porGrabar = 0;                     // filas que faltan de esta grabación
bool pedida = false, parada = false;   // se ha pedido grabar o parar
bool saludo = true, borrado = false;   // el ordenador ha pedido los datos o borrar
const char* falta = "";                // sensor que no contesta
bool averia = false;                   // la memoria no guarda bien
char orden[24];
int largoOrden = 0;

// --- Por el cable ---------------------------------------------------------------------------

void escribirNumero(char* donde, size_t sitio, int16_t v, int escala) {
  long a = labs((long)v);
  snprintf(donde, sitio, escala == 100 ? "%s%ld.%02ld" : "%s%ld.%01ld", v < 0 ? "-" : "", a / escala, a % escala);
}

void enviarValores(const int16_t* fila) {
  char n[12];
  for (int c = 0; c < N_COLUMNAS; c++) {
    if (c) Serial.print(",");
    escribirNumero(n, sizeof n, fila[c], ESCALA[c]);
    Serial.print(n);
  }
  Serial.println();
}

void enviarMarca() { Serial.print("EMML|"); Serial.print(idDatos, HEX); Serial.print("|"); }

void enviarFila(uint32_t n) {
  uint8_t k;
  int16_t fila[N_COLUMNAS];
  bool bien = leerFila(n, k, fila);
  enviarMarca(); Serial.print(n + 1); Serial.print("|");
  if (!bien) { Serial.println(); return; }        // una fila estropeada llega vacía
  Serial.print(CLASES[k]); Serial.print(",");
  enviarValores(fila);
}

void enviarFin() { enviarMarca(); Serial.print("FIN|"); Serial.println(filas); }

void enviarEstado() {
  Serial.print("EMML|H|placa=r4;clase="); Serial.print(clase);
  Serial.print(";filas="); Serial.print(filas);
  Serial.print(";caben="); Serial.print(caben());
  Serial.print(";graba="); Serial.print(porGrabar);
  Serial.print(";ajena="); Serial.print(memoriaAjena ? 1 : 0);
  Serial.print(";falta="); Serial.println(averia ? "memoria" : falta);
}

void enviarTodo() {
  Serial.print("EMML|K|");
  for (int i = 0; i < N_CLASES; i++) { if (i) Serial.print(","); Serial.print(CLASES[i]); }
  Serial.println();
  Serial.print("EMML|COL|"); Serial.println(CABECERA);
  if (memoriaLista) {
    enviarMarca(); Serial.print("0|"); Serial.println(CABECERA);
    for (uint32_t n = 0; n < filas; n++) enviarFila(n);
    enviarFin();
  }
  enviarEstado();
}

// ? : enviar todo.  Cn : clase n.  G : grabar.  P : parar.  B : borrar lo guardado.
void cumplir() {
  if (orden[0] == '?') saludo = true;
  if (orden[0] == 'C' && atoi(orden + 1) < N_CLASES && !porGrabar) clase = max(0, atoi(orden + 1));
  if (orden[0] == 'G' && !porGrabar) pedida = true;
  if (orden[0] == 'P' && porGrabar) parada = true;
  if (orden[0] == 'B' && !porGrabar) borrado = true;
}

void atenderCable() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') { orden[largoOrden] = 0; cumplir(); largoOrden = 0; }
    else if (largoOrden < (int)sizeof orden - 1 && c != '\r') orden[largoOrden++] = c;
  }
}

// --- Potenciómetro y pulsador ---------------------------------------------------------------

void atenderMandos() {
#if CON_MANDOS
  static int usado = -10000;
  static bool antes = true;            // un pulsador apretado al encender no cuenta
  int p = analogRead(KIT_POTE);
  if (abs(p - usado) > 80 && !porGrabar) {      // solo manda si se mueve: la clase también se elige en el ordenador
    usado = p;
    clase = min(p * N_CLASES / 4096, N_CLASES - 1);
  }
  bool ahora = digitalRead(KIT_PULSADOR);
  if (ahora && !antes) { if (porGrabar) parada = true; else pedida = true; }
  antes = ahora;
#endif
}

bool seguir() {
  atenderCable();
  atenderMandos();
  return !pedida && !parada;
}

// --- Grabar ---------------------------------------------------------------------------------

void pitar(int veces) {
  for (int i = 0; i < veces; i++) {
    digitalWrite(KIT_ZUMBADOR, HIGH); digitalWrite(KIT_LED, HIGH); delay(80);
    digitalWrite(KIT_ZUMBADOR, LOW); digitalWrite(KIT_LED, LOW); delay(120);
  }
}

void mostrar(const int16_t* fila) {
  char t[8][32], n[12];
  const char* lineas[8];
  int k = 0;
  snprintf(t[k++], 32, "*%s", CLASES[clase]);
  snprintf(t[k++], 32, {{t.clase}} " %d/%d  %lu/%lu", clase + 1, N_CLASES, (unsigned long)filas, (unsigned long)caben());
  if (averia) snprintf(t[k++], 32, "%s", {{t.averia}});
  else if (falta[0]) snprintf(t[k++], 32, {{t.falta}} " %s", falta);
  else if (porGrabar) snprintf(t[k++], 32, {{t.grabando}} " %d", porGrabar);
  else if (filas >= caben()) snprintf(t[k++], 32, "%s", {{t.llena}});
  else if (memoriaAjena) snprintf(t[k++], 32, "%s", {{t.ajena}});
  else snprintf(t[k++], 32, "%s", {{t.listo}});
  for (int i = 0; fila && i < N_VISTAS && k < 8; i++) {
    escribirNumero(n, sizeof n, fila[VISTAS[i]], ESCALA[VISTAS[i]]);
    snprintf(t[k++], 32, "%-13s%7s", NOMBRES_VISTAS[i], n);
  }
  for (int i = 0; i < k; i++) lineas[i] = t[i];
  escribirPantalla(lineas, k);
  dibujarMatriz(clase + 1, porGrabar, averia || falta[0]);
}

void empezarGrabacion() {
  pedida = false;
  if (falta[0] || averia || filas >= caben()) { pitar(3); return; }
  if (!memoriaLista) {
    averia = !empezarMemoria();
    if (averia) return;
    enviarMarca(); Serial.print("0|"); Serial.println(CABECERA);
  }
  porGrabar = FILAS_POR_GRABACION;
  mostrar(nullptr);
  enviarEstado();
  pitar(1);
  delay(400);                          // que no se cuelen el pitido ni el dedo en la primera fila
}

void setup() {
  Serial.begin(115200);
  pinMode(KIT_PULSADOR, INPUT);
  pinMode(KIT_LED, OUTPUT);
  pinMode(KIT_ZUMBADOR, OUTPUT);
  Wire.begin();
  Wire.setWireTimeout(10000);
  prepararPantalla();
  prepararMedida();
  abrirMemoria();
  delay(1200);                         // el sensor de temperatura necesita un segundo para arrancar
}

void loop() {
  if (saludo) { saludo = false; enviarTodo(); }
  if (borrado) { borrado = false; averia = !empezarMemoria(); enviarTodo(); }
  falta = sensorQueFalta();
  if (falta[0] && porGrabar) { porGrabar = 0; pitar(3); }
  if (pedida) empezarGrabacion();

  static int16_t fila[N_COLUMNAS];
  if (falta[0]) {
    for (int i = 0; i < 25 && seguir(); i++) delay(20);
    parada = false;
    mostrar(nullptr);
    enviarEstado();
    return;
  }
  bool entera = medir(fila, seguir);
  if (parada) { parada = false; porGrabar = 0; pitar(2); enviarFin(); }
  else if (entera && porGrabar) {
    if (!guardarFila(clase, fila)) { averia = true; porGrabar = 0; }
    enviarFila(filas - 1);
    if (porGrabar) porGrabar--;
    if (filas >= caben()) porGrabar = 0;
    if (!porGrabar) { pitar(2); enviarFin(); }
  }
  if (!entera) return;
  Serial.print("EMML|V|"); enviarValores(fila);
  enviarEstado();
  mostrar(fila);
}
