# Activitat 1. Un assistent que entén

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../actividades/01-asistente-texto.md), val l'original.

**Nivell:** 1r i 2n d'ESO · **Durada:** 2 sessions de 50 minuts · **Agrupament:** parelles · **Tipus de projecte:** textos

L'alumnat entrena un model que reconeix la intenció d'una frase (saludar, acomiadar-se, demanar ajuda o donar les gràcies). Després programa a TurboWarp un personatge que respon segons el que se li escriu.

## Objectius

- Entendre que un model aprèn d'exemples i que s'equivoca amb el que no ha vist.
- Distingir entrenar, provar i fer servir un model.
- Fer servir la confiança d'un model per decidir en un programa.

## Preparació

- Un projecte de textos per parella. Crea'ls tu o reparteix el codi del grup.
- Ordinadors amb navegador i accés a [TurboWarp](https://turbowarp.org) (també funciona la versió d'escriptori, sense connexió).
- Opcional: el conjunt `ejemplos/texto_asistente` (30 frases en castellà per classe), per comparar al final amb un conjunt «de fora».

Instruccions per al projecte (copiar i enganxar):

```markdown
## Repte: un assistent que entén

Crea quatre classes: **saludar**, **acomiadar_se**, **demanar_ajuda** i **donar_gracies**.

1. Escriu com a mínim **15 frases diferents** a cada classe. Inventa: formals, informals, curtes, llargues, amb faltes...
2. Entrena amb *Recompte de paraules* i prova amb frases noves a **3. Proves**.
3. Apunta tres frases en què s'equivoqui.
4. Descarrega'l per a **TurboWarp** i fes que el teu personatge respongui.
```

## Sessió 1: dades, entrenament i proves

1. **(10 min) Arrencada.** Pregunta a la classe com sabria un ordinador que «ei, què passa!» és una salutació. Recull idees: una llista de paraules? I si escric «bones»? Presenta la idea d'aprendre d'exemples.
2. **(20 min) Dades.** Cada parella entra al seu projecte, crea les quatre classes i escriu les seves frases. Insisteix en la varietat.
3. **(10 min) Entrenar.** A **2. Generar el model**, amb *Recompte de paraules (Naive Bayes)*. Triga uns segons. Obriu la fitxa: quin percentatge d'encerts surt? Quines classes confon?
4. **(10 min) Provar.** A **3. Proves**, activant «provar en escriure». Cada parella busca frases que enganyin el model i les apunta.

## Sessió 2: millorar i fer servir

1. **(10 min) Millorar.** Afegiu exemples semblants a les frases que fallaven i torneu a entrenar. Compareu el model nou amb l'anterior a **Proves** (*Comparar amb un altre model*).
2. **(25 min) TurboWarp.** A **4. Baixades → TurboWarp**, descarregueu el .zip i seguiu les **Instruccions**: obrir el projecte d'exemple (`Fitxer → Carrega des de l'ordinador`, acceptant l'extensió **sense sandbox**) o carregar l'extensió en un projecte propi (botó d'extensions → **Extensió personalitzada** → pestanya **Fitxer**). Reptes:
   - El personatge pregunta amb «pregunta i espera», reconeix la `resposta` amb `reconèixer el text [resposta]` i diu una cosa diferent segons la `classe reconeguda`.
   - Si la `confiança de [classe reconeguda]` és menor que 60, diu «No t'he entès».
3. **(15 min) Posada en comú.** Preguntes:
   - Quines frases enganyaven el model? Per què creieu que fallava?
   - Si totes les frases de «saludar» les escriu la mateixa persona, n'entendrà una altra?
   - Quina diferència hi ha entre aquest assistent i un que només busca la paraula «hola»?

## Per anar més enllà

- Afegir una classe **una_altra_cosa** amb frases que no són de cap de les quatre, perquè l'assistent sàpiga dir que no ha entès.
- Provar *Paraules importants (regressió logística)* i comparar amb el recompte de paraules.
- Intercanviar models entre parelles: funciona igual el model d'una altra parella amb les vostres frases?

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 4 classes amb 15 frases variades o més | Poques frases o molt semblants |
| Proves | Troba i explica errors del model | Només prova frases que ja hi eren |
| Millora | Afegeix exemples amb intenció i compara models | Torna a entrenar sense canviar res |
| Programa | El personatge respon i fa servir la confiança | El personatge respon sempre el mateix |
| Reflexió | Relaciona els errors amb els exemples | No explica els errors |
