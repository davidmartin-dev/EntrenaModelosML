# CyberPi 2. La caixa vigilada

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/cyberpi/2-caja-vigilada.md), val l'original.

**Nivell:** 1r-3r d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** distància i llum

Els sensors van dins d'una caixa amb tapa i la placa, fora. Sap si la caixa està tancada, oberta o si algú hi ha ficat la mà, i compta quantes vegades l'han oberta.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Enganxa els dos sensors al fons de la caixa, mirant cap a la tapa, i treu el cable per un forat.

| Classe | Com gravar-la |
| --- | --- |
| **Tancada** | Tapa posada. Una tanda amb el llum de l'aula encès, una altra apagat i una altra amb un objecte petit a dins |
| **Oberta** | Sense tapa. Una tanda al costat de la finestra, una altra lluny i una altra amb la persiana abaixada |
| **Mà dins** | La mà entrant i movent-se a diferents altures, sense tocar els sensors |

Amb la tapa posada els valors gairebé no canvien i moltes files seran iguals. Mou una mica la tapa o la caixa entre una fila i una altra.

## Programa amb blocs

```text
quan s'iniciï CyberPi
fer servir el model [text de model.txt]
posar la variable «vegades» a 0
per sempre
    mesurar i decidir (1 segon)
    mostrar la resposta a la pantalla
    si <acaba de començar [Mà dins]?> aleshores
        encendre els llums en vermell
        sumar 1 a la variable «vegades»
    si <la classe és [Tancada]?> aleshores
        apagar els llums
    mostrar «vegades» a la pantalla
```

## Programa en Python

```python
vegades = 0


def al_empezar(clase):
    global vegades
    if clase == "Ma dins":
        vegades += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Oberta":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Mans: %d" % vegades)
```

`al_empezar` i **acaba de començar…?** només actuen en canviar de classe. Per això una mà que està deu segons dins compta una vegada.

## Comprovació

Escriu una llista desordenada amb 5 vegades cada situació. Una persona la llegeix, una altra la fa i una altra apunta el que diu la placa. Després, canvia la caixa de lloc i repeteix-la.

## Per pensar

- N'hi hauria prou amb un sol sensor? Entrena un altre projecte només amb la llum i compara els encerts.
- Què passa de nit, amb el llum apagat? Ho havies gravat?
- En quins casos seria injust vigilar algú així, sense avisar?

## Per anar més enllà

- Afegeix la classe «Caixa buida» per avisar si s'han endut l'objecte.
- Ensenya a la pantalla la distància mesurada: `valores["distancia"]` o **valor mesurat de [distància]**.
