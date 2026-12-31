# Activitat 2. A quin contenidor va?

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../actividades/02-reciclaje-imagenes.md), val l'original.

**Nivell:** 2n a 4t d'ESO · **Durada:** 3 sessions de 50 minuts · **Agrupament:** equips de 3 o 4 · **Tipus de projecte:** imatges

Cada equip entrena un model que reconeix, amb la càmera, a quin contenidor va un residu. Després el fa servir en una pàgina web o en una app del mòbil. L'activitat serveix per parlar de la varietat de les dades, de la classe «res» i de la matriu de confusió.

## Objectius

- Reunir un conjunt d'imatges variat i equilibrat.
- Interpretar els encerts per classe i la matriu de confusió.
- Reconèixer els biaixos d'un conjunt de dades (fons, llum, objectes repetits).

## Preparació

- Un projecte d'imatges per equip.
- Ordinadors amb càmera web (o portàtils). L'adreça de la plataforma ha de començar per `https://` perquè funcioni la càmera.
- Residus nets de cada tipus: llaunes, brics, ampolles de plàstic, paper i cartró, pells de fruita de plàstic o dibuixades... Uns 5 o 6 objectes diferents per classe.
- Opcional, per a la sessió 3: mòbils Android amb [MIT App Inventor](https://ai2.appinventor.mit.edu) i l'app MIT AI2 Companion.

Instruccions per al projecte (copiar i enganxar):

```markdown
## Repte: a quin contenidor va?

Classes: **groc** (envasos), **blau** (paper i cartró), **marro** (orgànic) i **res** (la taula buida).

1. Fes **30 fotos** de cada classe amb la **Càmera** (fes servir la ràfega i mou l'objecte).
2. Fes servir **objectes diferents** i canvia el fons i la llum de tant en tant.
3. Entrena amb *Reconeixedor d'imatges (MobileNet)*.
4. Mira la **fitxa**: quines classes confon?
```

## Sessió 1: reunir imatges

1. **(10 min) Arrencada.** Ensenya una llauna i pregunta: com sap una persona que va al groc? Pel color, la forma, el material? Què hauria de veure un ordinador?
2. **(30 min) Fotos.** Cada equip crea les classes i fa les fotos amb la càmera. Reparteix rols: qui aguanta, qui dispara i qui revisa. Insisteix en la classe **res**: sense ella, el model sempre dirà un contenidor, encara que no hi hagi res al davant.
3. **(10 min) Revisió.** Esborreu les fotos mogudes o en què no es veu l'objecte (selecció i **Paperera**).

## Sessió 2: entrenar, mesurar i millorar

1. **(10 min) Entrenar** amb MobileNet. Mentre entrena, mira la cua al teu **Tauler**: hi ha diversos equips alhora.
2. **(15 min) Llegir la fitxa.**
   - Quin percentatge d'encerts té el model i amb quantes fotos s'ha mesurat?
   - A la **matriu de confusió**, cada fila és la classe real i cada columna la resposta del model. Quines classes confon? Té sentit (un bric i una caixa de cartró s'assemblen)?
3. **(15 min) Provar amb el que no ha vist.** A **3. Proves**, amb la càmera en viu, feu servir objectes que no eren a les fotos i apunteu què passa. Després, canvieu de taula amb un altre equip: un altre fons i una altra llum.
4. **(10 min) Millorar.** Afegiu fotos dels casos que fallen, torneu a entrenar i compareu els dos models.

## Sessió 3: fer-lo servir fora

Tria una de les dues opcions:

- **Pàgina web (més senzill):** a **4. Baixades → Pàgina web (HTML)**, descarregueu la pàgina i obriu-la amb doble clic. Funciona sense connexió, amb la càmera de l'ordinador. Repte: imprimiu cartells dels contenidors i comproveu si la pàgina encerta amb residus portats de casa.
- **App Inventor (més complet):** a **4. Baixades → App Inventor**, importeu l'app d'exemple `.aia`, proveu-la amb el Companion i canvieu-la perquè, segons la classe, canviï el color de la pantalla i digui el contenidor en veu alta (`TextToSpeech`).

**(15 min) Posada en comú:**

- Quin equip ha aconseguit el model que funciona millor amb objectes nous? Què va fer diferent?
- Si totes les fotos de «groc» són llaunes vermelles, què ha après el model en realitat?
- Faríeu servir aquest model en una planta de reciclatge de debò? Què caldria?

## Per anar més enllà

- Entrenar amb *MobileNet 96 px* i portar-lo a una placa ESP32-S3 amb càmera (per exemple, la XIAO ESP32S3 Sense). Les instruccions de **Baixades** expliquen com compilar-lo a l'ordinador.
- Provar *Semblant als exemples (k veïns)*, que és gairebé instantani després d'entrenar amb MobileNet, i discutir per què.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Conjunt de dades | Classes equilibrades, objectes i fons variats, classe «res» | Poques fotos, un sol objecte per classe o sense «res» |
| Interpretació | Explica la matriu de confusió amb exemples | Només mira el percentatge total |
| Millora | Detecta un biaix i el corregeix amb dades noves | Repeteix l'entrenament sense canvis |
| Ús | La pàgina o l'app funcionen amb residus nous | Només funciona amb els objectes de les fotos |
| Treball en equip | Rols repartits i rotats | Una persona ho fa tot |
