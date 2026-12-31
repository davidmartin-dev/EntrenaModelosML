# Activitats amb el kit d'Arduino UNO R4 WiFi (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-arduino/README.md), val l'original.

Quatre activitats per al kit escolar. La placa mesura amb els mòduls del kit, la plataforma entrena el model i la placa el fa servir sola, sense ordinador ni internet.

| Activitat | Sensors | Classes | Nivell | Sessions | Situació del kit |
| --- | --- | --- | --- | --- | --- |
| [1. El cub que es reconeix](1-cube.md) | Acceleròmetre | Cara 1 a Cara 6, Agitar | 1r-3r ESO | 2-3 | 6, El cubo inteligente |
| [2. Com està l'aula?](2-classroom.md) | Llum i so per tons | Buida, En silenci, En grups, Esbarjo | 2n-4t ESO | 2-3 | 2, Medidor de luz del aula |
| [3. Està bé la màquina?](3-machine.md) | Acceleròmetre i so per tons | Aturada, Normal, Desequilibrada | 4t ESO a Batxillerat | 3 | Nova |
| [4. Què sona?](4-sounds.md) | So per tons | Palmada, Xiulet, Veu, Silenci, Soroll de classe | 3r d'ESO a Batxillerat | 2-3 | Nova |

Comença per la 1: fa servir un sol sensor i es comprova a simple vista.

Les situacions del kit són les de la pàgina [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), en castellà. Allà l'alumnat escriu les regles; aquí les aprèn un model. Comparar les dues solucions és la millor pregunta de cada fitxa.

**Cal:** per grup, el kit, un cable USB de dades i un ordinador amb l'IDE d'Arduino i Chrome o Edge. Per fer servir la placa sense cable, una bateria USB. L'administració ha d'haver instal·lat els mòduls «Arbre per al kit d'Arduino» i «Kit d'Arduino UNO R4 WiFi» (vegeu la [guia del kit](../../arduino-kit.md)).

## Passos comuns

1. **Crear el projecte** de tipus **Nombres (sensors)** i les classes, amb els noms i en l'ordre de la fitxa. El programa els fa servir.
2. **Descarregar el registre** amb **Registrar amb el kit d'Arduino**: marca només els sensors de la fitxa, i el potenciòmetre, el polsador i la pantalla si els tens.
3. **Connectar** cada mòdul com diu `conexiones.html`, amb la placa sense corrent, i pujar el programa.
4. **Comprovar els sensors** al gràfic de `lector.html`: si en mous o en tapes un, ha de canviar.
5. **Gravar.** Tria la classe i grava: són 10 files, una per segon. Fes com a mínim **3 tandes per classe** i canvia alguna cosa en cadascuna.
6. **Importar.** Desa el CSV al lector i importa'l al projecte. Les files repetides es descarten.
7. **Gravar les files de prova.** Prem **Esborrar la placa** i grava **1 tanda més per classe**, millor amb una altra persona. Desa aquest segon CSV, però **no l'importis**.
8. **Entrenar** amb **Arbre per al kit d'Arduino**, una vegada amb un arbre i una altra amb el bosc.
9. **Mesurar els encerts.** A **3. Proves**, tria un model, marca **Comparar amb un altre model** i puja el segon CSV. Surt una taula amb els encerts de cada classe.
10. **Mirar com decideix** a la fitxa del model: per quina mesura pregunta primer?
11. **Portar-lo a la placa.** A **4. Baixades**, descarrega **Kit escolar d'Arduino (UNO R4 WiFi)**. A «la teva part» del programa, canvia `alEmpezar` i `enCadaMedida` per les de la fitxa. No toquis la resta.

Si l'IDE diu que un nom com `CLASE_AGITAR` no existeix, la classe del projecte es diu d'una altra manera. Els noms correctes són a la línia `enum` del programa, sense accents ni espais.

**Si el model falla,** mira quines classes confon i grava més files d'aquestes. Després, entrena i porta el model una altra vegada a la placa.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 25 files diferents o més per classe, amb situacions variades | Poques files o gairebé iguals |
| Prova | Mesura amb files que el model no ha vist i explica els errors | Només mira el percentatge de la fitxa |
| Programa | Funciona a la placa i té un canvi propi | Fa servir el programa sense canvis |
| Reflexió | Compara el model amb una regla «si... aleshores» i diu quan convé cadascun | Diu que falla, sense explicar per què |
