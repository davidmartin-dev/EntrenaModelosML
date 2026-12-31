# Activitats amb el kit de micro:bit V2 (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/README.md), val l'original.

Cinc activitats per al kit escolar. La placa mesura amb els mòduls del kit i amb els seus propis sensors, la plataforma entrena el model i la placa mou les sortides del kit sola, sense ordinador ni internet.

| Activitat | Sensors | Classes | Nivell | Sessions | Situació del kit |
| --- | --- | --- | --- | --- | --- |
| [1. El test que avisa](1-plant-pot.md) | Humitat de terra i llum LDR | Bé, Necessita aigua, Massa sol | 1r-3r ESO | 2-3 | 6, La maceta inteligente |
| [2. La caixa que nota qui la toca](2-box.md) | Acceleròmetre, vibració i llum LDR | En repòs, La mouen, La colpegen, Oberta | 1r-3r ESO | 2-3 | 5, Alarma para una caja secreta |
| [3. Aparcar millor](3-parking.md) | Ultrasons | Quiet, S'acosta a poc a poc, S'acosta de pressa, S'allunya | 2n-4t ESO | 2 | 9, Aparcar con el oído |
| [4. Gestos amb el joystick](4-joystick.md) | Joystick | Quiet, Cercle, Ziga-zaga, Sacsejada | 1r-4t ESO | 2 | 10, Atrapa la moneda |
| [5. Sons de l'aula](5-sounds.md) | Micròfon de la placa, per tons | Palmada, Xiulet, Veu, Silenci, Soroll de classe | 3r d'ESO a Batxillerat | 2-3 | Nova |

Comença per la 4, que només necessita un mòdul i es grava en pocs minuts. Per a la 5 n'hi ha prou amb la placa, tot i que la tira de leds la fa més vistosa.

Les situacions del kit són les de la pàgina [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), en castellà i pensades per a 6è de Primària. Allà l'alumnat escriu les regles; aquí les aprèn un model, i per això aquestes fitxes són per a ESO i Batxillerat. Comparar les dues solucions és la millor pregunta de cada fitxa.

**Cal:** per grup, el kit amb les piles de la placa d'expansió, un cable USB de dades i un ordinador amb Chrome o Edge i internet per obrir MakeCode. L'administració ha d'haver instal·lat els mòduls «Arbre per al kit de micro:bit» i «Kit de micro:bit V2» (vegeu la [guia del kit](../../microbit-kit.md)).

## Passos comuns

1. **Crear el projecte** de tipus **Nombres (sensors)** i les classes, amb els noms exactes de la fitxa. El programa els fa servir.
2. **Descarregar el registre** amb **Registrar amb el kit de micro:bit**: marca només els sensors de la fitxa.
3. **Connectar** cada mòdul com diu `conexiones.html`, amb la placa d'expansió apagada i sense el cable USB. Després, encén les piles, importa el `.mkcd` a MakeCode, descarrega'l a la placa i tanca aquesta pestanya.
4. **Comprovar els sensors** al gràfic de `lector.html`: si en fas servir un, ha de canviar.
5. **Gravar.** Tria la classe amb **B** i prem **A**, o fes-ho des del lector: grava 10 files, una per segon. Fes com a mínim **3 tandes per classe** i canvia alguna cosa en cadascuna.
6. **Importar.** Desa el CSV al lector i importa'l al projecte. Les files repetides es descarten.
7. **Gravar les files de prova.** Prem **Esborrar la placa** i grava **1 tanda més per classe**, millor amb una altra persona. Desa aquest segon CSV, però **no l'importis**.
8. **Entrenar** amb **Arbre per al kit de micro:bit**, una vegada amb un arbre i una altra amb el bosc.
9. **Mesurar els encerts.** A **3. Proves**, tria un model, marca **Comparar amb un altre model** i puja el segon CSV. Surt una taula amb els encerts de cada classe.
10. **Mirar com decideix** a la fitxa del model: per quina mesura pregunta primer?
11. **Portar-lo a la placa.** A **4. Baixades**, descarrega **Kit escolar de micro:bit (V2, MakeCode)** i importa el seu `.mkcd`. El full `conexiones.html` diu on va cada sortida. Prem **A** a la placa per provar-les.
12. **Posar el programa.** A MakeCode, prem **JavaScript**, esborra tot el que hi ha a `main.ts`, enganxa el programa de la fitxa i torna a **Blocs**. Prem **Baixar** per carregar-lo a la placa.

Si MakeCode marca en vermell un nom com `ClaseML.Quiet`, la classe del projecte es diu d'una altra manera. Escriu `ClaseML.` i tria el nom correcte de la llista. Els accents i els espais desapareixen: «Necessita aigua» és `ClaseML.NecessitaAigua`.

**Si el model falla,** mira quines classes confon i grava més files d'aquestes. Després, entrena, descarrega i enganxa el programa una altra vegada.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 25 files diferents o més per classe, amb situacions variades | Poques files o gairebé iguals |
| Prova | Mesura amb files que el model no ha vist i explica els errors | Només mira el percentatge de la fitxa |
| Programa | Funciona a la placa i té un canvi propi | Fa servir el programa sense canvis |
| Reflexió | Compara el model amb una regla «si... aleshores» i diu quan convé cadascun | Diu que falla, sense explicar per què |
