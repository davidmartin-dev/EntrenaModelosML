# Activitat 3. Un robot que obeeix la veu

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../actividades/03-ordenes-voz.md), val l'original.

**Nivell:** 4t d'ESO, Batxillerat o FP · **Durada:** 3 o 4 sessions de 50 minuts · **Agrupament:** equips de 3 · **Tipus de projecte:** sons

Cada equip entrena un model que reconeix quatre ordres de veu i el silenci, i el fa servir per moure un personatge de TurboWarp o, amb més temps, una placa ESP32-S3 amb micròfon. És la més exigent de les tres primeres: els sons varien molt (veus, distància, soroll) i la classe «fons» és imprescindible.

## Objectius

- Reunir dades d'àudio representatives: diverses veus, distàncies i soroll de fons.
- Comparar algorismes (empremta MFCC davant de xarxa amb espectrograma) en encerts, mida i velocitat.
- Fer servir el model en un sistema que actua: llindar de confiança i reconeixement continu.

## Preparació

- Un projecte de sons per equip.
- Ordinadors amb micròfon (o auriculars amb micròfon). L'adreça ha de començar per `https://`.
- Per a l'opció amb placa: una ESP32-S3 amb micròfon (per exemple, XIAO ESP32S3 Sense) i l'IDE d'Arduino amb el nucli d'ESP32 instal·lat. Les instruccions de **Baixades** diuen què cal.
- Opcional: el conjunt `ejemplos/` *audio_ordenes* (240 enregistraments en anglès de Speech Commands) per comparar amb un conjunt gran.

Instruccions per al projecte (copiar i enganxar):

```markdown
## Repte: ordres de veu

Classes: **endavant**, **enrere**, **esquerra**, **dreta** i **fons**.

1. Grava cada ordre **20 vegades** o més amb el **Micròfon**: cada segon és un exemple, així que digues l'ordre una vegada per segon.
2. Que gravin **totes les persones de l'equip**, a distàncies diferents.
3. A **fons**, grava 30 segons de silenci, de soroll de l'aula i de gent parlant d'altres coses.
4. Entrena amb *Empremta del so* i amb *Reconeixedor de sons (espectrograma)*, i compara.
```

## Sessió 1: gravar

1. **(10 min) Arrencada.** Escolteu la mateixa paraula dita per tres persones. Sona igual? Què canvia? Explica que el model no rep la paraula, sinó un segon de so, que la plataforma converteix en una mena d'imatge del so (espectrograma).
2. **(30 min) Enregistrament.** Per torns, en un racó tranquil i després a l'aula normal. Cada segon gravat és un exemple: convé dir l'ordre centrada en cada segon. Escolteu alguns exemples i envieu a la paperera els que estiguin tallats.
3. **(10 min) Fons.** Grava la classe **fons**. Sense ella, el robot es mourà amb qualsevol soroll.

## Sessió 2: entrenar i comparar

1. **(15 min) Dos models.** Entreneu *Empremta del so (MFCC + arbres)* i *Reconeixedor de sons (espectrograma)*. Mireu a les seves fitxes els encerts, la mida i el temps d'entrenament.
2. **(20 min) Proves.** A **3. Proves**, *Comparar amb un altre model* i micròfon en continu. Que ho provi algú d'un altre equip: entén la seva veu?
3. **(15 min) Millorar.** Graveu el que falla (una altra veu, més lluny, més soroll) i torneu a entrenar.

## Sessió 3 (i 4): un robot que obeeix

**Opció A, TurboWarp.** A **4. Baixades → TurboWarp**, carregueu l'extensió i programeu:

- `escoltar sense parar [encendre]` en prémer la bandera verda;
- `quan es reconegui [esquerra]` → girar i moure; el mateix amb les altres ordres;
- ignorar les ordres amb `confiança de [classe reconeguda]` menor que 70, perquè el soroll no mogui el personatge.

**Opció B, placa ESP32-S3.** A **4. Baixades → ESP32-S3**, trieu la vostra placa i *El micròfon de la placa*. Obriu el projecte a l'IDE d'Arduino seguint el `LEEME.md` (ajustos de la placa, PSRAM i particions) i carregueu-lo. El monitor sèrie mostra l'ordre reconeguda i la seva confiança. Repte: encendre un LED diferent per ordre, o moure dos servos o un cotxe robot.

**(15 min) Posada en comú:**

- Quin algorisme va funcionar millor amb veus noves? I a la placa, quin hi cap i quin respon abans?
- Què passava abans de tenir una bona classe «fons»?
- Quins riscos té un assistent de veu que sempre escolta? On són els enregistraments d'aquesta plataforma? (Al servidor del centre, no a internet.)

## Per anar més enllà

- Fer servir *YAMNet* (més precís, però no cap a la placa) i discutir l'equilibri entre precisió i mida.
- Mesurar a la placa quant triga cada reconeixement.
- Afegir una paraula d'activació («robot») com a classe a part, i que el robot només obeeixi després de sentir-la.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades d'àudio | Diverses veus i distàncies, classe «fons» completa | Una sola veu o sense «fons» |
| Comparació | Compara dos algorismes amb dades (encerts, mida, temps) | Tria sense comparar |
| Prova amb altres persones | Prova amb veus d'altres i millora | Només prova amb la seva veu |
| Sistema | Fa servir un llindar de confiança i respon bé a l'aula | S'activa amb qualsevol soroll |
| Reflexió | Parla de privacitat i dels límits del model | No ho relaciona amb usos reals |
