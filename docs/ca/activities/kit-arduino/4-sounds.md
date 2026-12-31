# Kit d'Arduino 4. Què sona?

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-arduino/4-que-suena.md), val l'original.

**Nivell:** 3r d'ESO a Batxillerat · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 3 · **Sensors:** so per tons

Un llum que s'encén i s'apaga amb palmades, i que no es confon amb el soroll de la classe.

Llegeix abans els [passos comuns](README.md#passos-comuns) i [Reconèixer sons](../../arduino-kit.md#reconèixer-sons).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Palmada** | Palmades seguides, com a mínim una per segon. Una tanda a prop, una altra a dos metres i una altra amb una altra persona |
| **Xiulet** | Bufar sense parar, amb pauses curtes per respirar. Val una flauta |
| **Veu** | Parlar normal. Una veu diferent a cada tanda |
| **Silenci** | Sense parlar, amb el soroll de fons de l'aula |
| **Soroll de classe** | Moure cadires, obrir la motxilla, caminar i diverses persones parlant lluny |

Feu torns amb altres grups per gravar: el micròfon sent tota la classe.

## Programa

```cpp
bool encesa = false;

void alEmpezar(int clase) {
  if (clase == CLASE_PALMADA) encesa = !encesa;
  if (clase == CLASE_XIULET) encesa = false;
  led(encesa);
}

void enCadaMedida(int clase, int seguridad) {
}
```

El programa no xiula: el micròfon ho sentiria.

## Comprovació

1. Feu 20 vegades cada so, en desordre, i apunteu el que respon la placa. Espereu dos segons entre un i un altre.
2. Deixeu la placa deu minuts amb la classe treballant. Quantes vegades s'encén sola?

## Model o regla?

Un interruptor de palmades dels de sempre només mira si el so és fort. Què li passa quan cau un llibre? Mireu al gràfic quines bandes pugen amb el xiulet i amb la veu.

## Per pensar

- Si treus la classe «Soroll de classe» i tornes a entrenar, què respon la placa quan algú arrossega una cadira?
- La placa no desa el que es diu. Com l'hi demostraries a algú que no se'n refia?

## Per anar més enllà

- Apuja `SEGURIDAD` a 80. Falla menys? Contesta menys?
- Canvia la veu per un instrument i comprova en quina banda sona.
