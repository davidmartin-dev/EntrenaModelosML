# CyberPi 4. Ordres amb un objecte de color

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/cyberpi/4-ordenes-color.md), val l'original.

**Nivell:** 3r d'ESO a Batxillerat · **Durada:** 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** Smart Camera

La càmera segueix un objecte d'un color viu i la placa entén on el poses: a l'esquerra, a la dreta o a prop. Serveix per donar ordres sense tocar res.

> **Sense provar amb una càmera real.** Prova-la abans de portar-la a classe.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

La càmera no envia la imatge. Només diu si veu el color (`cam_visto`), on (`cam_x`, `cam_y`) i la seva mida (`cam_ancho`, `cam_alto`). Amb això n'hi ha prou per a aquesta activitat i no es desa cap foto de ningú.

Abans de gravar, a la pantalla de sensors, posa l'objecte davant de la càmera i prem **B** perquè aprengui el color. Fes servir sempre el mateix objecte i deixa la càmera fixa.

| Classe | Com gravar-la |
| --- | --- |
| **Esquerra** | L'objecte a l'esquerra de la imatge, a diverses altures i distàncies |
| **Dreta** | El mateix, a la dreta |
| **A prop** | L'objecte al centre i molt a prop de la càmera |
| **Res** | Sense objecte, i l'objecte al centre però lluny |

## Programa en Python

En aquesta fitxa fes servir Python: la pantalla de sensors permet tornar a ensenyar el color. Mantén premut **A** fins que aparegui, prem **B** amb l'objecte al davant i surt amb **A**.

```python
def al_empezar(clase):
    if clase == "Esquerra":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Dreta":
        cyberpi.led.on(0, 120, 0)
    elif clase == "A prop":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Comprovació

Fes 5 vegades cada ordre, en desordre. Repeteix-ho amb una altra llum i amb un altre fons. Què falla abans, el model o la càmera? Mira `cam_visto` a la pantalla de sensors per saber-ho.

## Per pensar

- Podries escriure les regles a mà amb `cam_x`? Què s'hi guanya entrenant un model?
- Si algú porta una samarreta del mateix color, què passa?
- Aquesta càmera no distingeix un gos d'un gat. Quines dades farien falta per a això?

## Per anar més enllà

- Amb un mBot2, fes que cada ordre mogui les rodes. Posa el robot sobre una caixa la primera vegada, perquè no caigui.
- Afegeix «Amunt» i «Avall».
