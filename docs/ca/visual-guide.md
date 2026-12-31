# Guia visual

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../guia-visual.md), val l'original.

Totes les pantalles d'EntrenaModelosML, en l'ordre en què es fan servir i agrupades per qui les pot veure. Cada captura porta un comentari breu; el detall és al [manual del docent](teacher-manual.md), a la [guia de l'alumnat](student-guide.md) i al [tauler d'administració](administration.md).

## Qui veu cada part

| Part | Alumnat | Docent | Direcció | Administració |
| --- | :-: | :-: | :-: | :-: |
| [1. Pantalles sense entrar](#1-pantalles-sense-entrar) | ✓ | ✓ | ✓ | ✓ |
| [2. El projecte: dades, model, proves i baixades](#2-el-projecte) | ✓ (el seu) | ✓ (els dels seus grups) | ✓ (els del seu centre) | ✓ (tots) |
| [3. Docent: tauler, grups i projectes](#3-docent) | | ✓ | ✓ | ✓ |
| [4. Direcció: El meu centre](#4-direcció) | | | ✓ | ✓ (des de *Centres*) |
| [5. Administració](#5-administració) | | | | ✓ |

L'alumnat entra amb el nom i la contrasenya del seu projecte, sense compte ni correu. La resta entren amb usuari i contrasenya des d'**Accés per a docents**.

Els centres, les persones i els projectes de les captures són inventats. Els noms de les classes («margarita», «andando»...) els escriu cada projecte, i per això no canvien amb l'idioma.

## 1. Pantalles sense entrar

### Portada

A l'esquerra s'entra en un projecte que ja existeix. A la dreta se'n crea un de nou amb el codi que dona el docent; qui administra pot treure aquest formulari. L'enllaç a **Accés per a docents** és a sota.

![Portada](../img/guia/ca/01-portada.webp)

### Crear un projecte amb el codi del grup

El codi uneix el projecte al grup del docent. Cal triar què es reconeixerà (textos, imatges, sons o nombres), i això ja no es pot canviar. Convé apuntar el nom i la contrasenya: sense això no s'hi pot tornar a entrar.

![Crear un projecte nou](../img/guia/ca/05-crear-proyecto.webp)

### Peu de pàgina: idioma, tema i colors

És a totes les pantalles. El que es tria aquí es desa només en aquest navegador i mana sobre el perfil del docent.

![Peu de pàgina](../img/guia/ca/02-pie.webp)

Així queda l'estil **En color**, en què cada pas té el seu color, amb el tema clar i amb el fosc:

![Estil en color amb el tema clar](../img/guia/ca/06-estilo-color.webp)

![Estil en color amb el tema fosc](../img/guia/ca/07-estilo-oscuro.webp)

### Quant a i Termes d'ús

![Quant a EntrenaModelosML](../img/guia/ca/03-acerca.webp)

Els termes diuen què es desa, on i durant quant de temps. És una bona lectura per fer a classe abans de començar.

![Termes d'ús i privacitat](../img/guia/ca/04-terminos.webp)

## 2. El projecte

El que ve a continuació ho veu l'alumnat al seu projecte. El docent, la direcció i l'administració veuen el mateix quan l'obren. A dalt hi ha sempre els quatre passos i es pot anar i tornar entre ells.

### Instruccions del docent

Surten soles la primera vegada que s'entra. Després s'obren amb el botó **Instruccions**.

![Instruccions del projecte](../img/guia/ca/10-instrucciones.webp)

### Pas 1. Dades

#### Imatges

Les classes són a l'esquerra, amb el nombre d'exemples. A la dreta, els exemples de la classe triada. A dalt, l'espai usat i els botons per importar un .zip, exportar el projecte i obrir la paperera. La franja groga dona consells segons les dades que hi hagi.

![Classes i exemples d'imatges](../img/guia/ca/11-datos-imagen.webp)

En marcar exemples s'activen els botons per moure'ls a una altra classe o enviar-los a la paperera. També es poden arrossegar fins a una altra classe.

![Exemples marcats per moure o llençar](../img/guia/ca/12-seleccionar-mover.webp)

**Càmera** obre aquesta finestra. **Fer foto** en fa una; amb **Ràfega** se'n fan quatre per segon mentre es manté premut.

![Capturar fotos amb la càmera](../img/guia/ca/13-camara.webp)

#### Sons

Cada exemple dura un segon i s'escolta amb el seu botó ▶. Un enregistrament llarg es talla en trossos d'un segon o, si es marca la casella, en un per paraula.

![Classes i exemples de sons](../img/guia/ca/14-datos-sonido.webp)

![Gravar amb el micròfon](../img/guia/ca/15-microfono.webp)

#### Textos

S'escriu o s'enganxa una frase per línia, o es puja un fitxer .txt o .csv. Les frases repetides es descarten.

![Classes i exemples de textos](../img/guia/ca/16-datos-texto.webp)

#### Nombres (sensors)

Cada exemple és una fila de mesures. La primera fila fixa quantes columnes hi ha. Els noms de les columnes es canvien amb el llapis.

![Classes i files de nombres](../img/guia/ca/17-datos-numeros.webp)

![Noms de les columnes](../img/guia/ca/18-columnas.webp)

### Capturar dades amb plaques

Els projectes de nombres tenen quatre botons més, un per a cada placa: **micro:bit V2**, **CyberPi**, **kit d'Arduino** i **kit de micro:bit**. Tots són experimentals. El camí és sempre el mateix:

1. Es creen les classes al projecte.
2. Es trien els sensors i es descarrega el programa per a la placa.
3. La placa mesura una fila per segon i li posa la classe que es triï.
4. Es desa un fitxer CSV i es puja amb **Importar**. Cada fila va sola a la seva classe.

![Botons de les plaques en un projecte de nombres](../img/guia/ca/20-botones-placas.webp)

**micro:bit V2.** Amb una sola placa, les files es desen a la seva memòria. Sota els sensors es veu quines columnes tindrà cada fila. Més a [micro:bit V2](microbit.md).

![Registrar amb una micro:bit](../img/guia/ca/21-microbit-una-placa.webp)

Amb dues plaques, una mesura i envia per ràdio i l'altra, connectada a l'ordinador, desa. Així també es poden fer servir els botons A i B com a dades. El grup de ràdio ha de ser diferent a cada parella de la classe.

![Registrar amb dues micro:bit per ràdio](../img/guia/ca/22-microbit-dos-placas.webp)

**CyberPi.** Serveix amb qualsevol combinació de sensors de la placa, mòduls mBuild, càmera i mBot2. Si hi ha diversos mòduls iguals, es diu quants. Més a [CyberPi](cyberpi.md).

![Registrar amb CyberPi](../img/guia/ca/23-cyberpi.webp)

**Kit d'Arduino UNO R4 WiFi.** Al costat de cada sensor es llegeix a quin port va. La baixada porta el programa, el lector i una pàgina amb les connexions. Més a [kit d'Arduino](arduino-kit.md).

![Registrar amb el kit d'Arduino](../img/guia/ca/24-kit-arduino.webp)

**Kit de micro:bit.** Barreja els mòduls del kit amb els sensors de la mateixa placa i reparteix els pins. Més a [kit de micro:bit](microbit-kit.md).

![Registrar amb el kit de micro:bit](../img/guia/ca/26-kit-microbit.webp)

La pàgina **conexiones.html**, que ve a la baixada dels kits, diu on es connecta cada mòdul i quins passos cal seguir:

![Connexions del kit](../img/guia/ca/27-conexiones.webp)

I **lector.html** rep les files pel cable USB, dibuixa les mesures en directe i desa el CSV. S'obre amb Chrome o Edge. En aquesta captura, la placa és simulada.

![Lector de dades de la placa](../img/guia/ca/25-lector-placa.webp)

### Paperera

El que es llença deixa de fer-se servir per entrenar, però no s'esborra: es pot restaurar a la seva classe. **Esborrar definitivament** i buidar la paperera no tenen marxa enrere. La paperera també ocupa espai del projecte.

![Paperera del projecte](../img/guia/ca/19-papelera.webp)

### Pas 2. Generar el model

A l'esquerra, les dades que es faran servir. Al centre, els algorismes per a aquest tipus de dades, amb el seu nivell: *Per començar* o *Avançat*. Sota el formulari es llegeix quant trigarà i quan començarà. Al final de la pàgina hi ha els models ja entrenats.

![Generar el model](../img/guia/ca/30-generar-modelo.webp)

**Com aprèn?** es desplega a l'algorisme triat i ho explica en dues frases:

![Com aprèn?, desplegat](../img/guia/ca/31-como-aprende.webp)

**Saber-ne més...** obre l'explicació completa, amb consells sobre quan fer-lo servir:

![Finestra «Saber-ne més...»](../img/guia/ca/32-saber-mas.webp)

**Mostrar les opcions avançades** afegeix els paràmetres de l'algorisme. Cadascun porta la seva explicació. Amb **Valors per defecte** es torna al que es recomana.

![Opcions avançades d'una xarxa convolucional](../img/guia/ca/33-opciones-avanzadas.webp)

#### Mentre entrena

Es pot tancar la pàgina: l'entrenament continua al servidor. Els dos botons són pausar i cancel·lar.

![Entrenant](../img/guia/ca/34-entrenando.webp)

![Entrenament en pausa](../img/guia/ca/35-en-pausa.webp)

#### Models del projecte

Cada entrenament crea un model nou i no esborra els anteriors. Les icones de cada fila són: veure la fitxa, provar, descarregar, canviar el nom i esborrar.

![Models del projecte](../img/guia/ca/36-modelos.webp)

**Entrenaments recents** guarda també els que es van cancel·lar o van fallar.

![Entrenaments recents](../img/guia/ca/37-historial.webp)

### La fitxa del model

Els encerts estan mesurats amb exemples que el model no va veure en aprendre. A la matriu de confusió, cada fila és la classe real i cada columna, el que va respondre: fora de la diagonal hi ha els errors. Al final hi ha un quadre per escriure notes.

![Fitxa d'un model d'imatges](../img/guia/ca/40-ficha-modelo.webp)

#### Com decideix el model

Els dibuixos canvien segons l'algorisme. En els models de nombres surten sols; en els altres cal prémer **Dibuixa el model**. Tots es descarreguen en SVG per fer-los servir en un treball.

**Arbre.** Cada caixa és una pregunta sobre una mesura. En triar una fila es marca el seu camí i s'explica cada pas.

![Arbre de decisió amb el camí d'una fila](../img/guia/ca/41-ficha-arbol.webp)

**Importància de cada columna.** Quant ha fet servir el model cada mesura. Una columna amb un 0 % no li ha servit.

![Importància de cada columna](../img/guia/ca/49-importancia-columnas.webp)

**Bosc.** Molts arbres petits que voten. En prémer-ne un es veu en gran.

![Bosc aleatori](../img/guia/ca/42-ficha-bosque.webp)

**Xarxa neuronal.** Les línies gruixudes pesen més i les discontínues resten. Amb **Més detall** es veu el compte complet d'una neurona, pensat per a Batxillerat.

![Xarxa neuronal amb el compte d'una neurona](../img/guia/ca/43-red-neuronal.webp)

**Mapa de zones.** El color diu què respondria el model en cada punt. Prop d'una frontera, un canvi petit canvia la resposta. Es trien les dues mesures que es volen creuar.

![Mapa de zones d'un arbre](../img/guia/ca/44-mapa-zonas.webp)

En el model de veïns, el mapa ensenya a més les files més semblants a la que es prova:

![Mapa de zones dels veïns més propers](../img/guia/ca/45-vecinos.webp)

**Paraules.** Les que més empenyen cap a cada classe. Si en surt alguna que no hauria d'importar, falten exemples variats.

![Paraules més importants de cada classe](../img/guia/ca/46-palabras.webp)

**So mitjà.** La mitjana dels enregistraments de cada classe. Com més diferents siguin els dibuixos, més fàcil ho té el model.

![So mitjà de cada classe](../img/guia/ca/47-sonido-medio.webp)

**Com està fet.** És a tots els models: què entra, en quins nombres es converteix, com decideix i què respon. Si hi ha una xarxa, n'ensenya les capes.

![Com està fet un model d'imatges](../img/guia/ca/48-como-esta-hecho.webp)

### Pas 3. Proves

Es prova amb exemples nous, que no es desen al projecte.

![Proves amb frases](../img/guia/ca/50-pruebas-texto.webp)

![Proves amb una foto](../img/guia/ca/51-pruebas-imagen.webp)

Amb la càmera es pot provar foto a foto o **en viu**:

![Proves amb la càmera en viu](../img/guia/ca/52-camara-en-vivo.webp)

![Proves amb sons](../img/guia/ca/53-pruebas-sonido.webp)

En els projectes de nombres, un CSV amb la columna «clase» dona els encerts de cada classe i, a sota, les files que falla:

![Proves amb un fitxer CSV](../img/guia/ca/57-pruebas-csv.webp)

#### Comparar dos models

Tots dos reben el mateix. En aquest exemple no estan d'acord: un veu un gira-sol i l'altre, una margarida. És un bon moment per preguntar per què.

![Comparar dos models](../img/guia/ca/54-comparar-modelos.webp)

#### Per què?

El botó **Per què?** de cada resultat ensenya què ha pesat en la resposta: les paraules d'una frase, les parts d'una foto, els moments d'un so o el camí d'una fila.

![Per què?, amb una frase](../img/guia/ca/55-porque-texto.webp)

![Per què?, amb una foto](../img/guia/ca/56-porque-imagen.webp)

### Pas 4. Baixades

Es tria el model i apareix una targeta per a cada lloc on es pot portar. Només surten els que admeten aquest algorisme.

![Baixades d'un model de textos](../img/guia/ca/60-descargas.webp)

**Instruccions** explica com fer servir cada baixada:

![Instruccions per a TurboWarp](../img/guia/ca/61-descargas-instrucciones.webp)

Les baixades per a les plaques de l'aula surten quan el model s'entrena amb l'algorisme d'aquella placa:

![Baixades d'un model per al kit d'Arduino](../img/guia/ca/62-descargas-placas.webp)

Amb el model a la placa, la seva pàgina diu quina classe reconeix a cada moment. En aquesta captura, la placa és simulada.

![Pàgina que ensenya el que reconeix la placa](../img/guia/ca/65-placa-reconoce.webp)

![Baixada per a micro:bit V2](../img/guia/ca/64-descarga-microbit.webp)

La **pàgina web** és un sol fitxer que s'obre amb doble clic i funciona sense internet:

![Pàgina web descarregada](../img/guia/ca/63-pagina-html.webp)

## 3. Docent

### Entrar

Els comptes els crea l'administració o la direcció. Si hi ha una versió nova de la plataforma, s'avisa en aquesta pàgina.

![Accés per a docents](../img/guia/ca/70-acceso-docentes.webp)

### Tauler de seguiment

És el tauler principal. A dalt, la cua d'entrenaments, amb botons per pausar i cancel·lar. A sota, quants projectes hi ha oberts, l'activitat recent, els que fa dues setmanes que no es fan servir i els que més ocupen. S'actualitza sol.

![Tauler de seguiment del docent](../img/guia/ca/78-panel-docente.webp)

### Els meus grups

En triar un grup es veuen els seus projectes. Al costat del **codi** hi ha dos botons: canviar-lo per un altre i tancar el grup a projectes nous. El projecte ratllat està arxivat.

![Els meus grups](../img/guia/ca/71-mis-grupos.webp)

![Nou projecte amb instruccions](../img/guia/ca/72-nuevo-proyecto.webp)

Un .zip amb una carpeta per classe, o un d'exportat d'un altre projecte, es converteix en un projecte nou:

![Importar un projecte des d'un .zip](../img/guia/ca/73-importar-proyecto.webp)

Les icones de cada fila obren finestres com aquestes:

![Veure i editar les instruccions](../img/guia/ca/74-editar-instrucciones.webp)

![Moure un projecte a un altre grup](../img/guia/ca/75-mover-proyecto.webp)

![Canviar la quota d'un projecte](../img/guia/ca/76-cuota-proyecto.webp)

### El meu perfil

L'idioma i l'estil que es trien aquí es fan servir també en els projectes dels seus grups.

![El meu perfil](../img/guia/ca/77-perfil.webp)

### Un projecte obert pel docent

És igual que el de l'alumnat, amb l'enllaç **Els meus grups** per tornar.

![Un projecte vist pel docent](../img/guia/ca/79-proyecto-docente.webp)

## 4. Direcció

El compte de direcció gestiona un centre. Té tot el del docent, però amb els grups i projectes de tot el seu centre, i a més **El meu centre**.

### Tauler del centre

![Tauler de seguiment de la direcció](../img/guia/ca/80-direccion-panel.webp)

### El meu centre: comptes i projectes

Aquí es donen d'alta els docents, se'ls canvia la contrasenya i es desactiven comptes.

![Comptes i projectes del centre](../img/guia/ca/81-centro-cuentas.webp)

### El meu centre: mòduls i exportadors

El que es deshabilita desapareix dels projectes del centre. Instal·lar o treure mòduls és cosa de l'administració.

![Mòduls i exportadors del centre](../img/guia/ca/82-centro-modulos.webp)

### El meu centre: caducitat i quotes

![Caducitat i quotes del centre](../img/guia/ca/83-centro-caducidad.webp)

### El meu centre: còpies

![Còpies del centre](../img/guia/ca/84-centro-copias.webp)

### El meu centre: auditoria

Qui va fer què i quan, només del seu centre.

![Auditoria del centre](../img/guia/ca/85-centro-auditoria.webp)

## 5. Administració

### Primera arrencada

Només es veu una vegada, en obrir la plataforma acabada d'instal·lar.

![Crear el compte d'administració](../img/guia/ca/90-instalacion.webp)

### Tauler de tota la instal·lació

Hi afegeix els accessos fallits i el disc del servidor. Amb més d'un centre, el selector de dalt els ensenya tots o un.

![Tauler de seguiment de l'administració](../img/guia/ca/91-admin-panel.webp)

### Comptes i projectes

![Comptes i projectes de tota la instal·lació](../img/guia/ca/92-admin-cuentas.webp)

### Centres

Des d'aquí s'entra a la vista de cada centre, la mateixa que veu la seva direcció. Amb un sol centre, la plataforma no ensenya cap selector.

![Centres](../img/guia/ca/93-admin-centros.webp)

![Quotes d'un centre](../img/guia/ca/94-admin-cuotas.webp)

### Mòduls

Els algorismes i els exportadors s'instal·len pujant un .zip. Un algorisme es prova abans d'habilitar-se.

![Instal·lar mòduls i llista d'algorismes](../img/guia/ca/95-admin-modulos.webp)

Si a un li falten paquets de Python, ho diu en taronja i ofereix un botó per instal·lar-los:

![Exportadors](../img/guia/ca/96-admin-exportadores.webp)

### Servidor

Ús del processador, la memòria i el disc, treballadors en marxa i perfil de recursos. El nombre de treballadors s'aplica en reiniciar el servei.

![Estat del servidor i perfil de recursos](../img/guia/ca/97-admin-servidor.webp)

### Caducitat

Ve desactivada. **Veure a quins projectes afecta** ensenya la llista abans de desar.

![Caducitat dels projectes](../img/guia/ca/98-admin-caducidad.webp)

### Còpies de seguretat

Es restauren des de la consola del servidor, amb l'ordre que apareix al final.

![Còpies de seguretat](../img/guia/ca/99-admin-copias.webp)

### Base de dades

![Migrar a MySQL o MariaDB](../img/guia/ca/100-admin-bd.webp)

### Auditoria

Amb filtres per perfil, usuari, centre, grup, mòdul, activitat i dates.

![Auditoria de tota la instal·lació](../img/guia/ca/101-admin-auditoria.webp)

---

Captures fetes amb la versió 2.1.2 i dades d'exemple. Les fotos de flors són de «flower_photos» (TensorFlow), amb llicència [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); les de les proves són de [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) i [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Els autors de les altres són al fitxer `CREDITOS.txt` del conjunt d'exemple. Els sons són de «Speech Commands» (Google, CC BY 4.0).
