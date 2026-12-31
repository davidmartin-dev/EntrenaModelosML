# Instalación clásica (Apache + systemd)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../instalacion-clasica.md), vale o orixinal.

Para un servidor Debian ou Ubuntu. Se xa ten outras webs en Apache, un MySQL que administra outra persoa ou portos ocupados, segue tamén [Instalar nun servidor que xa está en uso](installation-existing-server.md). Antes de empezar, mira os [requisitos](installation.md#requisitos).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

O instalador pregunta o necesario; cada pregunta trae un valor recomendado entre corchetes. Para non contestar nada:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Ao rematar ensina o enderezo da web e o contrasinal do administrador (se o xerou). **Cámbiao ao entrar.**

O que fai, paso a paso:

1. Comproba o sistema: distribución, Python 3.11 ou máis novo, memoria, disco, núcleos e GPU NVIDIA.
2. Instala os paquetes do sistema: Python, Apache, ffmpeg, MariaDB (se elixes MySQL e non hai) e certbot (se elixes Let's Encrypt).
3. Crea o usuario de sistema `entrenamodelosml` e estes cartafoles:
   - `/opt/entrenamodelosml`: o programa e o seu contorno de Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` e o certificado HTTPS.
   - `/var/lib/entrenamodelosml`: os datos (proxectos, modelos, copias e rexistros).
4. Instala o programa no contorno de Python. Se pides as redes, instala tamén TensorFlow para CPU, ou para GPU se a hai.
5. Escribe `config.toml` co **perfil de recursos** recomendado para o servidor. Por exemplo, 16 GB e 4 núcleos dan o perfil «medio»: 2 traballadores, 200 épocas como máximo e 500 MB por proxecto.
6. Crea a base de datos e o administrador, e descarga as redes preadestradas (MobileNet e YAMNet).
7. Crea os servizos systemd e o sitio de Apache con HTTPS. Apache serve a web e pasa `/api/` ao servidor de Python, en `127.0.0.1:8000` (ou o seguinte porto libre). Os sitios de Apache que xa haxa non se tocan.

Opcións (tamén como variables de contorno `EMML_*`):

| Opción | Que fai |
|---|---|
| `--si` | Non preguntar: usa o indicado e, se falta algo, o recomendado |
| `--bd sqlite\|mysql` | Base de datos. Por defecto, MySQL se xa hai un servidor MySQL ou MariaDB; se non, SQLite |
| `--dominio NOMBRE` | Nome co que se entra desde a aula. Por defecto, o nome do equipo |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (por defecto) vale para a rede do centro: o navegador pide aceptalo a primeira vez. `letsencrypt` necesita un dominio público e os portos 80 e 443 abertos (con `--correo`) |
| `--certificado`, `--clave-certificado` | Usa un certificado que xa ten o servidor (ruta completa dos dous ficheiros) |
| `--puerto-web N` | Porto da web. Por defecto, 443 (80 sen HTTPS) |
| `--puerto-interno N` | Porto interno entre Apache e a plataforma. Por defecto, 8000 ou o seguinte libre |
| `--redes si\|no` | Instala TensorFlow para as redes neuronais. Recomendado con 8 GB de RAM ou máis |
| `--gpu auto\|si\|no` | Usa a GPU NVIDIA se a hai |
| `--admin USUARIO` | Primeiro administrador. O contrasinal tómase de `EMML_CLAVE_ADMIN`; se non está, pregúntase (ou xérase con `--si`) |
| `--sin-pesos` | Non descarga as redes preadestradas (descárganse a primeira vez que se usan) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Datos de MySQL. Se o servidor é `localhost`, o instalador crea a base e o usuario |
| `--mysql-existente` | Usa unha base de datos e un usuario xa creados, sen necesitar o root de MySQL |
| `--mysql-prefijo TEXTO` | Pon ese texto diante do nome de cada táboa, para compartir a base de datos (por exemplo, `ml_`) |

O instalador pódese volver executar: conserva `config.toml`, os datos e a base de datos. O seu rexistro queda en `/var/log/entrenamodelosml-instalacion.log`; só o pode ler root, porque pode levar o contrasinal xerado.

**Certificado autoasinado:** vale para `NOMBRE`, `localhost` e as IP do servidor, e dura 10 anos. Para que non saia o aviso, instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confianza nos equipos da aula. Tamén podes poñer o certificado do centro nesa ruta, coa súa clave en `clave.pem`.

## Uso diario

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # ver os adestramentos
sudo systemctl restart entrenamodelosml-trabajador     # tras cambiar os traballadores no panel
```

## Copias de seguridade

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # crear (coa plataforma en marcha)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # crear e levala a un disco
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- As copias gárdanse en `/var/lib/entrenamodelosml/copias`. Levan a base de datos e todos os ficheiros, e serven para SQLite e MySQL.
- **Restaurar borra o que haxa agora:** pide confirmación, para os servizos e vólveos arrancar.
- A copia diaria automática actívase no panel (Administración → Copias).

## Actualizar

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Se `git pull` responde «You are not currently on a branch», o código está nunha versión concreta. Elixe a nova pola súa etiqueta, por exemplo `git fetch --tags && git checkout v2.1.2`, e executa despois `actualizar.sh`.

Isto fai, en orde:

1. unha copia de seguridade (`--sin-copia` para saltala);
2. para os servizos e copia o programa novo;
3. actualiza as dependencias de Python (mantén TensorFlow se estaba) e o esquema da base de datos;
4. volve arrancar.

Non toca `config.toml`, os datos nin o sitio de Apache. Se algo falla, volve arrancar os servizos.

## Desinstalar

```bash
sudo ./instalacion/desinstalar.sh             # quita programa, servizos e sitio; conserva datos e configuración
sudo ./instalacion/desinstalar.sh --purgar    # ademais BORRA datos, copias, configuración, táboas da base de datos e usuario
```

Sen `--purgar`, volver executar `instalar.sh` recupera a plataforma con todos os seus datos.

## Pasar de SQLite a MySQL máis adiante

En Administración → Base de datos cópiase todo a MySQL. Despois ponse en `config.toml` a liña que ensina o panel e reinícianse os servizos. Ver [administracion.md](administration.md).

## Abrir a plataforma fóra do centro

Primeiro le [Abrir a plataforma fóra do centro](installation.md#abrir-a-plataforma-fóra-do-centro-nat-e-https). Despois, co dominio público apuntando ao router e os portos 80 e 443 redirixidos ao servidor:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

O instalador pide o certificado con certbot e deixa Apache con redirección a HTTPS. O certificado renóvase só co temporizador `certbot.timer`; podes comprobalo con `sudo certbot renew --dry-run`.

Se a plataforma xa estaba instalada co certificado autoasinado, podes volver executar o instalador con esas opcións: conserva os datos e a configuración.

### Permitir só algúns enderezos IP

Se a plataforma só se usa desde o centro, ou desde o centro e algún outro sitio coñecido, pódese pechar ao resto de Internet. En `/etc/apache2/sites-available/entrenamodelosml.conf`, dentro do `<VirtualHost>` que ten `DocumentRoot`, engade antes de `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Cambia os enderezos pola rede do centro e polas IP públicas que queiras deixar entrar, e aplica o cambio:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Desde calquera outro enderezo, Apache contesta «Forbidden» (403). `actualizar.sh` non toca este ficheiro, pero `instalar.sh` vólveo escribir: se o executas outra vez, repite o cambio.

## Problemas frecuentes

| Que pasa | Que facer |
| --- | --- |
| O navegador non deixa usar a cámara nin o micrófono | Entra por `https://`, non por `http://`. Co certificado autoasinado, acepta o aviso a primeira vez ou instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confianza nos equipos |
| «A plataforma aínda non responde» ao final da instalación | `sudo journalctl -u entrenamodelosml-web -n 50`. Se di que o porto 8000 está ocupado, outro programa úsao: volve executar `instalar.sh` e elixirá outro (ver [portos ocupados](installation-existing-server.md#caso-3-portos-ocupados)) |
| Apache dá «503 Service Unavailable» | O servizo web está parado: `sudo systemctl restart entrenamodelosml-web` e mira o seu rexistro |
| Un adestramento queda «na cola» | `sudo systemctl status entrenamodelosml-trabajador`. O panel de administración (lapela *Servidor*) ensina se os traballadores dan sinais |
| Cambiei os traballadores no panel e non cambia nada | `sudo systemctl restart entrenamodelosml-trabajador` |
| Erro 413 ao importar un .zip grande | O límite de Apache é 1 GB (`LimitRequestBody` no sitio). A plataforma aplica ademais a cota do proxecto |
| pip falla con `CERTIFICATE_VERIFY_FAILED` | A rede do centro inspecciona HTTPS. Copia o seu certificado a `/usr/local/share/ca-certificates/`, executa `sudo update-ca-certificates` e repite con `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` non consegue o certificado | O dominio debe apuntar á IP pública do centro e o router debe pasar o porto 80 ao servidor. Proba desde fóra do centro (por exemplo, con datos do móbil) que `http://ml.micentro.es` chega |
| Non hai sitio no disco | Os datos están en `/var/lib/entrenamodelosml`. Revisa as copias antigas (`copias/`) e a caducidade de proxectos no panel |
| Esquecín o contrasinal do administrador | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` crea outro administrador; con el podes cambiar o contrasinal do primeiro |

Rexistros:

- A plataforma escribe no diario de systemd (`journalctl -u entrenamodelosml-web` e `-u entrenamodelosml-trabajador`) e en `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. A actividade dos usuarios vai aparte, en `registros/auditoria-AAAA-MM.log` (ver [Auditoría](administration.md#auditoría)).
- A instalación queda en `/var/log/entrenamodelosml-instalacion.log`.
- Apache escribe en `/var/log/apache2/entrenamodelosml-*.log`.
