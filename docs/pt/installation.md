# Instalação do EntrenaModelosML

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../instalacion.md).

Há duas formas de instalar a plataforma no servidor da escola. Ambas deixam o mesmo a funcionar: a web com HTTPS, os trabalhadores que treinam os modelos e as cópias de segurança.

- **[Instalação clássica](installation-classic.md)**: Apache e systemd em Debian ou Ubuntu.
- **[Instalação com Docker](installation-docker.md)**: contentores com Caddy.

Se o servidor já tiver Apache com outros sites, MySQL sem acesso a root ou portas ocupadas, lê também **[Instalar num servidor que já está em uso](installation-existing-server.md)**.

Para conhecer a plataforma num PC com Windows, sem servidor, há o [teste rápido no Windows](windows-trial.md). É só para experimentar: não serve para a sala de aula.

| | Pacote clássico | Pacote Docker |
|---|---|---|
| Para quem | Um servidor Debian/Ubuntu, dedicado ou com outros sites | Um servidor que já usa Docker, ou para experimentar |
| Servidor web | Apache com HTTPS | Caddy com HTTPS |
| Base de dados | SQLite ou MySQL/MariaDB local ou externa | SQLite ou MariaDB em contentor (ou MySQL externo) |
| Serviços | systemd: `entrenamodelosml-web` e `entrenamodelosml-trabajador` | contentores `api`, `trabajadores`, `caddy` e `mysql` |
| Tempo (testado) | 2 min (SQLite, sem redes) · 4 min (MySQL, com redes) | 4,5 min a imagem + menos de 1 min o arranque |

Os tempos foram medidos em Ubuntu 26.04 acabado de instalar, com 4 núcleos e boa ligação. Com uma ligação lenta conta sobretudo a transferência do TensorFlow (uns 600 MB).

## Requisitos

- Ubuntu 24.04 ou mais recente, ou Debian 12 ou mais recente. Está testado em Ubuntu 26.04 (Python 3.14).
- 4 GB de RAM no mínimo; recomendam-se 8 GB para as redes neuronais e 16 GB para 30 projetos em fila.
- 2 núcleos no mínimo (4 ou mais recomendados) e 10 GB livres em disco, mais os dados.
- Ligação à internet durante a instalação. Depois a plataforma funciona sem internet.
- Opcional: uma GPU NVIDIA com o seu controlador (`nvidia-smi` deve funcionar).

**Porque é preciso HTTPS:** o navegador só deixa usar a câmara e o microfone em páginas HTTPS (ou em `localhost`). Sem HTTPS os alunos não podem gravar áudio nem tirar fotografias no navegador.

## Abrir a plataforma fora da escola (NAT e HTTPS)

O normal é usar a plataforma só dentro da rede da escola, e é assim que vem instalada. Se os alunos tiverem de entrar a partir de casa, o servidor tem de ser acessível pela internet. Quase sempre está atrás do router da escola (NAT), por isso são precisas três coisas.

### 1. Um nome público

O servidor precisa de um domínio que aponte para o IP público da escola, por exemplo `ml.micentro.es`.

- Se a escola tem domínio próprio, pede ao responsável que crie um registo `A` com o IP público.
- Se o IP público muda, usa um serviço de DNS dinâmico que o router saiba atualizar.
- Podes ver o IP público entrando a partir do servidor em qualquer página de «qual é o meu IP».

### 2. Redirecionar as portas no router

No router (ou na firewall da escola), redireciona as portas **TCP 80 e 443** do IP público para o IP local do servidor, por exemplo `192.168.1.50`. A 80 é precisa para obter e renovar o certificado da Let's Encrypt, e para levar a HTTPS quem entrar por `http://`.

- Dá ao servidor um IP local fixo (ou uma reserva no DHCP), para o redirecionamento não se perder.
- **CGNAT:** se o fornecedor partilha o IP público entre vários clientes, não se podem abrir portas. É preciso pedir-lhe um IP público ou usar um túnel (por exemplo, Cloudflare Tunnel ou Tailscale Funnel), que publica o servidor sem abrir portas.
- **Dentro da escola:** alguns routers não deixam entrar no seu próprio IP público a partir de dentro (*NAT loopback* ou *hairpin*). Se `https://ml.micentro.es` funciona a partir de casa mas não da sala de aula, cria no DNS da escola uma entrada que leve esse nome ao IP local do servidor. Para testar, serve também uma linha em `/etc/hosts` de um computador.

