# Panel de administración

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../administracion.md), vale o orixinal.

Veno só as contas con rol de administrador, en *Administración*. Está en lapelas. A dirección de cada centro ten a súa propia vista, *O meu centro* (ver máis abaixo). Todas as pantallas están tamén na [guía visual](visual-guide.md#5-administración).

Todas as táboas se ordenan premendo o título dunha columna; outra pulsación inviste a orde. A orde, a busca e a páxina lémbranse ata pechar a sesión.

## Contas e proxectos

Docentes, directores e administradores cos seus recursos (textos, imaxes, audios, espazo), alta de contas, restablecer contrasinais, activar e desactivar, e a lista de todos os proxectos. Con máis dun centro aparecen a columna *Centro* e, ao crear unha conta, o selector de centro. O botón *Cambiar o rol ou o centro* nomea directores ou move unha conta a outro centro (só se non ten grupos).

![Contas e proxectos](../img/guia/gl/92-admin-cuentas.webp)

## Centros

Unha instalación pode dar servizo a varios centros educativos (ADR 0015). Cada centro ten as súas contas, grupos e proxectos e non ve nada dos demais. Ao instalar hai un só centro, o «Centro por defecto» (cámbialle o nome), e todo funciona como na 1.0: mentres haxa un só centro non aparece ningún selector.

![Centros](../img/guia/gl/93-admin-centros.webp)

- **Crear, renomear, activar ou desactivar e borrar** centros. Desactivar un centro impide entrar aos seus docentes, á súa dirección e ao seu alumnado, sen borrar nada. Só se borra un centro baleiro.
- **Cotas** (icona do disco): espazo total do centro (0 = sen límite) e cota por defecto dos seus proxectos (baleira = a do servidor). Ao encherse o espazo do centro, os exemplos novos rexéitanse co aviso «Encheuse o espazo do centro».
- **Xestionar** (icona do edificio) abre a vista do centro, a mesma que ve a súa dirección.
- No **Panel**, o selector *Centro* ensina toda a instalación ou un centro.

### Que é de cada centro e que de toda a instalación

| De toda a instalación (administración) | De cada centro |
| --- | --- |
| Instalar e quitar módulos e exportadores, e as súas dependencias | Habilitalos ou deshabilitalos no centro (dirección) |
| Traballadores, perfil de recursos, épocas máximas | Cotas do centro (fíxaas a administración) |
| Caducidade por defecto | Caducidade propia do centro (dirección) |
| Copias diarias de todo, restaurar, migrar a base de datos | Copias do centro, para descargalas (dirección) |

## O meu centro (dirección)

As contas con rol *Director/a* ven *O meu centro* no menú, con cinco lapelas:

- **Contas e proxectos**: os docentes do centro (crear, restablecer o contrasinal, activar e desactivar) e todos os proxectos do centro. A dirección non nomea administradores nin outros directores.
- **Módulos e exportadores**: os que a administración ten habilitados no servidor. Os que se deshabilitan aquí desaparecen do paso *Xerar modelo* ou do paso *Descargas* nos proxectos do centro. O que a administración non ten habilitado non se pode habilitar aquí.
- **Caducidade e cotas**: días propios para arquivar e borrar os proxectos sen uso (se non, valen os do servidor), coa lista de proxectos afectados; e o espazo usado fronte á cota.
- **Copias do centro**: unha copia só coas contas, grupos, proxectos, exemplos e modelos do centro. Consérvanse as 5 últimas. Restáurase co mesmo comando que as demais copias, nunha instalación baleira (por exemplo, para levar o centro ao seu propio servidor); despois créase un administrador con `entrenamodelosml crear-admin`. Non leva contrasinais de administradores.
- **Auditoría**: a actividade do seu centro, cos mesmos filtros que a administración (ver [Auditoría](#auditoría)).

O **Panel** da dirección resume o seu centro: contas, grupos, proxectos, espazo usado e a cola de adestramentos dos seus proxectos. A dirección tamén ve e xestiona os grupos e proxectos de todos os docentes do seu centro.

![Módulos e exportadores do centro](../img/guia/gl/82-centro-modulos.webp)

## Módulos

![Instalar módulos e lista de algoritmos](../img/guia/gl/95-admin-modulos.webp)

- **Instalar un módulo ou un exportador**: sube un .zip co cartafol do módulo (ou os seus ficheiros na raíz). Se ten `modulo.py` é un algoritmo; se ten `exportador.py`, un exportador. Compróbase antes de copialo: nada fóra do seu cartafol, 50 MB e 2000 ficheiros como moito, manifesto válido e `id` distinto dos integrados. Para substituír unha versión instalada marca *Substituír se xa está instalado*.
- Un **algoritmo** queda deshabilitado e ponse na cola a súa proba con datos sintéticos de cada tipo (adestra, predí e, se ten destinos, comproba o modelo portable). Se a pasa, habilítase só (salvo `habilitar_al_instalar = false`); se falla, queda deshabilitado co motivo.
- Se lle faltan paquetes de Python, a fila ofrece instalalos con `pip` no contorno do servidor (o mesmo dos traballadores) e despois próbao. Só se aceptan nomes de paquete con versión (`scikit-learn>=1.3`); de opcións de pip, só o índice de PyTorch sen CUDA (`pip_indice`) e `--ignore-requires-python` (`pip_ignorar_version_python`). Pódese desactivar con `[modulos] instalar_dependencias = false`. O manifesto pode indicar `paquetes_pip` cando o nome para pip non coincide co de importación (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Deshabilitar** un algoritmo quítao da lista do alumnado. **Eliminar** (só os instalados) borra o seu cartafol; os modelos xa adestrados consérvanse, pero non se poden probar nin descargar ata reinstalalo.
- **Exportadores**: pódense deshabilitar (o destino aténdeo outro exportador ou desaparece de *Descargas*) e eliminar os instalados. Se a un lle faltan paquetes de Python, os seus destinos non aparecen ata instalalos co botón da súa fila (o diálogo di canto disco ocuparán).
- **Módulos experimentais** (2.0): «Entende frases», «Detector de sons para placas», ESP-NN e ESP-DL non veñen coa plataforma. Descarga o seu .zip das *releases* do repositorio (ou créao con `python modulos-experimentales/empaquetar.py`) e súbeo aquí. Levan a etiqueta «Experimental» no panel, ao elixir algoritmo e nas descargas. ESP-DL necesita PyTorch (versión sen CUDA, uns 1,2 GB); «Entende frases» descarga o seu modelo de frases (433 MB) a primeira vez que se usa. Ver `modulos-experimentales/README.md`.
- O módulo de exemplo `ejemplos/modulos/texto_centroide` empaquétase con `python ejemplos/modulos/empaquetar.py` e serve para probar todo isto.

Un módulo é código que executa o servidor: instala só módulos de confianza.

## Servidor

![Estado do servidor e perfil de recursos](../img/guia/gl/97-admin-servidor.webp)

Procesador, memoria, disco de datos, cola e traballadores vivos (cada traballador dá un sinal cada 10 s; se pasa un minuto sen sinal deixa de contarse). Actualízase cada 5 segundos.

**Perfil de recursos**: pequeno, medio ou grande, co recomendado segundo núcleos e memoria.

| Perfil | Épocas máximas | Cota por proxecto | Entradas por proba |
|---|---|---|---|
| Pequeno (menos de 8 GB ou de 4 fíos) | 100 | 200 MB | 10 |
| Medio | 200 | 500 MB | 20 |
| Grande (32 GB e 12 fíos ou máis) | sen límite | 1000 MB | 30 |

Os traballadores recomendados son a metade dos fíos, con 4 GB por traballador e 8 como moito. Todos os valores se poden cambiar a man (perfil *Personalizado*). As épocas máximas limitan o parámetro de épocas de cada algoritmo (`coste.parametro_epocas` do manifesto). O número de traballadores aplícase ao reiniciar o servizo; o demais, ao momento.

**Límites por adestramento**: na sección `[cola]` de `config.toml`, `max_minutos` e `max_memoria_mb` poñen un tope de tempo e de memoria a cada adestramento (0, o valor inicial, é sen límite). O que se pasa detense e queda como errado, co motivo á vista. As pausas non contan. Unha rede necesita arredor de 1000 MB, así que non poñas menos de 2000. Aplícanse ao reiniciar o servizo dos traballadores.

Os axustes do panel gárdanse na base de datos (táboa `ajustes`) e **mandan sobre config.toml**. En config.toml quedan os valores iniciais.

**Versión nova:** unha vez ao día o servidor pregunta a GitHub cal é a última versión publicada. Se é posterior á instalada, a páxina de acceso de docentes dío, cunha ligazón para ver os cambios. As versións de proba non contan e non se envía ningún dato. Sen saída a internet non hai aviso. Para quitalo, pon `avisar_versiones = false` en `[general]` de config.toml e reinicia o servizo.

## Caducidade

![Caducidade dos proxectos](../img/guia/gl/98-admin-caducidad.webp)

Por protección de datos (RXPD): arquivar os proxectos tras N días sen que ninguén entre e borralos definitivamente tras M días arquivados. 0 desactiva cada paso; vén desactivada. *Ver a que proxectos afecta* ensina a lista antes de gardar. Revísase cada hora mentres o servidor está en marcha; *Aplicar agora* faino no momento. Os proxectos cun adestramento en marcha ou na cola non se tocan. Desde a consola: `entrenamodelosml caducidad --revisar` e `entrenamodelosml caducidad`. Os días desta lapela son os do servidor: os centros que fixan os seus en *O meu centro* usan os seus.

## Copias de seguridade

![Copias de seguridade](../img/guia/gl/99-admin-copias.webp)

Unha copia é un .zip en `<datos>/copias/` coa base de datos (unha copia lóxica, táboa a táboa, que vale para SQLite e MySQL) e os ficheiros dos proxectos e dos módulos e exportadores instalados. Non inclúe cachés, redes preadestradas, rexistros (tampouco os de auditoría) nin temporais.

- Desde o panel: crear (con barra de progreso), descargar e borrar. Copia diaria opcional á hora elixida, conservando as N últimas.
- Desde a consola: `entrenamodelosml copia crear`, `copia listar`.
- **Restaurar** só desde a consola, co servizo parado: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Debe ser unha instalación baleira (ou `--forzar`, que borra o que haxa). Unha copia dunha versión anterior restáurase nunha instalación nova: o esquema actualízase antes de cargar as filas.

## Base de datos

![Migrar a MySQL ou MariaDB](../img/guia/gl/100-admin-bd.webp)

Con SQLite, o panel permite migrar a MySQL ou MariaDB:

1. Crea unha base de datos baleira e un usuario:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. En *Base de datos*, escribe os datos e preme *Probar a conexión* e logo *Migrar*. Créase o esquema, cópianse todas as táboas e compróbase que non falta ningunha fila. SQLite non se toca. Se a base de datos se comparte con outras aplicacións, escribe un prefixo para as táboas (por exemplo, `ml_`): ver [MySQL sen root](installation-existing-server.md#caso-4-mysql-sen-root-cunha-base-de-datos-xa-creada).
3. Pon as liñas que mostra o panel en `[base_datos]` de config.toml e reinicia o servizo.

Faino cando non haxa clase: o que cambie durante a copia non pasa a MySQL. Desde a consola: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (con `--prefijo ml_` se fai falta).

## Auditoría

![Auditoría de toda a instalación](../img/guia/gl/101-admin-auditoria.webp)

Que fixo cada usuario, cando e desde que enderezo IP. A administración ve toda a instalación; a dirección, en *O meu centro → Auditoría*, só o do seu centro.

### Buscar

Móstranse os rexistros máis recentes que cumpren **todos** os filtros. Sen filtros, os últimos.

| Filtro | Que busca |
| --- | --- |
| Perfil | Administración, dirección, docente, alumnado, sistema (tarefas automáticas e consola) ou descoñecido (alguén que non chegou a entrar) |
| Usuario | Parte do nome de usuario, sen distinguir maiúsculas nin tiles. O alumnado non ten conta: o seu «usuario» é o nome do proxecto |
| Centro | Un, ou *Ningún (todo o servidor)* para o que non é de ningún centro. Só na administración |
| Grupo | Parte do nome do grupo |
| Módulo | Parte do nome ou do `id` do algoritmo ou exportador |
| Actividade | Un suceso concreto (*Modelo borrado*) ou toda unha categoría (*Adestramentos e modelos (todo)*) |
| Desde o día, ata o día | Os dous días incluídos, na hora do teu ordenador |
| Máximo de rexistros | 10, 20, 50, 100, 200, 500 ou 1000. Se hai máis, dío enriba da táboa |

Os títulos das columnas ordenan os rexistros mostrados. Os filtros lémbranse ata pechar a sesión. O que se intentou e non se fixo aparece en vermello como *Non realizado*, co motivo.

### Que se rexistra

| Categoría | Sucesos |
| --- | --- |
| Accesos | Entradas, entradas erradas, saídas, cambios de contrasinal e de perfil, accesos non permitidos |
| Contas, centros e grupos | Crear, modificar e borrar |
| Proxectos | Crear, abrir (docentes, dirección e administración), modificar, arquivar, restaurar, borrar e exportar |
| Clases e exemplos | Crear, modificar e borrar clases; engadir, mover, tirar á papeleira, restaurar e borrar exemplos, co número de exemplos |
| Adestramentos e modelos | Pedir, pausar, retomar, cancelar e como acaba cada adestramento; modificar, borrar, probar e descargar modelos |
| Módulos e exportadores | Instalar, eliminar, habilitar, deshabilitar e comprobar; instalar os seus paquetes |
| Servidor e copias | Axustes, caducidade, copias e migración da base de datos |

- **Non se gardan** contrasinais, nin o contido dos exemplos, nin o que se proba. Dun cambio apúntase que campo cambiou, non o valor.
- Consultar listas e fichas non se rexistra. As probas seguidas do mesmo modelo agrúpanse (unha por minuto), e as veces que se abre un proxecto, tamén (unha cada 10 minutos).
- A dirección ve ademais o que a administración fai no seu centro. Unha entrada errada cun nome de proxecto que existe en varios centros non se pode atribuír a ningún: só a ve a administración.
- Un rexistro conserva os nomes que había entón, aínda que a conta ou o grupo xa non existan.

### Os ficheiros

Os rexistros son ficheiros de texto en `<datos>/registros/`, un por mes: `auditoria-AAAA-MM.log`. Cada liña é un suceso en JSON, coa hora en UTC, así que se poden ler con calquera ferramenta:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Desde o panel non se poden cambiar nin borrar. Consérvanse 12 meses completos ademais do actual; cámbiase en `config.toml` e aplícase ao reiniciar:

```toml
[auditoria]
conservar_meses = 12   # 0 = sempre
```

Levan nomes de usuario e enderezos IP, que son datos persoais: non os gardes máis tempo do necesario e cóntao na páxina de *Termos e privacidade* (xa inclúe un apartado; se cambias o prazo, cámbiao tamén aí). As copias de seguridade non os inclúen: para gardalos aparte, copia os ficheiros. A auditoría empeza ao instalar a 2.0 (a 2.0.0rc3, se usaches as versións de proba); non hai rexistros de antes.
