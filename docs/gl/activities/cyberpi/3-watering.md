# CyberPi 3. Rego a planta?

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/cyberpi/3-riego.md), vale o orixinal.

**Nivel:** 2º-4º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** humidade do solo e luz

A placa mira a terra e a luz e aconsella se regar. Se a terra está seca pero lle dá moito sol, é mellor esperar a que baixe, porque se evapora parte da auga.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Prepara dous testos, un con terra seca e outro acabado de regar, e unha lámpada que faga de sol. Crava só as patas do sensor na terra: a parte electrónica non se pode mollar.

| Clase | Como gravala |
| --- | --- |
| **Regar** | Terra seca e pouca luz. Unha quenda en cada zona do testo |
| **Esperar** | Terra seca e a lámpada preto do sensor de luz, a distintas distancias |
| **Non regar** | Terra húmida, unhas quendas coa lámpada e outras sen ela |

Saca o sensor e volve cravalo entre unha quenda e outra. Para ter valores intermedios, bota un pouco de auga no testo seco e grava outra quenda: o grupo decide se aínda hai que regar.

## Programa con bloques

```text
cando se inicie CyberPi
usar o modelo [texto de modelo.txt]
seguridade mínima [70] %
por sempre
    medir e decidir (1 segundo)
    mostrar a resposta na pantalla
    se <a clase é [Regar]?> entón
        acender as luces en azul
    se non
        apagar as luces
```

## Programa en Python

Cambia tamén `SEGURIDAD = 60` por `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Regar":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Esperar":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Non regar":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Solo: %d" % valores["suelo"])
```

## Comprobación

Proba cun testo que non usases ao gravar. Antes de mirar a placa, cada persoa do grupo di se a regaría. Coincidides entre vós? E coa placa?

## Para pensar

- Debuxa a árbore do modelo. Pregunta primeiro pola terra ou pola luz? Por que?
- O modelo aprendeu o voso criterio. Que pasaría se o gravase alguén que non sabe de plantas?
- Un cacto e un fento non necesitan o mesmo. Serve o mesmo modelo?

## Para ir máis alá

- Engade o sensor de temperatura e do aire (Humiture) e grava en días distintos.
- Deixa a placa cunha batería e apunta durante unha semana o que aconsella.
