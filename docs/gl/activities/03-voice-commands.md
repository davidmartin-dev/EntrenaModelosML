# Actividade 3. Un robot que obedece á voz

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../actividades/03-ordenes-voz.md), vale o orixinal.

**Nivel:** 4º de ESO, Bacharelato ou FP · **Duración:** 3 ou 4 sesións de 50 minutos · **Agrupamento:** equipos de 3 · **Tipo de proxecto:** sons

Cada equipo adestra un modelo que recoñece catro ordes de voz e o silencio, e úsao para mover un personaxe de TurboWarp ou, con máis tempo, unha placa ESP32-S3 con micrófono. É a máis esixente das tres primeiras: os sons varían moito (voces, distancia, ruído) e a clase «fondo» é imprescindible.

## Obxectivos

- Reunir datos de audio representativos: varias voces, distancias e ruído de fondo.
- Comparar algoritmos (pegada MFCC fronte a rede con espectrograma) en acertos, tamaño e velocidade.
- Usar o modelo nun sistema que actúa: limiar de confianza e recoñecemento continuo.

## Preparación

- Un proxecto de sons por equipo.
- Ordenadores con micrófono (ou auriculares con micrófono). O enderezo debe comezar por `https://`.
- Para a opción con placa: unha ESP32-S3 con micrófono (por exemplo, XIAO ESP32S3 Sense) e o IDE de Arduino co núcleo de ESP32 instalado. As instrucións de **Descargas** din que fai falta.
- Opcional: o conxunto `ejemplos/` *audio_ordenes* (240 gravacións en inglés de Speech Commands) para comparar cun conxunto grande.

Instrucións para o proxecto (copiar e pegar):

```markdown
## Reto: ordes de voz

Clases: **adiante**, **atras**, **esquerda**, **dereita** e **fondo**.

1. Grava cada orde **20 veces** ou máis co **Micrófono**: cada segundo é un exemplo, así que di a orde unha vez por segundo.
2. Que graven **todas as persoas do equipo**, a distintas distancias.
3. En **fondo**, grava 30 segundos de silencio, de ruído da aula e de xente falando doutras cousas.
4. Adestra con *Pegada do son* e con *Recoñecedor de sons (espectrograma)*, e compara.
```

## Sesión 1: gravar

1. **(10 min) Arranque.** Escoitade a mesma palabra dita por tres persoas. Soa igual? Que cambia? Explica que o modelo non recibe a palabra, senón un segundo de son, que a plataforma converte nunha especie de imaxe do son (espectrograma).
2. **(30 min) Gravación.** Por quendas, nun recuncho tranquilo e despois na aula normal. Cada segundo gravado é un exemplo: convén dicir a orde centrada en cada segundo. Escoitade algúns exemplos e mandade á papeleira os que estean cortados.
3. **(10 min) Fondo.** Grava a clase **fondo**. Sen ela, o robot moverase con calquera ruído.

## Sesión 2: adestrar e comparar

1. **(15 min) Dous modelos.** Adestrade *Pegada do son (MFCC + árbores)* e *Recoñecedor de sons (espectrograma)*. Mirade nas súas fichas os acertos, o tamaño e o tempo de adestramento.
2. **(20 min) Probas.** En **3. Probas**, *Comparar con outro modelo* e micrófono en continuo. Que probe alguén doutro equipo: entende a súa voz?
3. **(15 min) Mellorar.** Gravade o que falla (outra voz, máis lonxe, máis ruído) e volvede adestrar.

## Sesión 3 (e 4): un robot que obedece

**Opción A, TurboWarp.** En **4. Descargas → TurboWarp**, cargade a extensión e programade:

- `escoitar sen parar [acender]` ao premer a bandeira verde;
- `cando se recoñeza [esquerda]` → xirar e mover; o mesmo coas outras ordes;
- ignorar as ordes con `confianza de [clase recoñecida]` menor que 70, para que o ruído non mova o personaxe.

**Opción B, placa ESP32-S3.** En **4. Descargas → ESP32-S3**, elixide a vosa placa e *O micrófono da placa*. Abride o proxecto no IDE de Arduino seguindo o `LEEME.md` (axustes da placa, PSRAM e particións) e cargádeo. O monitor serie mostra a orde recoñecida e a súa confianza. Reto: acender un LED distinto por orde, ou mover dous servos ou un coche robot.

**(15 min) Posta en común:**

- Que algoritmo funcionou mellor con voces novas? E na placa, cal cabe e cal responde antes?
- Que pasaba antes de ter unha boa clase «fondo»?
- Que riscos ten un asistente de voz que sempre escoita? Onde están as gravacións desta plataforma? (No servidor do centro, non en internet.)

## Para ir máis alá

- Usar *YAMNet* (máis preciso, pero non cabe na placa) e discutir o equilibrio entre precisión e tamaño.
- Medir na placa canto tarda cada recoñecemento.
- Engadir unha palabra de activación («robot») como clase á parte, e que o robot só obedeza despois de oíla.

## Avaliación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos de audio | Varias voces e distancias, clase «fondo» completa | Unha soa voz ou sen «fondo» |
| Comparación | Compara dous algoritmos con datos (acertos, tamaño, tempo) | Elixe sen comparar |
| Proba con outras persoas | Proba con voces alleas e mellora | Só proba coa súa voz |
| Sistema | Usa limiar de confianza e responde ben na aula | Actívase con calquera ruído |
| Reflexión | Fala de privacidade e de límites do modelo | Non o relaciona con usos reais |
