# Instalação clássica (Apache + systemd)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../instalacion-clasica.md).

Para um servidor Debian ou Ubuntu. Se já tiver outros sites no Apache, um MySQL administrado por outra pessoa ou portas ocupadas, segue também [Instalar num servidor que já está em uso](installation-existing-server.md). Antes de começar, vê os [requisitos](installation.md#requisitos).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

O instalador pergunta o necessário; cada pergunta traz um valor recomendado entre parênteses retos. Para não responder a nada:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

No fim mostra o endereço da web e a palavra-passe do administrador (se a gerou). **Muda-a ao entrar.**

O que faz, passo a passo:

1. Verifica o sistema: distribuição, Python 3.11 ou mais recente, memória, disco, núcleos e GPU NVIDIA.
2. Instala os pacotes do sistema: Python, Apache, ffmpeg, MariaDB (se escolheres MySQL e não houver) e certbot (se escolheres Let's Encrypt).
3. Cria o utilizador de sistema `entrenamodelosml` e estas pastas:
   - `/opt/entrenamodelosml`: o programa e o seu ambiente de Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` e o certificado HTTPS.
   - `/var/lib/entrenamodelosml`: os dados (projetos, modelos, cópias e registos).
4. Instala o programa no ambiente de Python. Se pedires as redes, instala também o TensorFlow para CPU, ou para GPU se houver.
5. Escreve `config.toml` com o **perfil de recursos** recomendado para o servidor. Por exemplo, 16 GB e 4 núcleos dão o perfil «médio»: 2 trabalhadores, 200 épocas no máximo e 500 MB por projeto.
6. Cria a base de dados e o administrador, e transfere as redes pré-treinadas (MobileNet e YAMNet).
7. Cria os serviços systemd e o site do Apache com HTTPS. O Apache serve a web e passa `/api/` ao servidor de Python, em `127.0.0.1:8000` (ou a porta livre seguinte). Os sites do Apache que já existam não são tocados.

Opções (também como variáveis de ambiente `EMML_*`):

| Opção | O que faz |
|---|---|
| `--si` | Não perguntar: usa o indicado e, se faltar algo, o recomendado |
| `--bd sqlite\|mysql` | Base de dados. Por predefinição, MySQL se já houver um servidor MySQL ou MariaDB; se não, SQLite |
| `--dominio NOMBRE` | Nome com que se entra a partir da sala de aula. Por predefinição, o nome do computador |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (predefinição) vale para a rede da escola: o navegador pede para o aceitar da primeira vez. `letsencrypt` precisa de um domínio público e das portas 80 e 443 abertas (com `--correo`) |
| `--certificado`, `--clave-certificado` | Usa um certificado que o servidor já tem (caminho completo dos dois ficheiros) |
| `--puerto-web N` | Porta da web. Por predefinição, 443 (80 sem HTTPS) |
| `--puerto-interno N` | Porta interna entre o Apache e a plataforma. Por predefinição, 8000 ou a livre seguinte |
| `--redes si\|no` | Instala o TensorFlow para as redes neuronais. Recomendado com 8 GB de RAM ou mais |
| `--gpu auto\|si\|no` | Usa a GPU NVIDIA se houver |
| `--admin USUARIO` | Primeiro administrador. A palavra-passe é lida de `EMML_CLAVE_ADMIN`; se não existir, é perguntada (ou gerada com `--si`) |
| `--sin-pesos` | Não transfere as redes pré-treinadas (transferem-se da primeira vez que se usam) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Dados do MySQL. Se o servidor for `localhost`, o instalador cria a base e o utilizador |
| `--mysql-existente` | Usa uma base de dados e um utilizador já criados, sem precisar do root do MySQL |
| `--mysql-prefijo TEXTO` | Põe esse texto antes do nome de cada tabela, para partilhar a base de dados (por exemplo, `ml_`) |

O instalador pode voltar a ser executado: conserva `config.toml`, os dados e a base de dados. O seu registo fica em `/var/log/entrenamodelosml-instalacion.log`; só o root o pode ler, porque pode conter a palavra-passe gerada.

**Certificado autoassinado:** vale para `NOMBRE`, `localhost` e os IP do servidor, e dura 10 anos. Para não aparecer o aviso, instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confiança nos computadores da sala. Também podes pôr o certificado da escola nesse caminho, com a sua chave em `clave.pem`.

## Uso diário

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # ver os treinos
sudo systemctl restart entrenamodelosml-trabajador     # depois de mudar os trabalhadores no painel
```

## Cópias de segurança

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # criar (com a plataforma a funcionar)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # criar e levá-la para um disco
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- As cópias guardam-se em `/var/lib/entrenamodelosml/copias`. Levam a base de dados e todos os ficheiros, e servem para SQLite e MySQL.
- **Restaurar apaga o que houver agora:** pede confirmação, para os serviços e volta a arrancá-los.
- A cópia diária automática ativa-se no painel (Administração → Cópias).

## Atualizar

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Se `git pull` responder «You are not currently on a branch», o código está numa versão concreta. Escolhe a nova pela sua etiqueta, por exemplo `git fetch --tags && git checkout v2.1.2`, e executa depois `actualizar.sh`.

Isto faz, por ordem:

1. uma cópia de segurança (`--sin-copia` para a saltar);
2. para os serviços e copia o programa novo;
3. atualiza as dependências de Python (mantém o TensorFlow se existia) e o esquema da base de dados;
4. volta a arrancar.

Não toca em `config.toml`, nos dados nem no site do Apache. Se algo falhar, volta a arrancar os serviços.

## Desinstalar

```bash
sudo ./instalacion/desinstalar.sh             # remove programa, serviços e site; conserva dados e configuração
sudo ./instalacion/desinstalar.sh --purgar    # além disso APAGA dados, cópias, configuração, tabelas da base de dados e utilizador
```

Sem `--purgar`, voltar a executar `instalar.sh` recupera a plataforma com todos os seus dados.

## Passar de SQLite para MySQL mais tarde

Em Administração → Base de dados copia-se tudo para MySQL. Depois põe-se em `config.toml` a linha que o painel mostra e reiniciam-se os serviços. Ver [administracion.md](administration.md).

## Abrir a plataforma fora da escola

Primeiro lê [Abrir a plataforma fora da escola](installation.md#abrir-a-plataforma-fora-da-escola-nat-e-https). Depois, com o domínio público a apontar para o router e as portas 80 e 443 redirecionadas para o servidor:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

O instalador pede o certificado com o certbot e deixa o Apache com redirecionamento para HTTPS. O certificado renova-se sozinho com o temporizador `certbot.timer`; podes verificá-lo com `sudo certbot renew --dry-run`.

Se a plataforma já estava instalada com o certificado autoassinado, podes voltar a executar o instalador com essas opções: conserva os dados e a configuração.

### Permitir só alguns endereços IP

Se a plataforma só se usa a partir da escola, ou da escola e de outro local conhecido, pode-se fechar ao resto da Internet. Em `/etc/apache2/sites-available/entrenamodelosml.conf`, dentro do `<VirtualHost>` que tem `DocumentRoot`, acrescenta antes de `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Muda os endereços para a rede da escola e para os IP públicos que queiras deixar entrar, e aplica a mudança:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

A partir de qualquer outro endereço, o Apache responde «Forbidden» (403). `actualizar.sh` não toca neste ficheiro, mas `instalar.sh` volta a escrevê-lo: se o executares outra vez, repete a mudança.

## Problemas frequentes

| O que acontece | O que fazer |
| --- | --- |
| O navegador não deixa usar a câmara nem o microfone | Entra por `https://`, não por `http://`. Com o certificado autoassinado, aceita o aviso da primeira vez ou instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confiança nos computadores |
| «A plataforma ainda não responde» no fim da instalação | `sudo journalctl -u entrenamodelosml-web -n 50`. Se disser que a porta 8000 está ocupada, outro programa está a usá-la: volta a executar `instalar.sh` e escolherá outra (ver [portas ocupadas](installation-existing-server.md#caso-3-portas-ocupadas)) |
| O Apache dá «503 Service Unavailable» | O serviço web está parado: `sudo systemctl restart entrenamodelosml-web` e vê o seu registo |
| Um treino fica «em fila» | `sudo systemctl status entrenamodelosml-trabajador`. O painel de administração (separador *Servidor*) mostra se os trabalhadores dão sinal |
| Mudei os trabalhadores no painel e nada muda | `sudo systemctl restart entrenamodelosml-trabajador` |
| Erro 413 ao importar um .zip grande | O limite do Apache é 1 GB (`LimitRequestBody` no site). A plataforma aplica ainda a quota do projeto |
| pip falha com `CERTIFICATE_VERIFY_FAILED` | A rede da escola inspeciona HTTPS. Copia o seu certificado para `/usr/local/share/ca-certificates/`, executa `sudo update-ca-certificates` e repete com `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` não consegue o certificado | O domínio deve apontar para o IP público da escola e o router deve passar a porta 80 ao servidor. Testa a partir de fora da escola (por exemplo, com dados móveis) se `http://ml.micentro.es` chega |
| Não há espaço no disco | Os dados estão em `/var/lib/entrenamodelosml`. Revê as cópias antigas (`copias/`) e a caducidade dos projetos no painel |
| Esqueci-me da palavra-passe do administrador | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` cria outro administrador; com ele podes mudar a palavra-passe do primeiro |

Registos:

- A plataforma escreve no diário do systemd (`journalctl -u entrenamodelosml-web` e `-u entrenamodelosml-trabajador`) e em `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. A atividade dos utilizadores vai à parte, em `registros/auditoria-AAAA-MM.log` (ver [Auditoria](administration.md#auditoria)).
- A instalação fica em `/var/log/entrenamodelosml-instalacion.log`.
- O Apache escreve em `/var/log/apache2/entrenamodelosml-*.log`.
