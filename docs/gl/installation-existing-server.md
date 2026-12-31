# Instalar nun servidor que xa está en uso

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../instalacion-servidor-existente.md), vale o orixinal.

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Esta guía é para un equipo que xa ten outros servizos: unha web en Apache, un MySQL que administra outra persoa, Icecast no porto 8000... Completa a [instalación clásica](installation-classic.md). O instalador non cambia os sitios de Apache que haxa, nin outras bases de datos, nin os programas que ocupan portos.

| O teu caso | Vai a |
|---|---|
| Apache xa serve unha web, **sen HTTPS** | [Caso 1](#caso-1-apache-xa-existe-sen-https) |
| Apache xa serve unha web, **con HTTPS** | [Caso 2](#caso-2-apache-xa-existe-con-https) |
| Outro programa usa o porto 8000 (Icecast...), o 80 ou o 443 | [Caso 3](#caso-3-portos-ocupados) |
| MySQL sen acceso a root, só cunha base de datos xa creada | [Caso 4](#caso-4-mysql-sen-root-cunha-base-de-datos-xa-creada) |

Os casos pódense xuntar: as opcións súmanse na mesma orde. Hai un [exemplo con todo](#exemplo-todo-á-vez).

## Antes de empezar: mira o que hai

```bash
sudo ss -ltnp                 # portos abertos e que programa usa cada un
sudo apache2ctl -S            # sitios de Apache, co seu nome, o seu porto e o seu ficheiro
sudo apache2ctl configtest    # debe dicir «Syntax OK»
```

Na saída de `ss`, fíxate nos portos `:80`, `:443`, `:8000` e `:3306` (MySQL).

Garda unha copia da configuración de Apache antes de tocar nada:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Caso 1: Apache xa existe, sen HTTPS

A web que xa hai segue en `http://` e a plataforma engádese en `https://`, no porto 443, que está libre. Fai falta HTTPS porque sen el o navegador non deixa usar a cámara nin o micrófono.

1. Comproba que ninguén usa o 443. Esta orde non debe ensinar ningunha liña, á parte da cabeceira:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Elixe o nome co que se entrará. Pode ser o do propio servidor (`aula.centro.lan`) ou un novo (`ml.centro.lan`). Un nome novo ten que estar no DNS do centro ou no ficheiro `hosts` de cada equipo.

3. Instala:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Verás «Apache ya sirve otros sitios, que no se tocan», coa súa lista.

4. Comproba as dúas webs: `http://aula.centro.lan/` é a de sempre e `https://aula.centro.lan/` é a plataforma.

Que cambia en Apache:

- Engádese `sites-available/entrenamodelosml.conf` e actívase.
- Actívanse os módulos `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` e `ssl`. Se a outra web ten ficheiros `.htaccess` con regras de `rewrite` que antes non facían nada, agora aplicaranse.
- Apache recárgase sen cortar as conexións. Se non acepta a configuración nova, o instalador quítaa e detense.

Cun nome novo, `http://ml.centro.lan/` leva só a `https://`. Co nome que xa usaba a outra web non hai redirección, porque `http://` segue sendo seu: reparte o enderezo completo, con `https://`.

Se o servidor ten un dominio público e queres un certificado de Let's Encrypt, usa un nome que non teña outro sitio: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Caso 2: Apache xa existe, con HTTPS

O porto 443 xa é de Apache, e Apache pode servir varias webs nel se cada unha ten o seu nome. Hai dúas opcións.

### Opción A: un nome propio (recomendada)

1. Crea no DNS un nome para a plataforma, por exemplo `ml.micentro.es`, que apunte ao mesmo servidor.
2. Elixe o certificado:

   - **O que xa tes**, se vale tamén para ese nome (por exemplo, se é para `*.micentro.es`). Para ver os seus ficheiros e os seus nomes:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Un novo de Let's Encrypt**, se o servidor se ve desde internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autoasinado**, para a rede do centro: `--https autofirmado`. O navegador avisará a primeira vez.

3. Entra en `https://ml.micentro.es/` e comproba que a web de sempre segue no seu enderezo.

### Opción B: o mesmo nome, noutro porto

Se non podes crear nomes no DNS, a plataforma pode ir no mesmo nome con outro porto, e co mesmo certificado:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

Éntrase en `https://www.micentro.es:8443/`. A cámara e o micrófono funcionan igual que no 443.

- Se hai devasa, abre o porto: `sudo ufw allow 8443/tcp`. Se se entra desde fóra, rediríxeo tamén no router.
- O certificado úsase desde o seu sitio, sen copialo. Cando se renove, Apache ten que recargarse; certbot xa o fai se se usou con Apache.

Se non indicas `--puerto-web` e o nome xa o usa outro sitio, o instalador propón o primeiro porto libre a partir do 8443.

A plataforma non se pode instalar nun subcartafol (`https://www.micentro.es/ml/`): necesita un nome ou un porto propios.

## Caso 3: portos ocupados

### O 8000, no servidor

Non tes que facer nada. O 8000 é o porto interno entre Apache e a plataforma, e non se ve desde fóra. Se está ocupado, o instalador busca o seguinte libre e dío:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Para elixilo ti, engade `--puerto-interno 8010`.

Se o outro programa chegou despois e a plataforma deixou de arrancar («El puerto 8000 ya lo usa otro programa» en `sudo journalctl -u entrenamodelosml-web -n 20`), volve executar `instalar.sh` coas mesmas opcións. Cambia o porto no servizo e en Apache, e conserva os datos e a configuración.

### O 8000, nun equipo de probas ou desenvolvemento

Ao arrancar a man, a plataforma di que porto podes usar:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # e abre http://localhost:8001
```

Para saber quen o usa: `sudo ss -ltnp 'sport = :8000'`.

### O 80 ou o 443, con outro servidor web

Se os usa un programa que non é Apache (nginx, Caddy, un contedor), o instalador detense antes de cambiar nada e di cal é. Podes:

- parar ese programa, se xa non fai falta: `sudo systemctl disable --now nginx`;
- usar o [paquete Docker](installation-docker.md) con outros portos: `EMML_PUERTO_HTTP=8080` e `EMML_PUERTO_HTTPS=8443` en `.env`.

## Caso 4: MySQL sen root, cunha base de datos xa creada

1. Pídelle a quen administra MySQL estes datos: servidor (e porto, se non é o 3306), nome da base de datos, usuario e contrasinal. O usuario necesita estes permisos **sobre esa base de datos**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Elixe un **prefixo** se a base de datos se comparte con outras aplicacións. Vai diante do nome de todas as táboas: con `ml_`, a táboa `usuarios` chámase `ml_usuarios`. Vale de 1 a 20 letras minúsculas, números ou `_`, empezando por letra. A plataforma non crea vistas, así que coas táboas abonda.

3. Instala. Co contrasinal nunha variable non queda na lista de procesos:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # escribe o contrasinal e preme Intro
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Con outro servidor ou outro porto: `--mysql-servidor bd.centro.lan:3307`. Se executas `sudo ./instalacion/instalar.sh` sen opcións, o instalador tamén pregunta estes datos.

4. Antes de gardar a configuración, o instalador comproba a conexión e os permisos con dúas táboas de proba, que borra despois. Se algo falla, di que é e podes repetir a orde.

Queda así en `/etc/entrenamodelosml/config.toml`:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Se editas a `url` a man, os signos especiais do contrasinal van codificados: `@` é `%40`, `/` é `%2F`, `:` é `%3A`, `#` é `%23` e `%` é `%25`.

### Comprobar a base de datos

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Mensaxe | Que facer |
|---|---|
| `Access denied for user` | O usuario, o contrasinal ou o equipo desde o que se conecta non son os que ten MySQL |
| `... command denied to user` | Falta un permiso da lista de arriba |
| `Can't connect to MySQL server` | O servidor ou o porto non son eses, MySQL está parado ou non acepta conexións de rede |
| `ya hay tablas de otra aplicación con los mismos nombres` | Pon un prefixo, ou un distinto. Non se tocou ningunha táboa |

### Con Docker

En `docker/.env`, sen `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dentro dun contedor, `localhost` é o propio contedor: escribe o nome ou a IP do servidor de MySQL.

### Se a plataforma xa funciona con SQLite

En Administración → Base de datos, escribe os datos e o prefixo, proba a conexión e migra. Despois pon en `config.toml` as liñas que ensina o panel e reinicia os servizos.

### Cambiar o prefixo máis adiante

Se só cambias `prefijo` en `config.toml`, a plataforma arranca con táboas novas e baleiras. As copias de seguridade non gardan o prefixo, así que serven para pasar os datos:

1. Crea unha copia: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Cambia `prefijo` en `config.toml`.
3. Restáuraa: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

As táboas co prefixo anterior quedan na base de datos. Bórraas cando comprobases que todo funciona.

### Ao desinstalar

`desinstalar.sh --purgar` borra só as táboas da plataforma. A base de datos enteira só se borra se a creou o instalador e non queda ningunha outra táboa dentro.

## Exemplo: todo á vez

Un servidor coa web do centro en `https://www.micentro.es`, Icecast no 8000 e unha base de datos `colegio` compartida. A plataforma vai en `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

O porto interno (8001) elíxeo o instalador.

## Problemas frecuentes

| Que pasa | Que facer |
|---|---|
| Instalei a 2.0.0rc1 ou unha versión anterior e a web que había deixou de verse | Aquelas versións desactivaban o sitio por defecto de Apache. Volve activalo: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Despois executa o `instalar.sh` novo |
| Ao entrar sae a outra web | Entra co nome da plataforma, non coa IP. Mira en `sudo apache2ctl -S` que sitio atende ese nome. Un sitio definido cunha IP (`<VirtualHost 192.168.1.5:443>`) ten preferencia sobre os de `*:443`: cámbiao por `*:443` |
| O nome non se atopa | Falta no DNS do centro. Para probar, engade `192.168.1.50 ml.centro.lan` ao ficheiro `hosts` do teu equipo |
| «la configuración actual de Apache tiene errores» | Son de antes de instalar. Corríxeos ata que `sudo apache2ctl configtest` diga «Syntax OK» |
| «no son pareja» ao indicar un certificado | O certificado e a clave son de parellas distintas, ou a clave ten contrasinal |

Para quitar a plataforma e deixar Apache como estaba: `sudo ./instalacion/desinstalar.sh`. Os demais sitios seguen activos.

## Que se probou

En contedores con Ubuntu 26.04, Apache 2.4.66, Icecast no porto 8000 e MariaDB cunha base de datos `latin1` compartida: os casos 1 a 4, repetir a instalación, actualizar e desinstalar. A base de datos con prefixo, tamén con MySQL 8.4. Non se probou Let's Encrypt xunto a outros sitios, porque fai falta un dominio público.
