# Tauler d'administració

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../administracion.md), val l'original.

El veuen només els comptes amb rol d'administrador, a *Administració*. Està en pestanyes. La direcció de cada centre té la seva pròpia vista, *El meu centre* (vegeu més avall). Totes les pantalles són també a la [guia visual](visual-guide.md#5-administració).

Totes les taules s'ordenen prement el títol d'una columna; una altra pulsació inverteix l'ordre. L'ordre, la cerca i la pàgina es recorden fins a tancar la sessió.

## Comptes i projectes

Docents, directors i administradors amb els seus recursos (textos, imatges, àudios, espai), alta de comptes, restablir contrasenyes, activar i desactivar, i la llista de tots els projectes. Amb més d'un centre apareixen la columna *Centre* i, en crear un compte, el selector de centre. El botó *Canvia el rol o el centre* nomena directors o mou un compte a un altre centre (només si no té grups).

![Comptes i projectes](../img/guia/ca/92-admin-cuentas.webp)

## Centres

Una instal·lació pot donar servei a diversos centres educatius (ADR 0015). Cada centre té els seus comptes, grups i projectes i no veu res dels altres. En instal·lar hi ha un sol centre, el «Centro por defecto» (canvia-li el nom), i tot funciona com a la 1.0: mentre hi hagi un sol centre no apareix cap selector.

![Centres](../img/guia/ca/93-admin-centros.webp)

