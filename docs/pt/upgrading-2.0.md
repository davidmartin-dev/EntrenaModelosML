# Atualizar para a 2.0 e para a 2.1

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../actualizar-2.0.md).

Se já tens a 2.1.1, vai diretamente a [Da 2.1.1 para a 2.1.2](#da-211-para-a-212). Se tens a 2.1.0, a [Da 2.1.0 para a 2.1.2](#da-210-para-a-212). Se tens a 2.0, a [Da 2.0 para a 2.1](#da-20-para-a-21). O resto do guia é para quem vem da 1.0, que pode passar para a 2.1 de uma vez.

A 2.0 instala-se por cima da 1.0 sem perder nada: contas, palavras-passe, grupos, projetos, exemplos, modelos e transferências ficam iguais. A base de dados atualiza-se sozinha. Este guia diz o que muda, como atualizar e como voltar atrás se for preciso.

## O que traz a 2.0

- **Projetos de números** (sensores), com quatro algoritmos novos: árvore de decisão, floresta aleatória, vizinhos mais próximos e rede neuronal pequena. Vêm ativados.
- **Transferências novas:** MicroPython (ESP32 e Raspberry Pi Pico) e código C à medida para as placas, mais pequeno e rápido.
- **Várias escolas** no mesmo servidor, com a função **diretor/a**. Com uma só escola tudo continua como na 1.0 (ver [multicentro.md](multi-school.md)).
- **Nove idiomas** na interface e nas transferências: chegam o alemão, o francês, o italiano e o português. Os manuais, em castelhano e em inglês.
- **Auditoria:** um registo da atividade dos utilizadores, com filtros, para a administração e a direção (ver [administracion.md](administration.md#auditoria)).
- **Servidores que já estão em uso:** o instalador respeita os outros sites do Apache e admite um prefixo nas tabelas (ver [instalacion-servidor-existente.md](installation-existing-server.md)).
- **Módulos experimentais** opcionais («Entende frases», «Detetor de sons para placas», ESP-NN e ESP-DL). Não se instalam sozinhos: ver [administracion.md](administration.md#módulos).

A lista completa está no [CHANGELOG](../../CHANGELOG.md).

Os requisitos não mudam: o mesmo sistema, a mesma memória e as mesmas dependências de Python.

## Antes de atualizar

1. Avisa os professores: a plataforma para um ou dois minutos. Melhor fora do horário de aulas e sem treinos em curso (*Painel → Fila*).
2. Faz uma cópia de segurança e guarda-a fora do servidor. `actualizar.sh` faz outra por sua conta, mas convém ter uma à mão:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # instalação clássica
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Atualizar

**Instalação clássica** (na pasta onde transferiste o código):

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

Ao arrancar, a base de dados passa por duas migrações:

- a 0007 acrescenta as colunas dos projetos de números;
- a 0008 cria a tabela de escolas e leva todas as contas, grupos e projetos para uma escola chamada **«Centro por defecto»**.

Entra como administrador e verifica a versão em *Administração → Servidor* (2.1.2).

## Da 2.1.1 para a 2.1.2

Na pasta do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalação clássica
docker compose up -d --build              # Docker, na pasta docker/
```

Não há migrações da base de dados, `config.toml` continua a valer e os modelos já treinados também. Depois:

1. Recarrega a página em cada navegador com Ctrl + F5. Senão, podem faltar os ícones ou aparecer algum texto como «recursos.numeros_n» até o navegador renovar os ficheiros.
2. **Só se usas ESP-DL**, envia `espdl-0.2.1.zip` em *Administração → Módulos* com *Substituir se já estiver instalado* marcado, e carrega no botão de instalar os seus pacotes se não o conseguiste fazer com a 0.2.0. Os outros módulos não mudam.

Para voltar à 2.1.1: `git checkout v2.1.1` e o mesmo comando de atualizar. A base de dados é a mesma.

## Da 2.1.0 para a 2.1.2

**Antes, revê a caducidade de cada escola** em *A minha escola → Caducidade e quotas* (visível para a direção). Até à 2.1.0 não se aplicava se a da instalação estivesse desativada, que é o inicial. Desde a 2.1.1 sim, e no primeiro minuto depois de atualizar arquivam-se os projetos sem uso e **apagam-se de vez os que estavam arquivados há mais dias do que os definidos**. Para ver antes a lista, sem mudar nada:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # instalação clássica
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, na pasta docker/
```

Se não queres que se apague nada, põe 0 nos dias de eliminação da escola.

Depois, na pasta do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalação clássica
docker compose up -d --build              # Docker, na pasta docker/
```

Não há migrações da base de dados, `config.toml` continua a valer e só é preciso voltar a instalar um módulo, ESP-DL, se o usares (ver a secção anterior). `actualizar.sh` pode instalar uma versão mais recente do FastAPI, por isso o servidor precisa de internet. Recarrega a página em cada navegador com Ctrl + F5.

Para voltar à 2.1.0: `git checkout v2.1.0` e o mesmo comando de atualizar. A base de dados é a mesma, mas os projetos que a caducidade tenha apagado só voltam com a cópia anterior.

## Da 2.0 para a 2.1

Revê antes a caducidade das escolas, como se explica na secção anterior.

O comando é o mesmo, na pasta do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalação clássica
docker compose up -d --build              # Docker, na pasta docker/
```

Não há migrações da base de dados nem mudanças em `config.toml`, e os modelos já treinados continuam a valer. Depois:

1. Recarrega a página em cada navegador com Ctrl + F5 se não vires os botões novos.
2. Para levar modelos para as placas, instala em *Administração → Módulos* os .zip da versão, sem descomprimir (ver [os módulos experimentais](../../modulos-experimentales/README.md)). Para registar dados com as placas não é preciso nenhum. Instala só os que vais usar:

| Placa | Módulos |
| --- | --- |
| micro:bit V2, sem kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, palavras próprias | `audio_palabras` (precisa do TensorFlow) e `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit de Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit de micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Se testaste algum antes da versão final, instala por cima o .zip da 2.1.2.

Para voltar à 2.0: `git checkout v2.0.1` e `sudo ./instalacion/actualizar.sh`. A base de dados é a mesma. Apaga antes os módulos da tabela que tenhas instalado, porque precisam da 2.1.

## A partir de uma versão de teste

Para passar da 2.0.0rc1, da rc2 ou da rc3 para a 2.1.2, na pasta do código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalação clássica
docker compose up -d --build              # Docker, na pasta docker/
```

`git pull` não serve se o código estiver numa etiqueta («You are not currently on a branch»). Os dados e `config.toml` conservam-se. Não há migrações novas.

`actualizar.sh` não toca no Apache. Se ao instalar a rc1 deixou de se ver outro site do servidor, segue a tabela de problemas de [instalacion-servidor-existente.md](installation-existing-server.md#problemas-frequentes).

## Depois de atualizar

1. **Dá nome à escola:** *Administração → Escolas*, lápis em «Centro por defecto». O nome só é visto pela administração e pela direção.
2. Se o servidor vai servir **outras escolas**, cria-as e dá-lhes uma conta de direção (ver [multicentro.md](multi-school.md)). Se não, não é preciso fazer mais nada: uma só escola funciona como na 1.0.
3. Verifica em *Administração → Módulos* se os algoritmos de números estão ativados (vêm assim) e, se quiseres, instala módulos experimentais.
4. A 2.0 **regista a atividade dos utilizadores** com o seu endereço IP (ver [Auditoria](administration.md#auditoria)). Guarda-se um ano; para outro prazo, acrescenta a `config.toml` `[auditoria]` e `conservar_meses`. Se tinhas mudado a página de *Termos e privacidade* (`locales/paginas/terminos.*.md`), acrescenta a secção «Registro de actividad».
5. Opcional: em *O meu perfil*, cada docente pode escolher um dos idiomas novos.

Os modelos treinados com a 1.0 continuam a testar-se e a transferir-se, também nos idiomas novos. Não é preciso voltar a treiná-los.

## Cópias da 1.0

Uma cópia feita com a 1.0 pode-se restaurar numa 2.0 vazia (`copia.sh restaurar`, ou `entrenamodelosml copia restaurar` no Docker). Tudo o que traz passa para o «Centro por defecto». Ao contrário não: uma cópia da 2.0 não se restaura na 1.0.

## Voltar à 1.0

Se algo correr mal, volta-se à 1.0 com a cópia de antes de atualizar. `actualizar.sh` guarda-a em `/var/lib/entrenamodelosml/copias` com a data e a hora da atualização. A base de dados da 2.0 não serve para a 1.0, por isso é preciso começar com uma base de dados vazia:

1. Volta ao código da 1.0: `git checkout v1.0.0`.
2. Põe de lado a base de dados da 2.0:
   - SQLite: para os serviços e muda o nome de `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (e dos ficheiros `-wal` e `-shm`, se existirem);
   - MySQL ou MariaDB: cria uma base de dados nova vazia e muda-a em `config.toml`.
3. Instala a 1.0 por cima (`sudo ./instalacion/actualizar.sh --sin-copia`) e restaura a cópia anterior: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

O que se fez com a 2.0 depois de atualizar (projetos de números, outras escolas) perde-se ao voltar.

## Como foi testado

Com uma instalação da 1.0.0 com dados (administração, uma docente, um grupo, um projeto de textos com um modelo treinado), atualizada para a 2.0 com SQLite:

- entram a administração, a docente e os alunos com as suas palavras-passe da 1.0;
- tudo fica no «Centro por defecto» e os algoritmos novos aparecem ativados;
- o modelo da 1.0 testa-se e transfere-se para TurboWarp, HTML, Python e MicroPython (em alemão);
- criam-se projetos de números e volta-se a treinar;
- uma cópia da 1.0 restaura-se numa 2.0 vazia, e o regresso à 1.0 com a cópia anterior funciona.

Com MySQL 8.0 e MariaDB 10.11 testou-se a passagem da base de dados da 1.0.0 para a 2.0.0 com os mesmos dados: palavras-passe, «Centro por defecto», o modelo da 1.0, treinos e projetos de números.

Da 2.0.1 para a 2.1.0, com SQLite e os mesmos passos que `actualizar.sh` faz: os modelos de textos e de números da 2.0 dão as mesmas respostas e transferem-se da mesma forma, os .zip dos módulos instalam-se e, ao voltar à 2.0.1, tudo continua a funcionar.

Da 2.1.0 para a 2.1.1 e volta, com `actualizar.sh` e MariaDB em Ubuntu 26.04 e com Docker e SQLite, em ambos os casos sem TensorFlow: um modelo de textos dá as mesmas respostas, volta-se a treinar em cada versão e a caducidade de uma escola arquiva e apaga exatamente o que dizia `caducidad --revisar`.

Da 2.1.1 para a 2.1.2 e volta, com MariaDB: com `actualizar.sh` em Ubuntu 26.04 e com as imagens do Docker, em ambos os casos sem TensorFlow. O modelo de textos dá as mesmas respostas e volta-se a treinar em cada versão.

Por testar: a atualização com GPU, e com Docker e MySQL.
