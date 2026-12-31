# Kit Arduino 4. Che cosa suona?

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-arduino/4-que-suena.md).

**Livello:** 14-18 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 3 · **Sensori:** suono per altezza

Una luce che si accende e si spegne battendo le mani, e che non si confonde con il rumore della classe.

Leggi prima i [passi comuni](README.md#passi-comuni) e [Riconoscere i suoni](../../arduino-kit.md#riconoscere-suoni).

## Classi e registrazione

| Classe | Come registrarla |
| --- | --- |
| **Battito** | Battiti di mani di seguito, almeno uno al secondo. Una serie da vicino, una a due metri e una con un'altra persona |
| **Fischietto** | Soffiare senza fermarsi, con brevi pause per respirare. Va bene un flauto |
| **Voce** | Parlare normalmente. Una voce diversa in ogni serie |
| **Silenzio** | Senza parlare, con il rumore di fondo dell'aula |
| **Rumore di classe** | Spostare sedie, aprire lo zaino, camminare e varie persone che parlano lontano |

Fate a turno con gli altri gruppi per registrare: il microfono sente tutta la classe.

## Programma

```cpp
bool accesa = false;

void alEmpezar(int clase) {
  if (clase == CLASE_BATTITO) accesa = !accesa;
  if (clase == CLASE_FISCHIETTO) accesa = false;
  led(accesa);
}

void enCadaMedida(int clase, int seguridad) {
}
```

Il programma non suona: il microfono lo sentirebbe.

## Verifica

1. Fate 20 volte ogni suono, in ordine sparso, e annotate ciò che risponde la scheda. Aspettate due secondi tra l'uno e l'altro.
2. Lasciate la scheda dieci minuti con la classe che lavora. Quante volte si accende da sola?

## Modello o regola?

Un normale interruttore a battito guarda solo se il suono è forte. Che cosa gli succede quando cade un libro? Guardate nel grafico quali bande salgono con il fischietto e con la voce.

## Per riflettere

- Se togli la classe «Rumore di classe» e addestri di nuovo, che cosa risponde la scheda quando qualcuno trascina una sedia?
- La scheda non salva ciò che si dice. Come lo dimostreresti a qualcuno che non si fida?

## Per andare oltre

- Porta `SEGURIDAD` a 80. Sbaglia meno? Risponde meno?
- Sostituisci la voce con uno strumento e verifica in quale banda suona.
