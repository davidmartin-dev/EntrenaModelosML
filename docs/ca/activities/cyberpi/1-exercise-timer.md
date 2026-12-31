# CyberPi 1. Temporitzador d'exercici

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/cyberpi/1-temporizador-ejercicio.md), val l'original.

**Nivell:** 1r-2n d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre (a la placa)

La placa va a la mà o subjecta al braç, sap si t'estàs movent i compta els segons d'exercici.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Exercici** | Córrer al lloc, fer salts oberts i caminar de pressa: una tanda de cada cosa |
| **Descans** | Dret, en una cadira i movent la mà a poc a poc: una tanda de cada cosa |

El cable ha d'estar connectat mentre graves. Deixa'l folgat, mou-te a prop de l'ordinador i que una altra persona el subjecti.

## Programa amb blocs

```text
quan s'iniciï CyberPi
fer servir el model [text de model.txt]
posar la variable «exercici» a 0
per sempre
    mesurar i decidir (1 segon)
    mostrar la resposta a la pantalla
    si <la classe és [Exercici]?> aleshores
        sumar 1 a la variable «exercici»
    mostrar «exercici» a la pantalla
```

## Programa en Python

```python
exercici = 0


def al_empezar(clase):
    if clase == "Exercici":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global exercici
    if clase == "Exercici":
        exercici += 1
    cyberpi.console.println("Total: %d s" % exercici)
```

Cada mesura dura un segon, així que comptar mesures és comptar segons, amb un petit retard. El compte comença en 0 en encendre la placa.

## Comprovació

Encén la placa, fes exercici 30 segons amb un cronòmetre i queda't quiet. Apunta el total i repeteix-ho tres vegades. Quant s'allunya de 30?

## Per pensar

- A la fitxa del model, quina pregunta fa primer l'arbre? Podries escriure tu aquesta regla sense aprenentatge automàtic?
- Passa la placa a una altra persona. Continua funcionant?
- Què passa si fas esquats i no els has gravat?

## Per anar més enllà

- Separa «Caminar» i «Saltar» en dues classes i compta cadascuna.
- Encén els llums en vermell en passar de 60 segons.
