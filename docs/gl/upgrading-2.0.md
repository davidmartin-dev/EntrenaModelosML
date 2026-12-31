# Actualizar á 2.0 e á 2.1

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../actualizar-2.0.md), vale o orixinal.

Se xa tes a 2.1.1, vai directamente a [Desde a 2.1.1 á 2.1.2](#desde-a-211-á-212). Se tes a 2.1.0, a [Desde a 2.1.0 á 2.1.2](#desde-a-210-á-212). Se tes a 2.0, a [Desde a 2.0 á 2.1](#desde-a-20-á-21). O resto da guía é para quen vén da 1.0, que pode pasar á 2.1 dunha vez.

A 2.0 instálase enriba da 1.0 sen perder nada: contas, contrasinais, grupos, proxectos, exemplos, modelos e descargas seguen igual. A base de datos actualízase soa. Esta guía di que cambia, como actualizar e como volver atrás se fixese falta.

## Que trae a 2.0

- **Proxectos de números** (sensores), con catro algoritmos novos: árbore de decisión, bosque aleatorio, veciños máis próximos e rede neuronal pequena. Veñen habilitados.
- **Descargas novas:** MicroPython (ESP32 e Raspberry Pi Pico) e código C á medida para as placas, máis pequeno e rápido.
- **Varios centros** no mesmo servidor, co rol **director/a**. Cun só centro todo segue como na 1.0 (ver [multicentro.md](multi-school.md)).
- **Nove idiomas** na interface e nas descargas: chegan o alemán, o francés, o italiano e o portugués. Os manuais, en castelán e en inglés.
- **Auditoría:** un rexistro da actividade dos usuarios, con filtros, para a administración e a dirección (ver [administracion.md](administration.md#auditoría)).
- **Servidores que xa están en uso:** o instalador respecta as outras webs de Apache e admite un prefixo nas táboas (ver [instalacion-servidor-existente.md](installation-existing-server.md)).
- **Módulos experimentais** opcionais («Entende frases», «Detector de sons para placas», ESP-NN e ESP-DL). Non se instalan sós: ver [administracion.md](administration.md#módulos).

A lista completa está no [CHANGELOG](../../CHANGELOG.md).

Os requisitos non cambian: o mesmo sistema, a mesma memoria e as mesmas dependencias de Python.

## Antes de actualizar

1. Avisa o profesorado: a plataforma párase un ou dous minutos. Mellor fóra do horario de clase e sen adestramentos en marcha (*Panel → Cola*).
2. Fai unha copia de seguridade e gárdaa fóra do servidor. `actualizar.sh` fai outra pola súa conta, pero convén ter unha a man:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # instalación clásica
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Actualizar

**Instalación clásica** (desde o cartafol onde descargaches o código):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

Ao arrancar, a base de datos pasa por dúas migracións:

- a 0007 engade as columnas dos proxectos de números;
- a 0008 crea a táboa de centros e leva todas as contas, grupos e proxectos a un centro chamado **«Centro por defecto»**.

Entra como administrador e comproba a versión en *Administración → Servidor* (2.1.2).

## Desde a 2.1.1 á 2.1.2

Desde o cartafol do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde o cartafol docker/
```

Non hai migracións da base de datos, `config.toml` segue valendo e os modelos xa adestrados tamén. Despois:

1. Recarga a páxina en cada navegador con Ctrl + F5. Se non, pode que falten as iconas ou que se vexa algún texto como «recursos.numeros_n» ata que o navegador renove os ficheiros.
2. **Só se usas ESP-DL**, sube `espdl-0.2.1.zip` en *Administración → Módulos* con *Substituír se xa está instalado* marcado, e preme o botón de instalar os seus paquetes se non puideches facelo coa 0.2.0. Os demais módulos non cambian.

Para volver á 2.1.1: `git checkout v2.1.1` e a mesma orde de actualizar. A base de datos é a mesma.

## Desde a 2.1.0 á 2.1.2

**Antes, revisa a caducidade de cada centro** en *O meu centro → Caducidade e cotas* (veo a dirección). Ata a 2.1.0 non se aplicaba se a da instalación estaba desactivada, que é o inicial. Desde a 2.1.1 si, e no primeiro minuto despois de actualizar arquívanse os proxectos sen uso e **bórranse do todo os que levaban arquivados máis días dos fixados**. Para ver antes a lista, sen cambiar nada:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # instalación clásica
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, desde o cartafol docker/
```

Se non queres que se borre nada, pon 0 nos días de borrado do centro.

Despois, desde o cartafol do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde o cartafol docker/
```

Non hai migracións da base de datos, `config.toml` segue valendo e só hai que volver instalar un módulo, ESP-DL, se o usas (ver o apartado anterior). `actualizar.sh` pode instalar unha versión máis nova de FastAPI, así que o servidor necesita internet. Recarga a páxina en cada navegador con Ctrl + F5.

Para volver á 2.1.0: `git checkout v2.1.0` e a mesma orde de actualizar. A base de datos é a mesma, pero os proxectos que borrase a caducidade só volven coa copia previa.

## Desde a 2.0 á 2.1

Revisa antes a caducidade dos centros, como se explica no apartado anterior.

A orde é a mesma, desde o cartafol do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde o cartafol docker/
```

Non hai migracións da base de datos nin cambios en `config.toml`, e os modelos xa adestrados seguen valendo. Despois:

1. Recarga a páxina en cada navegador con Ctrl + F5 se non ves os botóns novos.
2. Para levar modelos ás placas, instala en *Administración → Módulos* os .zip da versión, sen descomprimir (ver [os módulos experimentais](../../modulos-experimentales/README.md)). Para rexistrar datos coas placas non fai falta ningún. Instala só os que vaias usar:

| Placa | Módulos |
| --- | --- |
| micro:bit V2, sen kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, palabras propias | `audio_palabras` (necesita TensorFlow) e `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit de Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit de micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Se probaches algún antes da versión final, instala enriba o .zip da 2.1.2.

Para volver á 2.0: `git checkout v2.0.1` e `sudo ./instalacion/actualizar.sh`. A base de datos é a mesma. Borra antes os módulos da táboa que instalases, porque necesitan a 2.1.

## Desde unha versión de proba

Para pasar da 2.0.0rc1, a rc2 ou a rc3 á 2.1.2, desde o cartafol do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde o cartafol docker/
```

`git pull` non serve se o código está nunha etiqueta («You are not currently on a branch»). Os datos e `config.toml` consérvanse. Non hai migracións novas.

`actualizar.sh` non toca Apache. Se ao instalar a rc1 deixou de verse outra web do servidor, segue a táboa de problemas de [instalacion-servidor-existente.md](installation-existing-server.md#problemas-frecuentes).

## Despois de actualizar

1. **Ponlle nome ao centro:** *Administración → Centros*, lapis en «Centro por defecto». O nome só o ven a administración e a dirección.
2. Se o servidor vai dar servizo a **outros centros**, créaos e dálles unha conta de dirección (ver [multicentro.md](multi-school.md)). Se non, non hai que facer nada máis: un só centro funciona igual que na 1.0.
3. Revisa en *Administración → Módulos* que os algoritmos de números están habilitados (veñen así) e, se queres, instala módulos experimentais.
4. A 2.0 **rexistra a actividade dos usuarios** co seu enderezo IP (ver [Auditoría](administration.md#auditoría)). Gárdase un ano; para outro prazo, engade a `config.toml` `[auditoria]` e `conservar_meses`. Se cambiaras a páxina de *Termos e privacidade* (`locales/paginas/terminos.*.md`), engade o apartado «Registro de actividad».
5. Opcional: en *O meu perfil*, cada docente pode elixir un dos idiomas novos.

Os modelos adestrados coa 1.0 séguense probando e descargando, tamén nos idiomas novos. Non fai falta volver adestralos.

## Copias da 1.0

Unha copia feita coa 1.0 pódese restaurar nunha 2.0 baleira (`copia.sh restaurar`, ou `entrenamodelosml copia restaurar` en Docker). Todo o que trae pasa ao «Centro por defecto». Ao revés non: unha copia da 2.0 non se restaura na 1.0.

## Volver á 1.0

Se algo fose mal, vólvese á 1.0 coa copia de antes de actualizar. `actualizar.sh` gárdaa en `/var/lib/entrenamodelosml/copias` coa data e a hora da actualización. A base de datos da 2.0 non serve para a 1.0, así que hai que empezar cunha base de datos baleira:

1. Volve ao código da 1.0: `git checkout v1.0.0`.
2. Aparta a base de datos da 2.0:
   - SQLite: para os servizos e cambia o nome de `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (e dos ficheiros `-wal` e `-shm`, se os hai);
   - MySQL ou MariaDB: crea unha base de datos nova baleira e cámbiaa en `config.toml`.
3. Instala a 1.0 enriba (`sudo ./instalacion/actualizar.sh --sin-copia`) e restaura a copia previa: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

O que se fixo coa 2.0 despois de actualizar (proxectos de números, outros centros) pérdese ao volver.

## Como se probou

Cunha instalación da 1.0.0 con datos (administración, unha docente, un grupo, un proxecto de textos cun modelo adestrado), actualizada á 2.0 con SQLite:

- entran a administración, a docente e o alumnado cos seus contrasinais da 1.0;
- todo queda no «Centro por defecto» e os algoritmos novos aparecen habilitados;
- o modelo da 1.0 próbase e descárgase para TurboWarp, HTML, Python e MicroPython (en alemán);
- créanse proxectos de números e vólvese adestrar;
- unha copia da 1.0 restáurase nunha 2.0 baleira, e a volta á 1.0 coa copia previa funciona.

Con MySQL 8.0 e MariaDB 10.11 probouse o paso da base de datos da 1.0.0 á 2.0.0 cos mesmos datos: contrasinais, «Centro por defecto», o modelo da 1.0, adestramentos e proxectos de números.

Da 2.0.1 á 2.1.0, con SQLite e os mesmos pasos que fai `actualizar.sh`: os modelos de textos e de números da 2.0 dan as mesmas respostas e descárganse igual, os .zip dos módulos instálanse e, ao volver á 2.0.1, todo segue funcionando.

Da 2.1.0 á 2.1.1 e volta, con `actualizar.sh` e MariaDB en Ubuntu 26.04 e con Docker e SQLite, nos dous casos sen TensorFlow: un modelo de textos dá as mesmas respostas, vólvese adestrar en cada versión e a caducidade dun centro arquiva e borra xusto o que dicía `caducidad --revisar`.

Da 2.1.1 á 2.1.2 e volta, con MariaDB: con `actualizar.sh` en Ubuntu 26.04 e coas imaxes de Docker, nos dous casos sen TensorFlow. O modelo de textos dá as mesmas respostas e vólvese adestrar en cada versión.

Sen probar: a actualización con GPU, e con Docker e MySQL.
