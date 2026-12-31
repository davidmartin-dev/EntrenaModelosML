# CyberPi 2. A caixa vixiada

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/cyberpi/2-caja-vigilada.md), vale o orixinal.

**Nivel:** 1º-3º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** distancia e luz

Os sensores van dentro dunha caixa con tapa e a placa, fóra. Sabe se a caixa está pechada, aberta ou se alguén meteu a man, e conta cantas veces a abriron.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Pega os dous sensores no fondo da caixa, mirando cara á tapa, e saca o cable por un burato.

| Clase | Como gravala |
| --- | --- |
| **Pechada** | Tapa posta. Unha quenda coa luz da aula acesa, outra apagada e outra cun obxecto pequeno dentro |
| **Aberta** | Sen tapa. Unha quenda xunto á xanela, outra lonxe e outra coa persiana baixada |
| **Man dentro** | A man entrando e movéndose a distintas alturas, sen tocar os sensores |

Coa tapa posta os valores case non cambian e moitas filas serán iguais. Move un pouco a tapa ou a caixa entre unha fila e outra.

## Programa con bloques

```text
cando se inicie CyberPi
usar o modelo [texto de modelo.txt]
poñer a variable «veces» a 0
por sempre
    medir e decidir (1 segundo)
    mostrar a resposta na pantalla
    se <acaba de empezar [Man dentro]?> entón
        acender as luces en vermello
        sumar 1 á variable «veces»
    se <a clase é [Pechada]?> entón
        apagar as luces
    mostrar «veces» na pantalla
```

## Programa en Python

```python
veces = 0


def al_empezar(clase):
    global veces
    if clase == "Man dentro":
        veces += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Aberta":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Mans: %d" % veces)
```

`al_empezar` e **acaba de empezar…?** só actúan ao cambiar de clase. Por iso unha man que está dez segundos dentro conta unha vez.

## Comprobación

Escribe unha lista desordenada con 5 veces cada situación. Unha persoa lea, outra faina e outra apunta o que di a placa. Despois, cambia a caixa de sitio e repítea.

## Para pensar

- Abondaría cun só sensor? Adestra outro proxecto só coa luz e compara os acertos.
- Que pasa de noite, coa luz apagada? Gravárao?
- En que casos sería inxusto vixiar a alguén así, sen avisar?

## Para ir máis alá

- Engade a clase «Caixa baleira» para avisar se levaron o obxecto.
- Ensina na pantalla a distancia medida: `valores["distancia"]` ou **valor medido de [distancia]**.
