// El micrófono de la micro:bit V2, para saber si lo que suena es grave o agudo.
#include "pxt.h"

using namespace pxt;

#if MICROBIT_CODAL
#define TONOS_N 128
#include "tonos.h"
#endif

namespace oidoML {
#if MICROBIT_CODAL
const unsigned ANILLO = 2048;            // 0,18 segundos
static int16_t anillo[ANILLO];
static volatile unsigned escritas;
static unsigned leidas;
static float valores[tonosML::VALORES];

// Recibe cada bloque del micrófono y solo lo copia: las cuentas se hacen al leer.
class Oido : public codal::DataSink {
    codal::DataSource &origen;
  public:
    Oido(codal::DataSource &o) : origen(o) { o.connect(*this); o.dataWanted(DATASTREAM_WANTED); }
    virtual int pullRequest() {
        ManagedBuffer b = origen.pull();
        const int16_t *p = (const int16_t *)&b[0];
        const int n = b.length() / 2;
        unsigned e = escritas;
        for (int i = 0; i < n; i++) anillo[e++ & (ANILLO - 1)] = p[i];
        escritas = e;
        return DEVICE_OK;
    }
};
static Oido *oido;
#endif

// Enciende el micrófono la primera vez y empieza un segundo nuevo.
//%
void empezar() {
#if MICROBIT_CODAL
    if (!oido) oido = new Oido(*uBit.audio.rawSplitter->createChannel());
    tonosML::empezarSegundo();
    leidas = escritas;
#else
    target_panic(PANIC_VARIANT_NOT_SUPPORTED);
#endif
}

// Hace las cuentas de lo que ha llegado. Hay que llamarla varias veces por segundo.
//%
void leer() {
#if MICROBIT_CODAL
    static int16_t trama[TONOS_N];
    if (escritas - leidas > ANILLO - 512) leidas = escritas - TONOS_N;    // no ha dado tiempo: se salta lo viejo
    while (escritas - leidas >= TONOS_N) {
        for (int i = 0; i < TONOS_N; i++) trama[i] = anillo[(leidas + i) & (ANILLO - 1)];
        tonosML::sumarTrama(trama);
        leidas += TONOS_N;
    }
#endif
}

// Las medidas del segundo, en el orden de las columnas. Se calculan al pedir la primera.
//%
int medida(int cual) {
#if MICROBIT_CODAL
    if (cual == 0) tonosML::resumirSegundo(valores);
    if (cual >= 0 && cual < tonosML::VALORES) return (int)(valores[cual] + 0.5f);
#endif
    return 0;
}
}  // namespace oidoML
