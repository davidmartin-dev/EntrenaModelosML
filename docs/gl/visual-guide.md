# Guía visual

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../guia-visual.md), vale o orixinal.

Todas as pantallas de EntrenaModelosML, na orde en que se usan e agrupadas por quen pode velas. Cada captura leva un comentario breve; o detalle está no [manual do docente](teacher-manual.md), na [guía do alumnado](student-guide.md) e no [panel de administración](administration.md).

## Quen ve cada parte

| Parte | Alumnado | Docente | Dirección | Administración |
| --- | :-: | :-: | :-: | :-: |
| [1. Pantallas sen entrar](#1-pantallas-sen-entrar) | ✓ | ✓ | ✓ | ✓ |
| [2. O proxecto: datos, modelo, probas e descargas](#2-o-proxecto) | ✓ (o seu) | ✓ (os dos seus grupos) | ✓ (os do seu centro) | ✓ (todos) |
| [3. Docente: panel, grupos e proxectos](#3-docente) | | ✓ | ✓ | ✓ |
| [4. Dirección: O meu centro](#4-dirección) | | | ✓ | ✓ (desde *Centros*) |
| [5. Administración](#5-administración) | | | | ✓ |

O alumnado entra co nome e o contrasinal do seu proxecto, sen conta nin correo. Os demais entran con usuario e contrasinal desde **Acceso para docentes**.

Os centros, as persoas e os proxectos das capturas son inventados. Os nomes das clases («margarita», «andando»...) escríbeos cada proxecto, así que non cambian co idioma.

## 1. Pantallas sen entrar

### Portada

Á esquerda éntrase nun proxecto que xa existe. Á dereita créase un novo co código que dá o docente; quen administra pode quitar ese formulario. A ligazón a **Acceso para docentes** está debaixo.

![Portada](../img/guia/gl/01-portada.webp)

### Crear un proxecto co código do grupo

O código une o proxecto ao grupo do docente. Hai que elixir que se vai recoñecer (textos, imaxes, sons ou números), e iso xa non se pode cambiar. Convén apuntar o nome e o contrasinal: sen eles non se pode volver entrar.

![Crear un proxecto novo](../img/guia/gl/05-crear-proyecto.webp)

### Pé de páxina: idioma, tema e cores

Está en todas as pantallas. O que se elixe aquí gárdase só nese navegador e manda sobre o perfil do docente.

![Pé de páxina](../img/guia/gl/02-pie.webp)

Así queda o estilo **En cor**, no que cada paso ten a súa cor, co tema claro e co escuro:

![Estilo en cor co tema claro](../img/guia/gl/06-estilo-color.webp)

![Estilo en cor co tema escuro](../img/guia/gl/07-estilo-oscuro.webp)

### Acerca de e Termos de uso

![Acerca de EntrenaModelosML](../img/guia/gl/03-acerca.webp)

Os termos din que se garda, onde e durante canto tempo. É unha boa lectura para facer na clase antes de comezar.

![Termos de uso e privacidade](../img/guia/gl/04-terminos.webp)

## 2. O proxecto

O que segue veo o alumnado no seu proxecto. O docente, a dirección e a administración ven o mesmo ao abrilo. Arriba están sempre os catro pasos e pódese ir e volver entre eles.

### Instrucións do docente

Saen soas a primeira vez que se entra. Despois ábrense co botón **Instrucións**.

![Instrucións do proxecto](../img/guia/gl/10-instrucciones.webp)

### Paso 1. Datos

#### Imaxes

As clases están á esquerda, co seu número de exemplos. Á dereita, os exemplos da clase elixida. Arriba, o espazo usado e os botóns para importar un .zip, exportar o proxecto e abrir a papeleira. A franxa amarela dá consellos segundo os datos que haxa.

![Clases e exemplos de imaxes](../img/guia/gl/11-datos-imagen.webp)

Ao marcar exemplos actívanse os botóns para movelos a outra clase ou mandalos á papeleira. Tamén se poden arrastrar ata outra clase.

![Exemplos marcados para mover ou tirar](../img/guia/gl/12-seleccionar-mover.webp)

**Cámara** abre esta xanela. **Facer foto** fai unha; con **Ráfaga** fanse catro por segundo mentres se mantén premido.

![Capturar fotos coa cámara](../img/guia/gl/13-camara.webp)

#### Sons

Cada exemplo dura un segundo e escóitase co seu botón ▶. Unha gravación longa córtase en anacos dun segundo ou, se se marca a casa, nun por palabra.

![Clases e exemplos de sons](../img/guia/gl/14-datos-sonido.webp)

![Gravar co micrófono](../img/guia/gl/15-microfono.webp)

#### Textos

Escríbese ou pégase unha frase por liña, ou súbese un ficheiro .txt ou .csv. As frases repetidas descártanse.

![Clases e exemplos de textos](../img/guia/gl/16-datos-texto.webp)

#### Números (sensores)

Cada exemplo é unha fila de medidas. A primeira fila fixa cantas columnas hai. Os nomes das columnas cámbianse co lapis.

![Clases e filas de números](../img/guia/gl/17-datos-numeros.webp)

![Nomes das columnas](../img/guia/gl/18-columnas.webp)

### Capturar datos con placas

Os proxectos de números teñen catro botóns máis, un por cada placa: **micro:bit V2**, **CyberPi**, **kit de Arduino** e **kit de micro:bit**. Todos son experimentais. O camiño é sempre o mesmo:

1. Créanse as clases no proxecto.
2. Elíxense os sensores e descárgase o programa para a placa.
3. A placa mide unha fila por segundo e ponlle a clase que se elixa.
4. Gárdase un ficheiro CSV e súbese con **Importar**. Cada fila vai soa á súa clase.

![Botóns das placas nun proxecto de números](../img/guia/gl/20-botones-placas.webp)

**micro:bit V2.** Cunha soa placa, as filas gárdanse na súa memoria. Debaixo dos sensores vese que columnas terá cada fila. Máis en [micro:bit V2](microbit.md).

![Rexistrar cunha micro:bit](../img/guia/gl/21-microbit-una-placa.webp)

Con dúas placas, unha mide e envía por radio e a outra, conectada ao ordenador, garda. Así pódense usar tamén os botóns A e B como datos. O grupo de radio debe ser distinto en cada parella da clase.

![Rexistrar con dúas micro:bit por radio](../img/guia/gl/22-microbit-dos-placas.webp)

**CyberPi.** Serve con calquera combinación de sensores da placa, módulos mBuild, cámara e mBot2. Se hai varios módulos iguais, dise cantos. Máis en [CyberPi](cyberpi.md).

![Rexistrar con CyberPi](../img/guia/gl/23-cyberpi.webp)

**Kit de Arduino UNO R4 WiFi.** A carón de cada sensor lese en que porto vai. A descarga trae o programa, o lector e unha páxina coas conexións. Máis en [kit de Arduino](arduino-kit.md).

![Rexistrar co kit de Arduino](../img/guia/gl/24-kit-arduino.webp)

**Kit de micro:bit.** Mestura os módulos do kit cos sensores da propia placa e reparte os pins. Máis en [kit de micro:bit](microbit-kit.md).

![Rexistrar co kit de micro:bit](../img/guia/gl/26-kit-microbit.webp)

A páxina **conexiones.html** que vén na descarga dos kits di onde se conecta cada módulo e que pasos seguir:

![Conexións do kit](../img/guia/gl/27-conexiones.webp)

E **lector.html** recibe as filas polo cable USB, debuxa as medidas en directo e garda o CSV. Ábrese con Chrome ou Edge. Nesta captura, a placa é simulada.

![Lector de datos da placa](../img/guia/gl/25-lector-placa.webp)

### Papeleira

O que se tira deixa de usarse para adestrar, pero non se borra: pódese restaurar á súa clase. **Borrar definitivamente** e baleirar a papeleira non teñen volta atrás. A papeleira tamén ocupa espazo do proxecto.

![Papeleira do proxecto](../img/guia/gl/19-papelera.webp)

### Paso 2. Xerar modelo

Á esquerda, os datos que se van usar. No centro, os algoritmos para ese tipo de datos, co seu nivel: *Para comezar* ou *Avanzado*. Debaixo do formulario lese canto tardará e cando comezará. Ao final da páxina están os modelos xa adestrados.

![Xerar modelo](../img/guia/gl/30-generar-modelo.webp)

**Como aprende?** desprégase no algoritmo elixido e explícao en dúas frases:

![Como aprende?, despregado](../img/guia/gl/31-como-aprende.webp)

**Saber máis...** abre a explicación completa, con consellos sobre cando usalo:

![Xanela «Saber máis...»](../img/guia/gl/32-saber-mas.webp)

**Amosar opcións avanzadas** engade os parámetros do algoritmo. Cada un leva a súa explicación. Con **Valores por defecto** vólvese ao recomendado.

![Opcións avanzadas dunha rede convolucional](../img/guia/gl/33-opciones-avanzadas.webp)

#### Mentres adestra

Pódese pechar a páxina: o adestramento segue no servidor. Os dous botóns son pausar e cancelar.

![Adestrando](../img/guia/gl/34-entrenando.webp)

![Adestramento en pausa](../img/guia/gl/35-en-pausa.webp)

#### Modelos do proxecto

Cada adestramento crea un modelo novo e non borra os anteriores. As iconas de cada fila son: ver a ficha, probar, descargar, renomear e borrar.

![Modelos do proxecto](../img/guia/gl/36-modelos.webp)

**Adestramentos recentes** garda tamén os que se cancelaron ou fallaron.

![Adestramentos recentes](../img/guia/gl/37-historial.webp)

### A ficha do modelo

Os acertos están medidos con exemplos que o modelo non viu ao aprender. Na matriz de confusión, cada fila é a clase real e cada columna, o que respondeu: fóra da diagonal están os erros. Ao final hai un cadro para escribir notas.

![Ficha dun modelo de imaxes](../img/guia/gl/40-ficha-modelo.webp)

#### Como decide o modelo

Os debuxos cambian segundo o algoritmo. Nos modelos de números saen sós; nos demais hai que premer **Debuxar o modelo**. Todos se descargan en SVG para usalos nun traballo.

**Árbore.** Cada caixa é unha pregunta sobre unha medida. Ao elixir unha fila márcase o seu camiño e explícase cada paso.

![Árbore de decisión co camiño dunha fila](../img/guia/gl/41-ficha-arbol.webp)

**Importancia de cada columna.** Canto usou o modelo cada medida. Unha columna cun 0 % non lle serviu.

![Importancia de cada columna](../img/guia/gl/49-importancia-columnas.webp)

**Bosque.** Moitas árbores pequenas que votan. Ao premer unha vese en grande.

![Bosque aleatorio](../img/guia/gl/42-ficha-bosque.webp)

**Rede neuronal.** As liñas grosas pesan máis e as descontinuas restan. Con **Máis detalle** vese a conta completa dunha neurona, pensada para Bacharelato.

![Rede neuronal coa conta dunha neurona](../img/guia/gl/43-red-neuronal.webp)

**Mapa de zonas.** A cor di que respondería o modelo en cada punto. Preto dunha fronteira, un cambio pequeno cambia a resposta. Elíxense as dúas medidas que se queren cruzar.

![Mapa de zonas dunha árbore](../img/guia/gl/44-mapa-zonas.webp)

No modelo de veciños, o mapa ensina ademais as filas máis parecidas á que se proba:

![Mapa de zonas dos veciños máis próximos](../img/guia/gl/45-vecinos.webp)

**Palabras.** As que máis empuxan cara a cada clase. Se sae algunha que non debería importar, faltan exemplos variados.

![Palabras máis importantes de cada clase](../img/guia/gl/46-palabras.webp)

**Son medio.** A media das gravacións de cada clase. Canto máis distintos sexan os debuxos, máis doado o ten o modelo.

![Son medio de cada clase](../img/guia/gl/47-sonido-medio.webp)

**Como está feito.** Está en todos os modelos: que entra, en que números se converte, como decide e que responde. Se hai unha rede, ensina as súas capas.

![Como está feito un modelo de imaxes](../img/guia/gl/48-como-esta-hecho.webp)

### Paso 3. Probas

Próbase con exemplos novos, que non se gardan no proxecto.

![Probas con frases](../img/guia/gl/50-pruebas-texto.webp)

![Probas cunha foto](../img/guia/gl/51-pruebas-imagen.webp)

Coa cámara pódese probar foto a foto ou **en vivo**:

![Probas coa cámara en vivo](../img/guia/gl/52-camara-en-vivo.webp)

![Probas con sons](../img/guia/gl/53-pruebas-sonido.webp)

Nos proxectos de números, un CSV coa columna «clase» dá os acertos de cada clase e, debaixo, as filas que falla:

![Probas cun ficheiro CSV](../img/guia/gl/57-pruebas-csv.webp)

#### Comparar dous modelos

Os dous reciben o mesmo. Neste exemplo non están de acordo: un ve un xirasol e o outro, unha margarida. É un bo momento para preguntar por que.

![Comparar dous modelos](../img/guia/gl/54-comparar-modelos.webp)

#### Por que?

O botón **Por que?** de cada resultado ensina que pesou na resposta: as palabras dunha frase, as partes dunha foto, os momentos dun son ou o camiño dunha fila.

![Por que?, cunha frase](../img/guia/gl/55-porque-texto.webp)

![Por que?, cunha foto](../img/guia/gl/56-porque-imagen.webp)

### Paso 4. Descargas

Elíxese o modelo e aparece unha tarxeta por cada sitio ao que se pode levar. Só saen os que admiten ese algoritmo.

![Descargas dun modelo de textos](../img/guia/gl/60-descargas.webp)

**Instrucións** explica como usar cada descarga:

![Instrucións para TurboWarp](../img/guia/gl/61-descargas-instrucciones.webp)

As descargas para as placas da aula saen cando o modelo se adestra co algoritmo desa placa:

![Descargas dun modelo para o kit de Arduino](../img/guia/gl/62-descargas-placas.webp)

Co modelo na placa, a súa páxina di que clase recoñece en cada momento. Nesta captura, a placa é simulada.

![Páxina que ensina o que recoñece a placa](../img/guia/gl/65-placa-reconoce.webp)

![Descarga para micro:bit V2](../img/guia/gl/64-descarga-microbit.webp)

A **páxina web** é un só ficheiro que se abre con dobre clic e funciona sen internet:

![Páxina web descargada](../img/guia/gl/63-pagina-html.webp)

## 3. Docente

### Entrar

As contas créaas a administración ou a dirección. Se hai unha versión nova da plataforma, avísase nesta páxina.

![Acceso para docentes](../img/guia/gl/70-acceso-docentes.webp)

### Panel de seguimento

É o panel principal. Arriba, a cola de adestramentos, con botóns para pausar e cancelar. Debaixo, cantos proxectos hai abertos, a actividade recente, os que levan dúas semanas sen usarse e os que máis ocupan. Actualízase só.

![Panel de seguimento do docente](../img/guia/gl/78-panel-docente.webp)

### Os meus grupos

Ao elixir un grupo vense os seus proxectos. A carón do **código** hai dous botóns: cambialo por outro e pechar o grupo a proxectos novos. O proxecto riscado está arquivado.

![Os meus grupos](../img/guia/gl/71-mis-grupos.webp)

![Novo proxecto con instrucións](../img/guia/gl/72-nuevo-proyecto.webp)

Un .zip cun cartafol por clase, ou un exportado doutro proxecto, convértese nun proxecto novo:

![Importar un proxecto desde un .zip](../img/guia/gl/73-importar-proyecto.webp)

As iconas de cada fila abren xanelas como estas:

![Ver e editar as instrucións](../img/guia/gl/74-editar-instrucciones.webp)

![Mover un proxecto a outro grupo](../img/guia/gl/75-mover-proyecto.webp)

![Cambiar a cota dun proxecto](../img/guia/gl/76-cuota-proyecto.webp)

### O meu perfil

O idioma e o estilo que se elixen aquí úsanse tamén nos proxectos dos seus grupos.

![O meu perfil](../img/guia/gl/77-perfil.webp)

### Un proxecto aberto polo docente

É igual que o do alumnado, coa ligazón **Os meus grupos** para volver.

![Un proxecto visto polo docente](../img/guia/gl/79-proyecto-docente.webp)

## 4. Dirección

A conta de dirección xestiona un centro. Ten todo o do docente, pero cos grupos e proxectos de todo o seu centro, e ademais **O meu centro**.

### Panel do centro

![Panel de seguimento da dirección](../img/guia/gl/80-direccion-panel.webp)

### O meu centro: contas e proxectos

Aquí dáse de alta aos docentes, cámbiaselles o contrasinal e desactívanse contas.

![Contas e proxectos do centro](../img/guia/gl/81-centro-cuentas.webp)

### O meu centro: módulos e exportadores

O que se deshabilita desaparece dos proxectos do centro. Instalar ou quitar módulos é cousa da administración.

![Módulos e exportadores do centro](../img/guia/gl/82-centro-modulos.webp)

### O meu centro: caducidade e cotas

![Caducidade e cotas do centro](../img/guia/gl/83-centro-caducidad.webp)

### O meu centro: copias

![Copias do centro](../img/guia/gl/84-centro-copias.webp)

### O meu centro: auditoría

Quen fixo que e cando, só do seu centro.

![Auditoría do centro](../img/guia/gl/85-centro-auditoria.webp)

## 5. Administración

### Primeiro arranque

Só se ve unha vez, ao abrir a plataforma acabada de instalar.

![Crear a conta de administración](../img/guia/gl/90-instalacion.webp)

### Panel de toda a instalación

Engade os accesos fallidos e o disco do servidor. Con máis dun centro, o selector de arriba ensina todos ou un.

![Panel de seguimento da administración](../img/guia/gl/91-admin-panel.webp)

### Contas e proxectos

![Contas e proxectos de toda a instalación](../img/guia/gl/92-admin-cuentas.webp)

### Centros

Desde aquí éntrase na vista de cada centro, a mesma que ve a súa dirección. Cun só centro, a plataforma non ensina ningún selector.

![Centros](../img/guia/gl/93-admin-centros.webp)

![Cotas dun centro](../img/guia/gl/94-admin-cuotas.webp)

### Módulos

Os algoritmos e os exportadores instálanse subindo un .zip. Un algoritmo próbase antes de habilitarse.

![Instalar módulos e lista de algoritmos](../img/guia/gl/95-admin-modulos.webp)

Se a un lle faltan paquetes de Python, dío en laranxa e ofrece un botón para instalalos:

![Exportadores](../img/guia/gl/96-admin-exportadores.webp)

### Servidor

Uso do procesador, a memoria e o disco, traballadores en marcha e perfil de recursos. O número de traballadores aplícase ao reiniciar o servizo.

![Estado do servidor e perfil de recursos](../img/guia/gl/97-admin-servidor.webp)

### Caducidade

Vén desactivada. **Ver a que proxectos afecta** ensina a lista antes de gardar.

![Caducidade dos proxectos](../img/guia/gl/98-admin-caducidad.webp)

### Copias de seguridade

Restáuranse desde a consola do servidor, coa orde que aparece ao final.

![Copias de seguridade](../img/guia/gl/99-admin-copias.webp)

### Base de datos

![Migrar a MySQL ou MariaDB](../img/guia/gl/100-admin-bd.webp)

### Auditoría

Con filtros por perfil, usuario, centro, grupo, módulo, actividade e datas.

![Auditoría de toda a instalación](../img/guia/gl/101-admin-auditoria.webp)

---

Capturas feitas coa versión 2.1.2 e datos de exemplo. As fotos de flores son de «flower_photos» (TensorFlow), con licenza [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); as das probas son de [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) e [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Os autores das demais están no ficheiro `CREDITOS.txt` do conxunto de exemplo. Os sons son de «Speech Commands» (Google, CC BY 4.0).
