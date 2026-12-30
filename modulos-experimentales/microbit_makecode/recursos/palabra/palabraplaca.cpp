// El micrófono de la micro:bit V2 y la tarea que escucha
#include "pxt.h"
#include "palabra.h"
#include "palabradatos.h"

using namespace pxt;

namespace palabraML {
#if MICROBIT_CODAL
static int16_t anillo[PAL_ANILLO];
static volatile unsigned escritas;
static unsigned leidas;
static int umbral_ = 70, prob, maxima, usTrama, usRed, perdidas;
static volatile int veces;
static bool activa;

// Recibe cada bloque del micrófono y solo lo copia: las cuentas van en la tarea
class Oido : public codal::DataSink {
    codal::DataSource &origen;
  public:
    Oido(codal::DataSource &o) : origen(o) { o.connect(*this); o.dataWanted(DATASTREAM_WANTED); }
    virtual int pullRequest() {
        ManagedBuffer b = origen.pull();
        const int16_t *p = (const int16_t *)&b[0];
        const int n = b.length() / 2;
        unsigned e = escritas;
        for (int i = 0; i < n; i++) anillo[e++ & (PAL_ANILLO - 1)] = p[i];
        escritas = e;
        return DEVICE_OK;
    }
};

void ceder() { schedule(); }

static void tarea() {
    int n = 0, seguidas = 0;
    uint32_t callada = 0;
    while (true) {
        if (escritas - leidas < PAL_N) { fiber_sleep(4); continue; }
        if (escritas - leidas > PAL_ANILLO - PAL_H) {  // no ha dado tiempo: se empieza de nuevo
            perdidas++; leidas = escritas; reiniciar(); continue;
        }
        uint64_t t = system_timer_current_time_us();
        trama(anillo, leidas);
        leidas += PAL_H;
        usTrama = (int)(system_timer_current_time_us() - t);
        if (++n % 4 || !lista()) { if (n % 4 == 0) schedule(); continue; }
        t = system_timer_current_time_us();
        prob = (int)(evaluar() * 100);
        usRed = (int)(system_timer_current_time_us() - t);
        if (prob > maxima) maxima = prob;
        const uint32_t ahora = (uint32_t)system_timer_current_time();
        seguidas = prob >= umbral_ ? seguidas + 1 : 0;
        if (seguidas >= PAL_SEGUIDAS && ahora >= callada) { veces++; callada = ahora + 1000; }
        schedule();
    }
}
#endif

//%
void iniciar(int umbral) {
#if MICROBIT_CODAL
    umbral_ = umbral;
    if (activa) return;
    activa = true;
    new Oido(*uBit.audio.rawSplitter->createChannel());
    create_fiber(tarea);
#else
    target_panic(PANIC_VARIANT_NOT_SUPPORTED);
#endif
}

// Veces que se ha oído la palabra desde la última pregunta
//%
int oidas() {
#if MICROBIT_CODAL
    target_disable_irq();
    int v = veces; veces = 0;
    target_enable_irq();
    return v;
#else
    return 0;
#endif
}

// 0: seguridad máxima desde la última pregunta; 1: µs por trama; 2: µs de la red; 3: cortes; 4: fuerza del sonido; 5: muestras recibidas
//%
int medida(int cual) {
#if MICROBIT_CODAL
    if (cual == 0) { int m = maxima; maxima = 0; return m; }
    if (cual == 1) return usTrama;
    if (cual == 2) return usRed;
    if (cual == 3) return perdidas;
    if (cual == 5) return (int)escritas;
    if (cual == 4) { int a = 32767, b = -32768; for (int i = 0; i < PAL_ANILLO; i++) { if (anillo[i] < a) a = anillo[i]; if (anillo[i] > b) b = anillo[i]; } return b - a; }
#endif
    return 0;
}
}  // namespace palabraML