### 3. Um certificado a sério

Com o nome e as portas prontos, pede um certificado da Let's Encrypt. É gratuito e renova-se sozinho:

- Pacote clássico: `--https letsencrypt` (ver [instalacion-clasica.md](installation-classic.md#abrir-a-plataforma-fora-da-escola)).
- Docker: `EMML_TLS=o-teu-email` (ver [instalacion-docker.md](installation-docker.md#abrir-a-plataforma-fora-da-escola)).

Com um certificado autoassinado, cada navegador de fora teria de aceitar um aviso, e alguns telemóveis não deixam usar a câmara.

### Antes de a abrir: segurança

- Usa palavras-passe longas para as contas de docente e de administração. O limite de tentativas (`[seguridad]` em `config.toml`) trava quem experimente palavras-passe.
- Desativa a criação de projetos pelos alunos com o código do grupo se não a vão usar: `alta_alumnado = false` em `[general]`.
- Abre só as portas 80 e 443. Na instalação clássica, com `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Nunca abras a 8000, nem a 3306 do MySQL.
- Mantém o sistema e a plataforma em dia (`sudo apt upgrade` e `actualizar.sh`, ou `docker compose up -d --build`).
- Ativa a cópia diária no painel e guarda cópias fora do servidor (`copia.sh exportar`).
- Revê de vez em quando os acessos falhados que o painel do administrador mostra.
- Lembra-te do RGPD: as fotografias e as vozes dos alunos são dados pessoais. Configura a caducidade dos projetos no painel.

## Problemas frequentes

Cada manual tem a sua tabela de problemas: [clássica](installation-classic.md#problemas-frequentes) e [Docker](installation-docker.md#problemas-frequentes). Os mais habituais em ambas:

- **O navegador não deixa usar a câmara ou o microfone:** entra por `https://`, não por `http://`.
- **«A plataforma ainda não responde»:** vê `journalctl -u entrenamodelosml-web` (clássico) ou `docker compose logs api` (Docker).
- **Um treino fica «em fila»:** verifica se o serviço de trabalhadores está a funcionar.
- **Erro 413 ao importar um .zip grande:** o limite do Apache e do Caddy é 1 GB; a plataforma aplica ainda a quota do projeto.
- **pip falha com `CERTIFICATE_VERIFY_FAILED`:** a rede inspeciona HTTPS. Instala o certificado da escola no sistema (`/usr/local/share/ca-certificates/` e `update-ca-certificates`) e exporta `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` antes de instalar.

## Testes da fase 8

Todos os testes foram feitos em Ubuntu 26.04 acabado de instalar, em contentores. No pacote clássico usou-se um substituto de `systemctl`, porque o computador de testes não consegue arrancar o systemd dentro de um contentor.

| Teste | Resultado |
|---|---|
| Clássico, SQLite, sem redes, 16 GB | Instalado em 2 min. Testados `copia.sh` (criar, listar, exportar e restaurar), `actualizar.sh`, `desinstalar.sh`, reinstalação com os dados e `--purgar` |
| Clássico, MySQL (MariaDB 11.8 instalada pelo script), com redes, 16 GB | Instalado em 4 min. Percurso completo no navegador |
| Docker, SQLite, limite de 8 GB | Imagem em 4,5 min e arranque em 13 s. O perfil deteta 8 GB. Percurso completo, cópia e persistência após `down`/`up` |
| Docker, MariaDB, 16 GB | Arranque em 21 s. Percurso completo e cópia |

O percurso completo é `tests/e2e/recorrido_fase8.mjs` e vai sempre por HTTPS:

1. Entra o administrador criado pelo instalador.
2. Cria um projeto de imagens e importa 180 fotografias de flores.
3. Os alunos entram no projeto.
4. Treina-se um modelo com MobileNet, em 35 a 45 s.
5. Testa-se com uma fotografia de um girassol: sai «girasol 100 %».

A consola do navegador não mostra erros.

A variante GPU não foi testada: o computador de testes não tem GPU.