- **Crear, canviar el nom, activar o desactivar i esborrar** centres. Desactivar un centre impedeix entrar als seus docents, a la seva direcció i al seu alumnat, sense esborrar res. Només s'esborra un centre buit.
- **Quotes** (icona del disc): espai total del centre (0 = sense límit) i quota per defecte dels seus projectes (buida = la del servidor). Quan s'omple l'espai del centre, els exemples nous es rebutgen amb l'avís «S'ha omplert l'espai del centre».
- **Gestionar** (icona de l'edifici) obre la vista del centre, la mateixa que veu la seva direcció.
- Al **Tauler**, el selector *Centre* ensenya tota la instal·lació o un centre.

### Què és de cada centre i què de tota la instal·lació

| De tota la instal·lació (administració) | De cada centre |
| --- | --- |
| Instal·lar i treure mòduls i exportadors, i les seves dependències | Habilitar-los o deshabilitar-los al centre (direcció) |
| Treballadors, perfil de recursos, èpoques màximes | Quotes del centre (les fixa l'administració) |
| Caducitat per defecte | Caducitat pròpia del centre (direcció) |
| Còpies diàries de tot, restaurar, migrar la base de dades | Còpies del centre, per descarregar-les (direcció) |

## El meu centre (direcció)

Els comptes amb rol *Director/a* veuen *El meu centre* al menú, amb cinc pestanyes:

- **Comptes i projectes**: els docents del centre (crear, restablir la contrasenya, activar i desactivar) i tots els projectes del centre. La direcció no nomena administradors ni altres directors.
- **Mòduls i exportadors**: els que l'administració té habilitats al servidor. Els que es deshabiliten aquí desapareixen del pas *Generar el model* o del pas *Baixades* als projectes del centre. El que l'administració no té habilitat no es pot habilitar aquí.
- **Caducitat i quotes**: dies propis per arxivar i esborrar els projectes sense ús (si no, valen els del servidor), amb la llista de projectes afectats; i l'espai usat davant de la quota.
- **Còpies del centre**: una còpia només amb els comptes, grups, projectes, exemples i models del centre. Es conserven les 5 últimes. Es restaura amb la mateixa ordre que les altres còpies, en una instal·lació buida (per exemple, per portar el centre al seu propi servidor); després es crea un administrador amb `entrenamodelosml crear-admin`. No porta contrasenyes d'administradors.
- **Auditoria**: l'activitat del seu centre, amb els mateixos filtres que l'administració (vegeu [Auditoria](#auditoria)).

El **Tauler** de la direcció resumeix el seu centre: comptes, grups, projectes, espai usat i la cua d'entrenaments dels seus projectes. La direcció també veu i gestiona els grups i projectes de tots els docents del seu centre.

![Mòduls i exportadors del centre](../img/guia/ca/82-centro-modulos.webp)

## Mòduls

![Instal·lar mòduls i llista d'algorismes](../img/guia/ca/95-admin-modulos.webp)

- **Instal·lar un mòdul o un exportador**: puja un .zip amb la carpeta del mòdul (o els seus fitxers a l'arrel). Si té `modulo.py` és un algorisme; si té `exportador.py`, un exportador. Es comprova abans de copiar-lo: res fora de la seva carpeta, 50 MB i 2000 fitxers com a màxim, manifest vàlid i `id` diferent dels integrats. Per substituir una versió instal·lada marca *Substituir si ja està instal·lat*.
- Un **algorisme** queda deshabilitat i es posa en cua la seva prova amb dades sintètiques de cada tipus (entrena, prediu i, si té destinacions, comprova el model portable). Si la passa, s'habilita sol (tret de `habilitar_al_instalar = false`); si falla, queda deshabilitat amb el motiu.
- Si li falten paquets de Python, la fila ofereix instal·lar-los amb `pip` a l'entorn del servidor (el mateix dels treballadors) i després el prova. Només s'accepten noms de paquet amb versió (`scikit-learn>=1.3`); d'opcions de pip, només l'índex de PyTorch sense CUDA (`pip_indice`) i `--ignore-requires-python` (`pip_ignorar_version_python`). Es pot desactivar amb `[modulos] instalar_dependencias = false`. El manifest pot indicar `paquetes_pip` quan el nom per a pip no coincideix amb el d'importació (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Deshabilitar** un algorisme el treu de la llista de l'alumnat. **Eliminar** (només els instal·lats) esborra la seva carpeta; els models ja entrenats es conserven, però no es poden provar ni descarregar fins a reinstal·lar-lo.
- **Exportadors**: es poden deshabilitar (la destinació l'atén un altre exportador o desapareix de *Baixades*) i eliminar els instal·lats. Si a un li falten paquets de Python, les seves destinacions no apareixen fins que s'instal·len amb el botó de la seva fila (el diàleg diu quant disc ocuparan).
- **Mòduls experimentals** (2.0): «Entén frases», «Detector de sons per a plaques», ESP-NN i ESP-DL no venen amb la plataforma. Descarrega el seu .zip de les *releases* del repositori (o crea'l amb `python modulos-experimentales/empaquetar.py`) i puja'l aquí. Porten l'etiqueta «Experimental» al tauler, en triar algorisme i a les baixades. ESP-DL necessita PyTorch (versió sense CUDA, uns 1,2 GB); «Entén frases» descarrega el seu model de frases (433 MB) la primera vegada que es fa servir. Vegeu `modulos-experimentales/README.md`.
- El mòdul d'exemple `ejemplos/modulos/texto_centroide` s'empaqueta amb `python ejemplos/modulos/empaquetar.py` i serveix per provar tot això.

Un mòdul és codi que executa el servidor: instal·la només mòduls de confiança.

## Servidor

![Estat del servidor i perfil de recursos](../img/guia/ca/97-admin-servidor.webp)

Processador, memòria, disc de dades, cua i treballadors vius (cada treballador dona un senyal cada 10 s; si passa un minut sense senyal deixa de comptar-se). S'actualitza cada 5 segons.

**Perfil de recursos**: petit, mitjà o gran, amb el recomanat segons nuclis i memòria.

| Perfil | Èpoques màximes | Quota per projecte | Entrades per prova |
|---|---|---|---|
| Petit (menys de 8 GB o de 4 fils) | 100 | 200 MB | 10 |
| Mitjà | 200 | 500 MB | 20 |
| Gran (32 GB i 12 fils o més) | sense límit | 1000 MB | 30 |

Els treballadors recomanats són la meitat dels fils, amb 4 GB per treballador i 8 com a màxim. Tots els valors es poden canviar a mà (perfil *Personalitzat*). Les èpoques màximes limiten el paràmetre d'èpoques de cada algorisme (`coste.parametro_epocas` del manifest). El nombre de treballadors s'aplica en reiniciar el servei; la resta, al moment.

**Límits per entrenament**: a la secció `[cola]` de `config.toml`, `max_minutos` i `max_memoria_mb` posen un topall de temps i de memòria a cada entrenament (0, el valor inicial, és sense límit). El que se'n passa s'atura i queda com a fallit, amb el motiu a la vista. Les pauses no compten. Una xarxa necessita al voltant de 1000 MB, així que no posis menys de 2000. S'apliquen en reiniciar el servei dels treballadors.

Els ajustos del tauler es desen a la base de dades (taula `ajustes`) i **manen sobre config.toml**. A config.toml queden els valors inicials.

**Versió nova:** una vegada al dia el servidor pregunta a GitHub quina és l'última versió publicada. Si és posterior a la instal·lada, la pàgina d'accés de docents ho diu, amb un enllaç per veure els canvis. Les versions de prova no compten i no s'envia cap dada. Sense sortida a internet no hi ha avís. Per treure'l, posa `avisar_versiones = false` a `[general]` de config.toml i reinicia el servei.

## Caducitat

![Caducitat dels projectes](../img/guia/ca/98-admin-caducidad.webp)

Per protecció de dades (RGPD): arxivar els projectes després de N dies sense que ningú hi entri i esborrar-los definitivament després de M dies arxivats. 0 desactiva cada pas; ve desactivada. *Veure a quins projectes afecta* ensenya la llista abans de desar. Es revisa cada hora mentre el servidor està en marxa; *Aplicar ara* ho fa al moment. Els projectes amb un entrenament en marxa o en cua no es toquen. Des de la consola: `entrenamodelosml caducidad --revisar` i `entrenamodelosml caducidad`. Els dies d'aquesta pestanya són els del servidor: els centres que fixen els seus a *El meu centre* fan servir els seus.

## Còpies de seguretat

![Còpies de seguretat](../img/guia/ca/99-admin-copias.webp)

Una còpia és un .zip a `<datos>/copias/` amb la base de dades (una còpia lògica, taula a taula, que val per a SQLite i MySQL) i els fitxers dels projectes i dels mòduls i exportadors instal·lats. No inclou memòries cau, xarxes preentrenades, registres (tampoc els d'auditoria) ni temporals.

- Des del tauler: crear (amb barra de progrés), descarregar i esborrar. Còpia diària opcional a l'hora triada, conservant les N últimes.
- Des de la consola: `entrenamodelosml copia crear`, `copia listar`.
- **Restaurar** només des de la consola, amb el servei aturat: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Ha de ser una instal·lació buida (o `--forzar`, que esborra el que hi hagi). Una còpia d'una versió anterior es restaura en una instal·lació nova: l'esquema s'actualitza abans de carregar les files.

## Base de dades

![Migrar a MySQL o MariaDB](../img/guia/ca/100-admin-bd.webp)

Amb SQLite, el tauler permet migrar a MySQL o MariaDB:

1. Crea una base de dades buida i un usuari:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. A *Base de dades*, escriu les dades i prem *Provar la connexió* i després *Migrar*. Es crea l'esquema, es copien totes les taules i es comprova que no falta cap fila. SQLite no es toca. Si la base de dades es comparteix amb altres aplicacions, escriu un prefix per a les taules (per exemple, `ml_`): vegeu [MySQL sense root](installation-existing-server.md#cas-4-mysql-sense-root-amb-una-base-de-dades-ja-creada).
3. Posa les línies que mostra el tauler a `[base_datos]` de config.toml i reinicia el servei.

Fes-ho quan no hi hagi classe: el que canviï durant la còpia no passa a MySQL. Des de la consola: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (amb `--prefijo ml_` si cal).

## Auditoria

![Auditoria de tota la instal·lació](../img/guia/ca/101-admin-auditoria.webp)

Què ha fet cada usuari, quan i des de quina adreça IP. L'administració veu tota la instal·lació; la direcció, a *El meu centre → Auditoria*, només el del seu centre.

### Buscar

Es mostren els registres més recents que compleixen **tots** els filtres. Sense filtres, els últims.

| Filtre | Què busca |
| --- | --- |
| Perfil | Administració, direcció, docent, alumnat, sistema (tasques automàtiques i consola) o desconegut (algú que no va arribar a entrar) |
| Usuari | Part del nom d'usuari, sense distingir majúscules ni accents. L'alumnat no té compte: el seu «usuari» és el nom del projecte |
| Centre | Un, o *Cap (tot el servidor)* per al que no és de cap centre. Només a l'administració |
| Grup | Part del nom del grup |
| Mòdul | Part del nom o de l'`id` de l'algorisme o exportador |
| Activitat | Un succés concret (*Model esborrat*) o tota una categoria (*Entrenaments i models (tot)*) |
| Des del dia, fins al dia | Tots dos dies inclosos, a l'hora del teu ordinador |
| Màxim de registres | 10, 20, 50, 100, 200, 500 o 1000. Si n'hi ha més, ho diu damunt de la taula |

Els títols de les columnes ordenen els registres mostrats. Els filtres es recorden fins a tancar la sessió. El que es va intentar i no es va fer apareix en vermell com a *No realitzat*, amb el motiu.

### Què es registra

| Categoria | Successos |
| --- | --- |
| Accessos | Entrades, entrades fallides, sortides, canvis de contrasenya i de perfil, accessos no permesos |
| Comptes, centres i grups | Crear, modificar i esborrar |
| Projectes | Crear, obrir (docents, direcció i administració), modificar, arxivar, restaurar, esborrar i exportar |
| Classes i exemples | Crear, modificar i esborrar classes; afegir, moure, llençar a la paperera, restaurar i esborrar exemples, amb el nombre d'exemples |
| Entrenaments i models | Demanar, pausar, reprendre, cancel·lar i com acaba cada entrenament; modificar, esborrar, provar i descarregar models |
| Mòduls i exportadors | Instal·lar, eliminar, habilitar, deshabilitar i comprovar; instal·lar els seus paquets |
| Servidor i còpies | Ajustos, caducitat, còpies i migració de la base de dades |

- **No es desen** contrasenyes, ni el contingut dels exemples, ni el que es prova. D'un canvi s'apunta quin camp ha canviat, no el valor.
- Consultar llistes i fitxes no es registra. Les proves seguides del mateix model s'agrupen (una per minut), i les vegades que s'obre un projecte, també (una cada 10 minuts).
- La direcció veu a més el que l'administració fa al seu centre. Una entrada fallida amb un nom de projecte que existeix en diversos centres no es pot atribuir a cap: només la veu l'administració.
- Un registre conserva els noms que hi havia llavors, encara que el compte o el grup ja no existeixin.

### Els fitxers

Els registres són fitxers de text a `<datos>/registros/`, un per mes: `auditoria-AAAA-MM.log`. Cada línia és un succés en JSON, amb l'hora en UTC, així que es poden llegir amb qualsevol eina:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Des del tauler no es poden canviar ni esborrar. Es conserven 12 mesos complets a més de l'actual; es canvia a `config.toml` i s'aplica en reiniciar:

```toml
[auditoria]
conservar_meses = 12   # 0 = sempre
```

Porten noms d'usuari i adreces IP, que són dades personals: no els desis més temps del necessari i explica-ho a la pàgina de *Termes i privacitat* (ja inclou un apartat; si canvies el termini, canvia'l també allà). Les còpies de seguretat no els inclouen: per desar-los a part, copia els fitxers. L'auditoria comença en instal·lar la 2.0 (la 2.0.0rc3, si vas fer servir les versions de prova); no hi ha registres d'abans.
