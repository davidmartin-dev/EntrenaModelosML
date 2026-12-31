# CyberPi 3. Rego la planta?

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/cyberpi/3-riego.md), val l'original.

**Nivell:** 2n-4t d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** humitat del sòl i llum

La placa mira la terra i la llum i aconsella si cal regar. Si la terra està seca però hi toca molt el sol, és millor esperar que baixi, perquè s'evapora part de l'aigua.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Prepara dos testos, un amb terra seca i un altre acabat de regar, i un llum que faci de sol. Clava només les potes del sensor a la terra: la part electrònica no es pot mullar.

| Classe | Com gravar-la |
| --- | --- |
| **Regar** | Terra seca i poca llum. Una tanda a cada zona del test |
| **Esperar** | Terra seca i el llum a prop del sensor de llum, a diferents distàncies |
| **No regar** | Terra humida, unes tandes amb el llum i altres sense |

Treu el sensor i torna'l a clavar entre una tanda i una altra. Per tenir valors intermedis, tira una mica d'aigua al test sec i grava una altra tanda: el grup decideix si encara cal regar.

## Programa amb blocs

```text
quan s'iniciï CyberPi
fer servir el model [text de model.txt]
seguretat mínima [70] %
per sempre
    mesurar i decidir (1 segon)
    mostrar la resposta a la pantalla
    si <la classe és [Regar]?> aleshores
        encendre els llums en blau
    si no
        apagar els llums
```

## Programa en Python

Canvia també `SEGURIDAD = 60` per `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Regar":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Esperar":
        cyberpi.led.on(120, 90, 0)
    elif clase == "No regar":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Sol: %d" % valores["suelo"])
```

## Comprovació

Prova amb un test que no hagis fet servir en gravar. Abans de mirar la placa, cada persona del grup diu si la regaria. Coincidiu entre vosaltres? I amb la placa?

## Per pensar

- Dibuixa l'arbre del model. Pregunta primer per la terra o per la llum? Per què?
- El model ha après el vostre criteri. Què passaria si l'hagués gravat algú que no hi entén, de plantes?
- Un cactus i una falguera no necessiten el mateix. Serveix el mateix model?

## Per anar més enllà

- Afegeix el sensor de temperatura i de l'aire (Humiture) i grava en dies diferents.
- Deixa la placa amb una bateria i apunta durant una setmana el que aconsella.
