# Actividade 2. A que colector vai?

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../actividades/02-reciclaje-imagenes.md), vale o orixinal.

**Nivel:** 2º a 4º de ESO · **Duración:** 3 sesións de 50 minutos · **Agrupamento:** equipos de 3 ou 4 · **Tipo de proxecto:** imaxes

Cada equipo adestra un modelo que recoñece, coa cámara, a que colector vai un residuo. Despois úsao nunha páxina web ou nunha app do móbil. A actividade serve para falar da variedade dos datos, da clase «nada» e da matriz de confusión.

## Obxectivos

- Reunir un conxunto de imaxes variado e equilibrado.
- Interpretar os acertos por clase e a matriz de confusión.
- Recoñecer os nesgos dun conxunto de datos (fondo, luz, obxectos repetidos).

## Preparación

- Un proxecto de imaxes por equipo.
- Ordenadores con cámara web (ou portátiles). O enderezo da plataforma debe comezar por `https://` para que funcione a cámara.
- Residuos limpos de cada tipo: latas, bricks, botellas de plástico, papel e cartón, mondas de froita de plástico ou debuxadas... Uns 5 ou 6 obxectos distintos por clase.
- Opcional, para a sesión 3: móbiles Android con [MIT App Inventor](https://ai2.appinventor.mit.edu) e a app MIT AI2 Companion.

Instrucións para o proxecto (copiar e pegar):

```markdown
## Reto: a que colector vai?

Clases: **amarelo** (envases), **azul** (papel e cartón), **marron** (orgánico) e **nada** (a mesa baleira).

1. Fai **30 fotos** de cada clase coa **Cámara** (usa a ráfaga e move o obxecto).
2. Usa **obxectos distintos** e cambia o fondo e a luz de cando en vez.
3. Adestra con *Recoñecedor de imaxes (MobileNet)*.
4. Mira a **ficha**: que clases confunde?
```

## Sesión 1: reunir imaxes

1. **(10 min) Arranque.** Ensina unha lata e pregunta: como sabe unha persoa que vai ao amarelo? Pola cor, a forma, o material? Que tería que ver un ordenador?
2. **(30 min) Fotos.** Cada equipo crea as clases e fai as fotos coa cámara. Reparte roles: quen sostén, quen dispara e quen revisa. Insiste na clase **nada**: sen ela, o modelo sempre dirá un colector, aínda que non haxa nada diante.
3. **(10 min) Revisión.** Borrade as fotos movidas ou nas que non se ve o obxecto (selección e **Papeleira**).

## Sesión 2: adestrar, medir e mellorar

1. **(10 min) Adestrar** con MobileNet. Mentres adestra, mira a cola no teu **Panel**: hai varios equipos á vez.
2. **(15 min) Ler a ficha.**
   - Que porcentaxe de acertos ten o modelo e con cantas fotos se mediu?
   - Na **matriz de confusión**, cada fila é a clase real e cada columna a resposta do modelo. Que clases confunde? Ten sentido (un brick e unha caixa de cartón parécense)?
3. **(15 min) Probar co que non viu.** En **3. Probas**, coa cámara en vivo, usade obxectos que non estaban nas fotos e apuntade que pasa. Despois, cambiade de mesa con outro equipo: outro fondo e outra luz.
4. **(10 min) Mellorar.** Engadide fotos dos casos que fallan, volvede adestrar e comparade os dous modelos.

## Sesión 3: usalo fóra

Elixe unha das dúas opcións:

- **Páxina web (máis sinxelo):** en **4. Descargas → Páxina web (HTML)**, descargade a páxina e abrídea con dobre clic. Funciona sen conexión, coa cámara do ordenador. Reto: imprimide carteis dos colectores e comprobade se a páxina acerta con residuos traídos da casa.
- **App Inventor (máis completo):** en **4. Descargas → App Inventor**, importade a app de exemplo `.aia`, probádea co Companion e cambiádea para que, segundo a clase, cambie a cor da pantalla e diga o colector en voz alta (`TextToSpeech`).

**(15 min) Posta en común:**

- Que equipo conseguiu o modelo que mellor funciona con obxectos novos? Que fixo distinto?
- Se todas as fotos de «amarelo» son latas vermellas, que aprendeu o modelo en realidade?
- Usariades este modelo nunha planta de reciclaxe de verdade? Que faría falta?

## Para ir máis alá

- Adestrar con *MobileNet 96 px* e levalo a unha placa ESP32-S3 con cámara (por exemplo, a XIAO ESP32S3 Sense). As instrucións de **Descargas** explican como compilalo no ordenador.
- Probar *Parecido aos exemplos (k veciños)*, que é case instantáneo tras adestrar con MobileNet, e discutir por que.

## Avaliación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Conxunto de datos | Clases equilibradas, obxectos e fondos variados, clase «nada» | Poucas fotos, un só obxecto por clase ou sen «nada» |
| Interpretación | Explica a matriz de confusión con exemplos | Só mira a porcentaxe total |
| Mellora | Detecta un nesgo e corríxeo con novos datos | Repite o adestramento sen cambios |
| Uso | A páxina ou a app funcionan con residuos novos | Só funciona cos obxectos das fotos |
| Traballo en equipo | Roles repartidos e rotados | Unha persoa faino todo |
