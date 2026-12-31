# Instalar num servidor que já está em uso

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../instalacion-servidor-existente.md).

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Este guia é para um computador que já tem outros serviços: um site no Apache, um MySQL administrado por outra pessoa, o Icecast na porta 8000... Completa a [instalação clássica](installation-classic.md). O instalador não altera os sites do Apache que existam, nem outras bases de dados, nem os programas que ocupam portas.

| O teu caso | Vai a |
|---|---|
| O Apache já serve um site, **sem HTTPS** | [Caso 1](#caso-1-o-apache-já-existe-sem-https) |
| O Apache já serve um site, **com HTTPS** | [Caso 2](#caso-2-o-apache-já-existe-com-https) |
| Outro programa usa a porta 8000 (Icecast...), a 80 ou a 443 | [Caso 3](#caso-3-portas-ocupadas) |
| MySQL sem acesso a root, só com uma base de dados já criada | [Caso 4](#caso-4-mysql-sem-root-com-uma-base-de-dados-já-criada) |

Os casos podem juntar-se: as opções somam-se no mesmo comando. Há um [exemplo com tudo](#exemplo-tudo-ao-mesmo-tempo).

## Antes de começar: vê o que existe

```bash
sudo ss -ltnp                 # portas abertas e que programa usa cada uma
sudo apache2ctl -S            # sites do Apache, com o seu nome, a sua porta e o seu ficheiro
sudo apache2ctl configtest    # deve dizer «Syntax OK»
```

No resultado de `ss`, repara nas portas `:80`, `:443`, `:8000` e `:3306` (MySQL).

Guarda uma cópia da configuração do Apache antes de mexer em alguma coisa:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Caso 1: o Apache já existe, sem HTTPS

O site que já existe continua em `http://` e a plataforma acrescenta-se em `https://`, na porta 443, que está livre. É preciso HTTPS porque sem ele o navegador não deixa usar a câmara nem o microfone.

1. Verifica que ninguém usa a 443. Este comando não deve mostrar nenhuma linha, além do cabeçalho:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Escolhe o nome com que se vai entrar. Pode ser o do próprio servidor (`aula.centro.lan`) ou um novo (`ml.centro.lan`). Um nome novo tem de estar no DNS da escola ou no ficheiro `hosts` de cada computador.

3. Instala:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Verás «Apache ya sirve otros sitios, que no se tocan», com a sua lista.

4. Verifica os dois sites: `http://aula.centro.lan/` é o de sempre e `https://aula.centro.lan/` é a plataforma.

O que muda no Apache:

- Acrescenta-se `sites-available/entrenamodelosml.conf` e ativa-se.
- Ativam-se os módulos `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` e `ssl`. Se o outro site tiver ficheiros `.htaccess` com regras de `rewrite` que antes não faziam nada, agora vão aplicar-se.
- O Apache recarrega-se sem cortar as ligações. Se não aceitar a configuração nova, o instalador retira-a e para.

Com um nome novo, `http://ml.centro.lan/` leva sozinho a `https://`. Com o nome que o outro site já usava não há redirecionamento, porque `http://` continua a ser dele: distribui o endereço completo, com `https://`.

Se o servidor tem um domínio público e queres um certificado da Let's Encrypt, usa um nome que não tenha outro site: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Caso 2: o Apache já existe, com HTTPS

A porta 443 já é do Apache, e o Apache pode servir nela vários sites se cada um tiver o seu nome. Há duas opções.

### Opção A: um nome próprio (recomendada)

1. Cria no DNS um nome para a plataforma, por exemplo `ml.micentro.es`, que aponte para o mesmo servidor.
2. Escolhe o certificado:

   - **O que já tens**, se também valer para esse nome (por exemplo, se for para `*.micentro.es`). Para ver os seus ficheiros e os seus nomes:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Um novo da Let's Encrypt**, se o servidor for visível na internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autoassinado**, para a rede da escola: `--https autofirmado`. O navegador avisará da primeira vez.

3. Entra em `https://ml.micentro.es/` e verifica que o site de sempre continua no seu endereço.

### Opção B: o mesmo nome, noutra porta

Se não podes criar nomes no DNS, a plataforma pode ficar no mesmo nome com outra porta, e com o mesmo certificado:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

Entra-se em `https://www.micentro.es:8443/`. A câmara e o microfone funcionam como na 443.

- Se houver firewall, abre a porta: `sudo ufw allow 8443/tcp`. Se se entrar de fora, redireciona-a também no router.
- O certificado usa-se a partir do seu lugar, sem o copiar. Quando se renovar, o Apache tem de se recarregar; o certbot já o faz se foi usado com o Apache.

Se não indicares `--puerto-web` e o nome já for usado por outro site, o instalador propõe a primeira porta livre a partir da 8443.

A plataforma não pode ser instalada numa subpasta (`https://www.micentro.es/ml/`): precisa de um nome ou de uma porta próprios.

## Caso 3: portas ocupadas

### A 8000, no servidor

Não tens de fazer nada. A 8000 é a porta interna entre o Apache e a plataforma, e não se vê de fora. Se estiver ocupada, o instalador procura a livre seguinte e di-lo:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Para a escolheres tu, acrescenta `--puerto-interno 8010`.

Se o outro programa chegou depois e a plataforma deixou de arrancar («El puerto 8000 ya lo usa otro programa» em `sudo journalctl -u entrenamodelosml-web -n 20`), volta a executar `instalar.sh` com as mesmas opções. Muda a porta no serviço e no Apache, e conserva os dados e a configuração.

### A 8000, num computador de testes ou desenvolvimento

Ao arrancar à mão, a plataforma diz que porta podes usar:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # e abre http://localhost:8001
```

Para saber quem a usa: `sudo ss -ltnp 'sport = :8000'`.

### A 80 ou a 443, com outro servidor web

Se forem usadas por um programa que não é o Apache (nginx, Caddy, um contentor), o instalador para antes de alterar seja o que for e diz qual é. Podes:

- parar esse programa, se já não for preciso: `sudo systemctl disable --now nginx`;
- usar o [pacote Docker](installation-docker.md) com outras portas: `EMML_PUERTO_HTTP=8080` e `EMML_PUERTO_HTTPS=8443` em `.env`.

## Caso 4: MySQL sem root, com uma base de dados já criada

1. Pede a quem administra o MySQL estes dados: servidor (e porta, se não for a 3306), nome da base de dados, utilizador e palavra-passe. O utilizador precisa destas permissões **sobre essa base de dados**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Escolhe um **prefixo** se a base de dados for partilhada com outras aplicações. Vai antes do nome de todas as tabelas: com `ml_`, a tabela `usuarios` chama-se `ml_usuarios`. Vale de 1 a 20 letras minúsculas, números ou `_`, a começar por letra. A plataforma não cria vistas, por isso as tabelas bastam.

3. Instala. Com a palavra-passe numa variável não fica na lista de processos:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # escreve a palavra-passe e carrega em Enter
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Com outro servidor ou outra porta: `--mysql-servidor bd.centro.lan:3307`. Se executares `sudo ./instalacion/instalar.sh` sem opções, o instalador também pergunta estes dados.

4. Antes de guardar a configuração, o instalador verifica a ligação e as permissões com duas tabelas de teste, que apaga depois. Se algo falhar, diz o que é e podes repetir o comando.

Fica assim em `/etc/entrenamodelosml/config.toml`:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Se editares a `url` à mão, os sinais especiais da palavra-passe vão codificados: `@` é `%40`, `/` é `%2F`, `:` é `%3A`, `#` é `%23` e `%` é `%25`.

### Verificar a base de dados

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Mensagem | O que fazer |
|---|---|
| `Access denied for user` | O utilizador, a palavra-passe ou o computador a partir do qual se liga não são os que o MySQL tem |
| `... command denied to user` | Falta uma permissão da lista de cima |
| `Can't connect to MySQL server` | O servidor ou a porta não são esses, o MySQL está parado ou não aceita ligações de rede |
| `ya hay tablas de otra aplicación con los mismos nombres` | Põe um prefixo, ou um diferente. Nenhuma tabela foi alterada |

### Com Docker

Em `docker/.env`, sem `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dentro de um contentor, `localhost` é o próprio contentor: escreve o nome ou o IP do servidor MySQL.

### Se a plataforma já funciona com SQLite

Em Administração → Base de dados, escreve os dados e o prefixo, testa a ligação e migra. Depois põe em `config.toml` as linhas que o painel mostra e reinicia os serviços.

### Mudar o prefixo mais tarde

Se só mudares `prefijo` em `config.toml`, a plataforma arranca com tabelas novas e vazias. As cópias de segurança não guardam o prefixo, por isso servem para passar os dados:

1. Cria uma cópia: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Muda `prefijo` em `config.toml`.
3. Restaura-a: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

As tabelas com o prefixo anterior ficam na base de dados. Apaga-as quando tiveres verificado que tudo funciona.

### Ao desinstalar

`desinstalar.sh --purgar` apaga só as tabelas da plataforma. A base de dados inteira só se apaga se foi criada pelo instalador e não restar nenhuma outra tabela lá dentro.

## Exemplo: tudo ao mesmo tempo

Um servidor com o site da escola em `https://www.micentro.es`, o Icecast na 8000 e uma base de dados `colegio` partilhada. A plataforma fica em `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

A porta interna (8001) é escolhida pelo instalador.

## Problemas frequentes

| O que acontece | O que fazer |
|---|---|
| Instalei a 2.0.0rc1 ou uma versão anterior e o site que havia deixou de se ver | Essas versões desativavam o site predefinido do Apache. Volta a ativá-lo: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Depois executa o `instalar.sh` novo |
| Ao entrar aparece o outro site | Entra com o nome da plataforma, não com o IP. Vê em `sudo apache2ctl -S` que site atende esse nome. Um site definido com um IP (`<VirtualHost 192.168.1.5:443>`) tem preferência sobre os de `*:443`: muda-o para `*:443` |
| O nome não é encontrado | Falta no DNS da escola. Para testar, acrescenta `192.168.1.50 ml.centro.lan` ao ficheiro `hosts` do teu computador |
| «la configuración actual de Apache tiene errores» | São de antes da instalação. Corrige-os até `sudo apache2ctl configtest` dizer «Syntax OK» |
| «no son pareja» ao indicar um certificado | O certificado e a chave são de pares diferentes, ou a chave tem palavra-passe |

Para remover a plataforma e deixar o Apache como estava: `sudo ./instalacion/desinstalar.sh`. Os outros sites continuam ativos.

## O que se testou

Em contentores com Ubuntu 26.04, Apache 2.4.66, Icecast na porta 8000 e MariaDB com uma base de dados `latin1` partilhada: os casos 1 a 4, repetir a instalação, atualizar e desinstalar. A base de dados com prefixo, também com MySQL 8.4. Não se testou Let's Encrypt ao lado de outros sites, porque é preciso um domínio público.
