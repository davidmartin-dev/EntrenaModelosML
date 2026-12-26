// El micrófono de la micro:bit V2 y la tarea que escucha
#include "pxt.h"
#include "palabras.h"
#include "palabrastablas.h"
#include "palabrasred.h"

using namespace pxt;

namespace palabrasML {
#if MICROBIT_CODAL
static int16_t anillo[PAL_ANILLO];
static volatile unsigned escritas;
static unsigned leidas;
static int umbral_ = 70, prob[PAL_K], usTrama, usRed, perdidas;
static volatile int veces[PAL_K];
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
    int n = 0, seguidas[PAL_K] = {0};
    float p[PAL_K];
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
        evaluar(p);
        usRed = (int)(system_timer_current_time_us() - t);
        const uint32_t ahora = (uint32_t)system_timer_current_time();
        int oida = -1;  // si pasan el corte dos palabras a la vez, la más segura
        for (int k = 0; k < PAL_K; k++) {
            prob[k] = (int)(p[k] * 100);
            seguidas[k] = prob[k] >= umbral_ ? seguidas[k] + 1 : 0;
            if (seguidas[k] >= PAL_SEGUIDAS && (oida < 0 || p[k] > p[oida])) oida = k;
        }
        if (oida >= 0 && ahora >= callada) { veces[oida]++; callada = ahora + 1000; }
        schedule();
    }
}
#endif

//%
void ponerUmbral(int umbral) {
#if MICROBIT_CODAL
    umbral_ = umbral;
#endif
}

//%
void iniciar() {
#if MICROBIT_CODAL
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
int oidas(int palabra) {
#if MICROBIT_CODAL
    target_disable_irq();
    int v = veces[palabra]; veces[palabra] = 0;
    target_enable_irq();
    return v;
#else
    return 0;
#endif
}

// Seguridad de la última respuesta, de 0 a 100
//%
int seguridad(int palabra) {
#if MICROBIT_CODAL
    return prob[palabra];
#else
    return 0;
#endif
}

// 1: µs por trama; 2: µs de la red; 3: cortes; 5: muestras recibidas
//%
int medida(int cual) {
#if MICROBIT_CODAL
    if (cual == 1) return usTrama;
    if (cual == 2) return usRed;
    if (cual == 3) return perdidas;
    if (cual == 5) return (int)escritas;
#endif
    return 0;
}
}  // namespace palabrasML
