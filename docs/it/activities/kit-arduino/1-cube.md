# Kit Arduino 1. Il cubo che si riconosce

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-arduino/1-cubo.md).

**Livello:** 12-15 anni · **Durata:** 2 o 3 lezioni da 50 minuti · **Gruppi:** da 2 o 3 · **Sensori:** accelerometro

Un cubo che sa quale faccia ha in alto e suona tante volte quanto il suo numero. Si accorge anche se lo agitano. Continua la situazione 6 del kit, *El cubo inteligente*: va bene lo stesso cubo stampato, o una scatola di cartone.

Leggi prima i [passi comuni](README.md#passi-comuni).

## Classi e registrazione

Numera le facce da 1 a 6 e attacca l'accelerometro all'interno, senza che si muova. La scheda può stare fuori, con il cavo lungo.

| Classe | Come registrarla |
| --- | --- |
| **Faccia 1** | Con l'1 in alto. Una serie sul tavolo, una in mano e una un po' inclinato |
| **Faccia 2** | Uguale, con il 2 in alto |
| **Faccia 3** | Uguale, con il 3 in alto |
| **Faccia 4** | Uguale, con il 4 in alto |
| **Faccia 5** | Uguale, con il 5 in alto |
| **Faccia 6** | Uguale, con il 6 in alto |
| **Agitare** | Agitarlo senza fermarsi per tutti i 10 secondi, in tutte le direzioni |

Con il cubo fermo sul tavolo molte righe sono uguali e si scartano. Per questo servono le serie in mano. Nella memoria della scheda stanno 272 righe.

Crea le classi in quest'ordine: così il numero della matrice è quello della faccia.

## Programma

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_AGITARE);
  if (clase >= CLASE_FACCIA_1 && clase <= CLASE_FACCIA_6) pitar(clase - CLASE_FACCIA_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Verifica

Scrivi un elenco disordinato con 3 volte ogni faccia e 3 volte «agitare». Una persona lo legge, un'altra posiziona il cubo e un'altra annota ciò che risponde. Ripeti con qualcuno che non ha registrato.

## Modello o regola?

Una faccia si riconosce con una regola: l'asse rivolto verso l'alto segna circa 9,8 m/s². Scrivete su carta le sei regole e confrontatele con le domande dell'albero. Quali sono più corte? Ora provateci con «Agitare».

## Per riflettere

- Che cosa risponde il cubo appoggiato su uno spigolo? L'avevate registrato?
- Se giri l'accelerometro dentro il cubo, funziona ancora? Perché?

## Per andare oltre

- Aggiungi la classe «Colpire» e guarda con quale si confonde.
- Fanne un dado: deve suonare solo quando passa da «Agitare» a una faccia.
