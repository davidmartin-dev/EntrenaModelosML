# Manual do docente

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../manual-docente.md), vale o orixinal.

EntrenaModelosML permite que o teu alumnado ensine a un ordenador a recoñecer textos, imaxes, sons ou números de sensores. Faino en catro pasos:

1. Reunir exemplos de cada **clase**: «gato» e «can», «saúdo» e «despedida», «si» e «non»...
2. **Adestrar** un modelo con eles.
3. **Probalo** con exemplos novos.
4. **Levalo** a TurboWarp, App Inventor, unha placa ESP32 ou Arduino, Python ou unha páxina web.

Todo ocorre no servidor do centro: as fotos e as voces do alumnado non saen del.

Este manual explica que pode facer o docente. Para velo todo dunha ollada está a [guía visual](visual-guide.md), con capturas de todas as pantallas. Para o alumnado hai unha [guía curta](student-guide.md) que podes repartir, e en [actividades](activities/README.md) tes vinte e dúas actividades de aula preparadas.

## Índice

1. [Entrar](#1-entrar)
2. [Grupos e proxectos](#2-grupos-e-proxectos)
3. [O que fai o alumnado](#3-o-que-fai-o-alumnado)
4. [Seguir o traballo da clase](#4-seguir-o-traballo-da-clase)
5. [Consellos para a aula](#5-consellos-para-a-aula)
6. [Preguntas frecuentes](#6-preguntas-frecuentes)

---

## 1. Entrar

Abre no navegador o enderezo que che dea quen administra a plataforma, por exemplo `https://aula-ml.local`. Na portada, o alumnado entra no seu proxecto. Ti preme **Acceso para docentes** abaixo e entra co teu usuario e o teu contrasinal: a conta créacha quen administra a plataforma.

![Portada](../img/guia/gl/01-portada.webp)

![Acceso para docentes](../img/guia/gl/70-acceso-docentes.webp)

- A primeira vez, cambia o contrasinal con **Cambiar o meu contrasinal**.
- Tras 5 intentos fallidos en 10 minutos, a conta bloquéase un anaco.
- O idioma (castelán, catalán, éuscaro, galego, inglés, alemán, francés, italiano ou portugués), o tema (claro, escuro ou como o sistema) e as cores (monocromo ou en cor) cámbianse abaixo á dereita. O que elixas aí gárdase só nese navegador.
- Con **O meu perfil** elixes o idioma e o estilo por defecto para as túas sesións e para o alumnado dos teus grupos (se alguén elixe outro no pé, úsase o seu).
- No pé están tamén «Acerca de EntrenaModelosML» e os «Termos de uso e privacidade», que convén ler coa clase.

![Estilo «En cor»: cada paso do proxecto ten a súa cor](../img/guia/gl/06-estilo-color.webp)

## 2. Grupos e proxectos

### Grupos

Un grupo é unha clase: «2º ESO B», «Robótica 4º»... Créao escribindo o seu nome en **Grupos** e premendo **+**. Ao elixir un grupo verás os seus proxectos e o seu **código**.

![Grupos e proxectos](../img/guia/gl/71-mis-grupos.webp)

- **O código do grupo** (por exemplo, `WNGBBKQL`) serve para que o alumnado cree os seus propios proxectos desde a portada (*Crear un proxecto novo*). Se se difunde fóra da clase, xera outro co botón das frechas: o anterior deixa de valer.
- **Pechar o grupo**: o botón que hai ao lado fai que o código deixe de crear proxectos, por exemplo cando xa están todos. Os proxectos que hai seguen funcionando e pódese volver abrir.
- Se prefires crear ti todos os proxectos, non deas o código. Quen administra a plataforma pode mesmo quitar ese formulario da portada.

### Proxectos

Cada proxecto ten un **nome**, un **tipo** (textos, imaxes, sons ou números) e un **contrasinal** de polo menos 8 caracteres. O alumnado entra co nome e o contrasinal, sen conta persoal nin correo electrónico.

- **Un proxecto por persoa** se cada alumno fai o seu.
- **Un proxecto por equipo** se traballan en grupo: todos entran co mesmo contrasinal á vez e ven os cambios dos demais.

Para crear un proxecto, enche **Novo proxecto** e preme o botón de crear. As **instrucións** son opcionais. Escríbense en Markdown (títulos con `##`, listas con `1.` ou `-`, **negra** con `**`) e a lapela **Vista previa** mostra como quedarán. O alumnado veas nunha xanela ao entrar e logo co botón **Instrucións**.

![Novo proxecto con instrucións](../img/guia/gl/72-nuevo-proyecto.webp)

O nome de cada proxecto é unha ligazón: ao premela ábrelo e ves o mesmo que o alumnado. As iconas de cada fila son estas. Ao deixar o rato enriba dunha icona aparece o seu nome:

| Icona | Que fai |
| --- | --- |
| Documento | Ver ou escribir as instrucións |
| Lapis | Cambiar o nome |
| Chave | Cambiar o contrasinal. Pecha as sesións abertas: útil se alguén de fóra o coñece |
| Disco | Cambiar a cota de espazo dese proxecto (por defecto, a xeral do centro) |
| Cartafol con frecha | Mover o proxecto a outro grupo (aparece se hai máis dun no centro). Conserva os datos, os modelos e o contrasinal |
| Caixa | Arquivar: o proxecto queda de só lectura e ninguén pode entrar. Pódese restaurar |
| Papeleira | Borrar de todo (só aparece nos proxectos arquivados) |

Na lista hai un buscador e pódese elixir cantos proxectos ver por páxina.

**Importar un proxecto desde un .zip** (abaixo, no grupo) crea un proxecto cos exemplos dun .zip: cada cartafol do .zip é unha clase. Serve para repartir un conxunto de datos preparado ou para recuperar un proxecto exportado noutro curso. O alumnado e o docente poden **exportar** un proxecto a .zip desde a súa páxina de datos.

![Importar un proxecto desde un .zip](../img/guia/gl/73-importar-proyecto.webp)

## 3. O que fai o alumnado

Ao abrir un proxecto ves o mesmo que o teu alumnado. Os catro pasos están arriba.

### Paso 1: Datos

![Clases e exemplos de imaxes](../img/guia/gl/11-datos-imagen.webp)

- **Clases:** créanse á esquerda, renoméanse co lapis e ordénanse coas frechas. Fan falta polo menos dúas, con dous exemplos ou máis cada unha.
- **Exemplos de imaxes:** súbense ficheiros, arrástranse á páxina ou fanse fotos coa **Cámara**. Con **Ráfaga**, fanse 4 fotos por segundo mentres se mantén premido.

  ![Cámara](../img/guia/gl/13-camara.webp)

- **Exemplos de sons:** ficheiros ou o **Micrófono**. Cada segundo gravado é un exemplo. Con **Gravar palabras**, ou marcando **Gardar cada palabra da gravación como un exemplo** antes de subir un ficheiro, cada exemplo é unha palabra enteira: hai que deixar un segundo de silencio entre unha e outra. Convén ter unha clase «fondo» con silencio e ruído da aula.

  ![Clases e exemplos de sons](../img/guia/gl/14-datos-sonido.webp)

- **Exemplos de textos:** escríbense ou péganse frases, unha por liña, ou súbense ficheiros `.txt`.

  ![Clases e exemplos de textos](../img/guia/gl/16-datos-texto.webp)

- **Exemplos de números** (proxectos de tipo *Números (sensores)*): cada exemplo é unha fila de medidas, por exemplo dun acelerómetro. Escríbense ou péganse, unha fila por liña (separadas por comas, punto e coma ou espazos; con punto e coma, a coma é decimal), ou súbense ficheiros `.csv`. A primeira fila fixa cantos números ten cada fila; se o `.csv` trae unha cabeceira, dá nome ás columnas. Os nomes cámbianse co lapis a carón de **Columnas**.

  ![Clases e filas de números](../img/guia/gl/17-datos-numeros.webp)

  Se o `.csv` ten unha columna `clase`, **Importar** reparte cada fila na súa clase. Con placas micro:bit V2, o botón **Rexistrar con micro:bit** (experimental) prepara o programa que mide e crea ese ficheiro: ver [Rexistrar datos con micro:bit V2](microbit.md). **Rexistrar con CyberPi** (experimental) fai o mesmo coa placa de Makeblock e os seus módulos: ver [Rexistrar datos con CyberPi](cyberpi.md). **Rexistrar co kit de Arduino** (experimental) é para a Arduino UNO R4 WiFi cos módulos do kit escolar: ver [Kit de Arduino](arduino-kit.md). **Rexistrar co kit de micro:bit** (experimental) mestura os módulos do seu kit cos sensores da placa: ver [Kit de micro:bit](microbit-kit.md).

- **Mover e borrar:** márcanse exemplos e móvense a outra clase ou mándanse á **Papeleira**. Desde a papeleira pódense restaurar ou borrar de todo.

  ![Papeleira do proxecto](../img/guia/gl/19-papelera.webp)

- **Duplicados:** a plataforma descarta os exemplos repetidos.
- **Privacidade:** as fotos gárdanse sen datos de localización nin de cámara.
- Arriba vese o **espazo usado** do proxecto e a súa cota.

### Paso 2: Xerar modelo

![Xerar modelo](../img/guia/gl/30-generar-modelo.webp)

- O alumnado elixe un **algoritmo**. Os de *Para comezar* funcionan ben con poucos exemplos; os *Avanzados* serven para experimentar ou para as placas. Cada un explica como aprende en **Como aprende?** e na xanela **Saber máis...**

  ![Como aprende?, despregado](../img/guia/gl/31-como-aprende.webp)

- **Amosar opcións avanzadas** ensina máis parámetros: épocas, aumento de datos, exemplos reservados para validar... **Valores por defecto** devólveos ao recomendado.

  ![Opcións avanzadas dunha rede convolucional](../img/guia/gl/33-opciones-avanzadas.webp)

- Antes de adestrar vese canto tardará e cando comezará, segundo a cola do servidor.
- Mentres adestra vese o progreso. Pódese **pausar**, **retomar** ou **cancelar**. Se o servidor se reinicia, o adestramento segue só despois.

  ![Adestrando](../img/guia/gl/34-entrenando.webp)

- Cada adestramento crea un modelo en **Modelos do proxecto**. As iconas de cada fila permiten ver a súa ficha, probalo, descargalo, renomealo ou borralo.

  ![Modelos do proxecto](../img/guia/gl/36-modelos.webp)

- A **ficha** di que tal acerta, medido con exemplos que o modelo non viu ao aprender. Mostra tamén os acertos por clase e a **matriz de confusión**, que di que clases confunde. É un bo punto de partida para falar na clase de por que se equivoca.

  ![Ficha do modelo](../img/guia/gl/40-ficha-modelo.webp)

- Nos proxectos de números, a ficha da **árbore de decisión** debuxa a árbore: as preguntas que lle fai a cada fila ata chegar a unha clase. As árbores e os bosques mostran tamén a **importancia de cada columna**, canto a usou o modelo para decidir. É a forma máis directa de ver por dentro como decide un modelo (ver a [actividade 4](activities/04-movement-sensors.md)).

  ![Árbore de decisión na ficha](../img/guia/gl/41-ficha-arbol.webp)

#### Como decide o modelo

A ficha debuxa o modelo por dentro. Nos de números sae só; nos demais, preme **Debuxar o modelo**.

| Debuxo | Modelos | Que mirar |
| --- | --- | --- |
| **Árbore** | Árbore de decisión | Que pregunta fai primeiro e onde se mesturan as clases |
| **Bosque** | Bosque aleatorio | En que árbores non hai acordo. Preme unha para vela grande |
| **Rede neuronal** | Rede pequena | Que medidas pesan máis. A liña descontinua resta |
| **Mapa de zonas** | Todos os de números | Que filas están preto dunha fronteira |
| **Palabras** | Bayes e regresión | Se hai palabras que non deberían importar |
| **Son medio** | Todos os de son | Se as clases se distinguen á vista |
| **Como está feito** | Todos | Que entra, en que se converte, como decide e que responde. Se hai unha rede, as súas capas |

- **Como está feito** ensina as cifras do modelo (pesos, capas, exemplos gardados). Os debuxos das súas tarxetas son inventados. Se o modelo non se pode ler, por exemplo porque se quitou o seu algoritmo, sae o modelo teórico, sen cifras.
- **Segue o camiño dunha fila** sinala por onde pasa e explica cada paso.
- **Máis detalle** engade porcentaxes, pesos e a conta dunha neurona, para Bacharelato.
- **Descargar o debuxo** dá un ficheiro SVG para un informe ou unha presentación. Non perde calidade ao amplialo.
- Os puntos son filas do proxecto que xa estaban ao adestrar. Se as borras despois, deixan de saír.

![Rede neuronal coa conta dunha neurona](../img/guia/gl/43-red-neuronal.webp)

![Mapa de zonas dunha árbore](../img/guia/gl/44-mapa-zonas.webp)

![Como está feito un modelo de imaxes](../img/guia/gl/48-como-esta-hecho.webp)

Os demais debuxos están na [guía visual](visual-guide.md#como-decide-o-modelo).

En **Probas**, o botón **Por que?** de cada resultado segue o camiño desa fila. Con texto, son ou fotos, ensina que palabra, momento ou parte decide. Serve para descubrir trampas, como un modelo que mira o fondo da foto. Nada disto se garda no servidor.

![Por que?, cunha foto](../img/guia/gl/56-porque-imagen.webp)

### Paso 3: Probas

Aquí compróbase o modelo con exemplos novos: ficheiros, a cámara (foto a foto ou en vivo), o micrófono (un segundo ou en continuo) ou frases escritas, que tamén se poden probar mentres se escribe. O que se proba non se garda no proxecto.

![Probas cunha imaxe](../img/guia/gl/51-pruebas-imagen.webp)

![Probas con texto](../img/guia/gl/50-pruebas-texto.webp)

Nos proxectos de números escríbense filas novas (con varias liñas próbase cada unha) ou súbese un `.csv`. Se o `.csv` ten unha columna «clase», como o que garda unha micro:bit, cóntanse os acertos de cada clase e móstranse as filas que falla.

![Probas con filas de números](../img/guia/gl/57-pruebas-csv.webp)

Con **Comparar con outro modelo** próbanse dous modelos coas mesmas entradas, por exemplo dous algoritmos, ou o mesmo antes e despois de engadir exemplos.

![Comparar dous modelos](../img/guia/gl/54-comparar-modelos.webp)

Fíxate na porcentaxe, non só na clase gañadora. Se o modelo acerta pero con pouca seguridade (por exemplo, un 44 %), pregunta á clase por que: hai entre os exemplos fotos parecidas a esta, coa mesma luz e o mesmo encadre?

### Paso 4: Descargas

O modelo funciona fóra da plataforma e sen conexión.

![Descargas](../img/guia/gl/60-descargas.webp)

| Destino | Para que |
| --- | --- |
| TurboWarp | Extensión con bloques («clase recoñecida», «confianza»...) e un proxecto de exemplo |
| App Inventor | Extensión `.aix` e unha app de exemplo `.aia` para o móbil |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Proxecto de Arduino para cargar na placa (só os modelos que caben; por exemplo, MobileNet 96 para imaxes) |
| MicroPython | Módulo de Python para ESP32 ou Raspberry Pi Pico con MicroPython, que se carga con Thonny (números, e texto con *conta de palabras* ou *palabras importantes*) |
| micro:bit V2, CyberPi e kits escolares | Experimentais. Programa para a placa co modelo dentro. Saen se a administración instalou o seu módulo: ver [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit de Arduino](arduino-kit.md) e [kit de micro:bit](microbit-kit.md) |
| Libraría Python 3 | Para un programa no ordenador ou nunha Raspberry Pi |
| Páxina web (HTML) | Unha páxina que se abre con dobre clic e proba o modelo coa cámara, o micrófono ou o teclado |

Cada destino ten un botón **Instrucións** cos pasos para usalo. As descargas levan un `LEEME.md` cun resumo técnico do modelo.

![Instrucións de TurboWarp](../img/guia/gl/61-descargas-instrucciones.webp)

## 4. Seguir o traballo da clase

**Panel** (arriba) resume os teus grupos. Actualízase só:

- a cola de adestramentos dos teus proxectos, con pausar, retomar e cancelar;
- os proxectos con alumnado conectado agora e a actividade recente;
- os proxectos sen actividade en 14 días e os que máis ocupan.

![Panel de seguimento](../img/guia/gl/78-panel-docente.webp)

Desde **Os meus grupos** podes abrir calquera proxecto para axudar ou revisar. Ves os modelos coas súas fichas e quen os adestrou (*docente* ou *alumnado*).

![Un proxecto aberto polo docente](../img/guia/gl/79-proyecto-docente.webp)

### Se es director ou directora do centro

Cando o servidor dá servizo a varios centros, cada centro ten unha conta de dirección. Con ela ves ademais **O meu centro** no menú:

- **Contas e proxectos**: dás de alta aos docentes do centro, restableceslles o contrasinal ou desactivas a súa conta, e ves todos os proxectos do centro.
- **Módulos e exportadores**: podes deshabilitar no teu centro algoritmos ou descargas que non queirades usar (por exemplo, os experimentais). Instalalos ou quitalos é cousa de quen administra o servidor.
- **Caducidade e cotas**: cantos días sen uso esperan os proxectos antes de arquivarse e borrarse, e canto espazo usa o centro.
- **Copias do centro**: unha copia cos datos do centro para descargala e gardala.
- **Auditoría**: quen fixo que e cando no teu centro.

O **Panel** e **Os meus grupos** ensínanche todo o centro. Ninguén doutro centro ve nada do teu, nin ti do seu. O alumnado entra igual que sempre; dous centros poden ter proxectos co mesmo nome.

![O meu centro, vista da dirección](../img/guia/gl/81-centro-cuentas.webp)

## 5. Consellos para a aula

- **Comeza por textos.** Adéstrase en segundos e enténdese axiña que é un exemplo. Despois, imaxes; os sons son o máis difícil.
- **Poucas clases e ben distintas** ao principio: 2 ou 3. Logo, engadir unha clase parecida a outra é un bo experimento.
- **Variedade antes que cantidade.** Vinte fotos con fondos, luces e ángulos distintos valen máis que cen iguais. O mesmo con voces e frases.
- **Unha clase «nada» ou «fondo».** Para a cámara (a mesa baleira) e o micrófono (silencio e ruído da aula), para que o modelo saiba cando non hai nada que recoñecer.
- **Probar co que non se viu.** En *Probas*, usa sempre exemplos novos ou doutra persoa. A ficha xa mide con exemplos reservados, pero ver o fallo en directo ensina máis.
- **Falade dos nesgos.** Se todas as fotos de «gato» son dun gato negro, que pasa cun gato branco? Se só unha persoa grava as ordes de voz, funciona con outra?
- **A cola é compartida.** Con 30 proxectos adestrando á vez, cada un espera a súa quenda. A estimación de tempo xa o ten en conta. Para moitas imaxes, «k veciños» é case instantáneo se antes se adestrou con MobileNet.
- **Privacidade.** Evita fotos de caras do alumnado se non son necesarias. Arquiva ou borra os proxectos ao rematar o curso; a plataforma pode facelo soa se quen a administra activa a caducidade.

## 6. Preguntas frecuentes

**O alumnado non lembra o contrasinal do proxecto.** Cámbiao coa icona da chave e dállo de novo.

**A cámara ou o micrófono non funcionan.** O enderezo debe comezar por `https://`. O navegador pide permiso a primeira vez: se se denegou, cámbiase no cadeado da barra de enderezos.

**Un adestramento leva moito «na cola».** Mira a cola no **Panel**: hai outros proxectos diante. Se non avanza nada, avisa a quen administra o servidor.

**«Para adestrar fan falta polo menos dúas clases con 2 exemplos».** Unha clase baleira ou cun só exemplo non conta.

**O modelo acerta moito na ficha pero falla en Probas.** Adoita ser falta de variedade: os exemplos de proba son distintos dos de adestramento (outra luz, outro fondo, outra voz). Engade exemplos así e volve adestrar.

**Non aparece a descarga para a placa.** Ese algoritmo non cabe nela, ou o módulo desa placa non está instalado. Para as placas ESP32, adestra imaxes con *MobileNet 96 px* ou coa *rede convolucional pequena*, e sons co *recoñecedor de sons (espectrograma)* ou a *pegada do son*. O Arduino UNO R4 admite os modelos de números e os de texto con *conta de palabras* ou *palabras importantes*. As placas da aula (micro:bit V2 e os kits) teñen o seu propio algoritmo.

**«Non queda espazo no proxecto».** Baleira a papeleira do proxecto ou borra modelos que non uses. Tamén podes subir a súa cota coa icona do disco.

**Pódese usar na casa?** Só se o servidor está aberto a internet. Decídeo o centro (ver [a instalación](installation.md#abrir-a-plataforma-fóra-do-centro-nat-e-https)).
