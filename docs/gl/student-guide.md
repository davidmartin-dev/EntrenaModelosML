# Guía rápida para o alumnado

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../guia-alumnado.md), vale o orixinal.

Vas ensinar a un ordenador a recoñecer cousas: frases, fotos, sons ou medidas de sensores. Non se programa: dánselle **exemplos** e aprende deles. A iso que aprende chamámoslle **modelo**.

Na [guía visual](visual-guide.md#2-o-proxecto) podes ver todas as pantallas.

## Entrar

1. Abre no navegador o enderezo que che dea o teu docente.
2. En **Entrar no meu proxecto**, escribe o nome do proxecto e o seu contrasinal. Non importan as maiúsculas nin os acentos do nome.
3. Se o teu docente che deu un **código de grupo**, podes crear o teu propio proxecto en **Crear un proxecto novo**. Apunta ben o nome e o contrasinal: sen eles non poderás volver entrar.

![Entrar no proxecto](../img/guia/gl/01-portada.webp)

Ao entrar verás as instrucións do teu docente. Podes volver lelas co botón **Instrucións**.

## Os catro pasos

Arriba tes sempre os catro pasos. Podes ir e volver entre eles cando queiras.

### 1. Datos: reúne exemplos

![Clases e exemplos](../img/guia/gl/11-datos-imagen.webp)

- Crea unha **clase** por cada cousa que queiras recoñecer: «pedra», «papel», «tesoira». Fan falta polo menos dúas.
- Engade **exemplos** a cada clase:
  - nas imaxes, fotos coa **Cámara** ou ficheiros;
  - nos sons, gravacións co **Micrófono** (cada segundo é un exemplo; con **Gravar palabras**, cada palabra);
  - nos textos, frases, unha por liña;
  - nos números, filas de medidas (por exemplo, dun sensor), unha por liña, ou un ficheiro `.csv`. Todas as filas deben ter os mesmos números, na mesma orde.
- O que non sirva, márcao e mándao á **Papeleira**. Desde alí pódese recuperar.

> **O truco:** busca variedade. Fotos con fondos, luces e posicións distintas; voces distintas; frases curtas e longas. Se queres que recoñeza cando non hai nada, crea unha clase «nada» ou «fondo».

### 2. Xerar modelo: adestra

![Xerar modelo](../img/guia/gl/30-generar-modelo.webp)

1. Elixe un algoritmo. Comeza por un de **Para comezar**. En **Como aprende?** explícache que fai.
2. Preme **Adestrar**. Verás canto falta; se hai outros proxectos adestrando, esperarás a túa quenda.
3. Ao rematar aparece o teu modelo en **Modelos do proxecto**. Abre a súa **ficha** (a icona das barras) para ver que tal acerta, que clases confunde e como decide.

### 3. Probas: aprendeuno?

![Probas](../img/guia/gl/51-pruebas-imagen.webp)

Proba con exemplos **novos**, que o modelo non vise: unha foto distinta, outra voz, unha frase inventada, unha fila medida de novo. Mira a clase que elixe e o seguro que está (a porcentaxe).

- Se se equivoca, volve a **1. Datos**, engade exemplos parecidos aos que falla e adestra outra vez.
- Preme **Por que?** para ver que palabra, momento, parte da foto ou medida decidiu. Comproba se se fixa no que debe.
- Con **Comparar con outro modelo** podes ver se o modelo novo é mellor que o anterior.

O que probas aquí non se garda no proxecto.

### 4. Descargas: lévao

Elixe o modelo e descárgao para o que vaias usar: **TurboWarp**, **App Inventor**, unha **placa** (ESP32, Arduino, micro:bit ou CyberPi), **MicroPython**, **Python** ou unha **páxina web**. O botón **Instrucións** diche como usalo. Funciona sen internet.

![Descargas](../img/guia/gl/60-descargas.webp)

## Se algo non vai

| Que pasa | Que facer |
| --- | --- |
| «Nome ou contrasinal incorrectos» | Revisa o nome do proxecto. Se non lembras o contrasinal, pídelle ao teu docente que o cambie |
| A cámara ou o micrófono non se acenden | Preme o cadeado da barra de enderezos e permite a cámara ou o micrófono |
| Non me deixa adestrar | Fan falta dúas clases con 2 exemplos ou máis cada unha |
| Tarda moito | Hai outros adestramentos diante. Mentres, podes seguir engadindo exemplos |
| Acerta pouco | Máis variedade nos exemplos, clases máis distintas entre si, ou proba outro algoritmo |
