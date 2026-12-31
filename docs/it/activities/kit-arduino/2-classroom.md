# Kit Arduino 2. Com'è l'aula?

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-arduino/2-aula.md).

**Livello:** 13-16 anni · **Durata:** 2 o 3 lezioni da 50 minuti, e registrare in vari momenti della giornata · **Gruppi:** da 3 o 4 · **Sensori:** luce e suono per altezza

La scheda riconosce che cosa si sta facendo in aula e accende il led se il baccano dura troppo. Amplia la situazione 2 del kit, *Medidor de luz del aula*, che classifica la luce con delle soglie.

Leggi prima i [passi comuni](README.md#passi-comuni) e [Riconoscere i suoni](../../arduino-kit.md#riconoscere-suoni).

## Prima di cominciare

La scheda non registra il suono: salva solo quanto c'è di grave e di acuto, e con quale forza. Comunque, avvisate chi è in aula che si sta misurando e perché.

## Classi e registrazione

Lascia la scheda sempre nello stesso posto, lontano da chi parla di più e senza che prenda il sole.

| Classe | Come registrarla |
| --- | --- |
| **Vuota** | Senza nessuno. Una serie con le luci accese, una spente e una con la tapparella abbassata |
| **In silenzio** | La classe che legge o fa una verifica |
| **In gruppi** | Lavoro in gruppi, con conversazione normale |
| **Intervallo** | Entrata, uscita o cambio dell'ora, con sedie e voci alte |

Registra ogni classe in due giorni o a due ore diverse. Se «Intervallo» si registra sempre al mattino e «Vuota» al pomeriggio, il modello può imparare la luce del sole e non il rumore.

## Programma

```cpp
int seguiti = 0;                 // secondi di baccano senza pause

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguiti = clase == CLASE_INTERVALLO ? seguiti + 1 : 0;
  led(seguiti >= 10);
}
```

## Verifica

Lasciate la scheda in funzione per 20 minuti. Ogni minuto, una persona annota ciò che succede in aula e un'altra ciò che dice la scheda. In quanti coincidono?

## Modello o regola?

Provate questa regola: «se `bandas_fuerza` supera un numero, c'è baccano». Cercate il numero migliore nel grafico del lettore. Distingue i quattro casi? E «Vuota» da «In silenzio»?

## Per riflettere

- La scheda del modello può avvisare che dipende dal luogo. Funzionerebbe in un'altra aula?
- È giusto usare questa scheda per mettere una nota? Chi decide che cosa è troppo rumore?

## Per andare oltre

- Addestra un altro progetto solo con il suono e confronta le risposte giuste.
- Aggiungi la temperatura e l'umidità. Quel modulo non è stato provato su una scheda reale e cambia lentamente.
