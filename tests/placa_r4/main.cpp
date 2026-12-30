// Guion en los argumentos, por parejas: «1500 pote=2000», «3000 boton=1», «4000 orden=G», «9000 acel=0», «20000 fin=».
#include "Arduino.h"
#include "Wire.h"
#include <chrono>
#include <poll.h>
#include <thread>
#include <unistd.h>
Placa placa;
Cable Serial;
Hilos Wire;
static int argc_, paso_ = 1;
static char** argv_;
static const bool real = getenv("REAL");

static void hacer(const char* x) {
  int v = atoi(strchr(x, '=') + 1);
  auto es = [&](const char* c) { return !strncmp(x, c, strlen(c)); };
  if (es("fin")) exit(0);
  if (es("pote")) placa.pote = v;
  if (es("boton")) placa.boton = v;
  if (es("tono")) placa.tono = v;
  if (es("acel")) placa.acel = v;
  if (es("presion")) placa.presion = v;
  if (es("ambiente")) placa.ambiente = v;
  if (es("rota")) placa.rota = v;
  if (es("orden")) strcat(strcat(placa.pendiente, x + 6), "\n");
}

void pasar(uint32_t us) {
  placa.us += us;
  while (paso_ + 1 < argc_ && placa.us / 1000 >= strtoul(argv_[paso_], nullptr, 10)) { hacer(argv_[paso_ + 1]); paso_ += 2; }
  if (!real) return;
  using namespace std::chrono;
  static const auto inicio = steady_clock::now();
  static uint64_t visto = 0;
  if (placa.us - visto < 5000) return;
  visto = placa.us;
  std::this_thread::sleep_until(inicio + microseconds(placa.us));
  pollfd p{0, POLLIN, 0};
  while (poll(&p, 1, 0) > 0) {
    char c;
    if (::read(0, &c, 1) <= 0) exit(0);
    size_t n = strlen(placa.pendiente);
    if (n < sizeof placa.pendiente - 1) { placa.pendiente[n] = c; placa.pendiente[n + 1] = 0; }
  }
}

#include PROGRAMA

int main(int argc, char** argv) {
  argc_ = argc;
  argv_ = argv;
  setup();
  for (;;) loop();
}
