# Kit Arduino 3. Sta bene la macchina?

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-arduino/3-maquina.md).

**Livello:** 15-18 anni · **Durata:** 3 lezioni da 50 minuti · **Gruppi:** da 3 · **Sensori:** accelerometro e suono per altezza

Nelle fabbriche si attaccano sensori ai motori per sapere se qualcosa va male prima che si rompano. Qui si fa lo stesso con un motore piccolo.

Leggi prima i [passi comuni](README.md#passi-comuni) e [Riconoscere i suoni](../../arduino-kit.md#riconoscere-suoni).

## Materiale e sicurezza

Un motore giocattolo da 3 a 5 V con le sue pile, un disco di cartone di circa 6 cm, plastilina e una tavoletta.

- Fissa il motore alla tavoletta e attacca l'accelerometro accanto. Il modulo del suono, a un palmo.
- **Ferma il motore prima di toccare il disco** e metti solo una pallina di plastilina grande come un pisello, ben premuta.
- Usate occhiali protettivi e non mettetevi sul piano del disco. Non fatelo con un ventilatore né con un'altra macchina vera.
- Il motore ha le sue pile: non collegarlo alla scheda.

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Ferma** | Motore spento. Una serie in silenzio, una con gente che parla e una dando colpetti sul tavolo |
| **Normale** | Disco senza plastilina. Togli e rimetti il disco tra una serie e l'altra |
| **Sbilanciata** | Plastilina sul bordo. Una serie con meno, una con di più e una a metà del raggio |

Le pile scariche cambiano la velocità. Alterna le classi invece di registrare prima tutto il normale: altrimenti il modello può imparare il consumo delle pile.

## Programma

```cpp
int seguiti = 0;                 // secondi di seguito in cui va male

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguiti = clase == CLASE_SBILANCIATA ? seguiti + 1 : 0;
  led(seguiti >= 3);
}
```

Il led aspetta tre secondi di seguito. Così un colpo sul tavolo non fa scattare l'allarme.

## Verifica

Una persona prepara il motore senza che il gruppo veda e lo copre con una scatola. Il gruppo dice com'è guardando solo la scheda. Ripetetelo 12 volte e annotate le risposte giuste.

Contate separatamente i due errori: avvisare quando va bene e tacere quando va male.

## Modello o regola?

Cercate nel grafico un limite per `eje_total_var` che separi «Normale» da «Sbilanciata». Indovina quanto il modello? Vale ancora se si sposta la tavoletta?

## Per riflettere

- Quale dei due errori è peggiore in un ascensore? E in una stampante?
- Il modello conosce un solo guasto. Che cosa dirà con il disco rotto?

## Per andare oltre

- Cambia i tre secondi in uno e in dieci. Che cosa si guadagna e che cosa si perde?
- Addestra un modello solo con il movimento e un altro solo con il suono. Quale sopporta meglio il rumore della classe?
