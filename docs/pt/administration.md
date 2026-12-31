# Painel de administração

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../administracion.md).

Só o veem as contas com papel de administrador, em *Administração*. Está em separadores. A direção de cada escola tem a sua própria vista, *A minha escola* (ver mais abaixo). Todos os ecrãs estão também no [guia visual](visual-guide.md#5-administração).

Todas as tabelas se ordenam carregando no título de uma coluna; outro toque inverte a ordem. A ordem, a pesquisa e a página são lembradas até terminar a sessão.

## Contas e projetos

Docentes, diretores e administradores com os seus recursos (textos, imagens, áudios, espaço), criação de contas, repor palavras-passe, ativar e desativar, e a lista de todos os projetos. Com mais de uma escola aparecem a coluna *Escola* e, ao criar uma conta, o seletor de escola. O botão *Mudar a função ou a escola* nomeia diretores ou muda uma conta para outra escola (só se não tiver grupos).

![Contas e projetos](../img/guia/pt/92-admin-cuentas.webp)

## Escolas

Uma instalação pode servir várias escolas (ADR 0015). Cada escola tem as suas contas, grupos e projetos e não vê nada das outras. Ao instalar há uma só escola, o «Centro por defecto» (muda-lhe o nome), e tudo funciona como na 1.0: enquanto houver uma só escola não aparece nenhum seletor.

![Escolas](../img/guia/pt/93-admin-centros.webp)

- **Criar, mudar o nome, ativar ou desativar e apagar** escolas. Desativar uma escola impede a entrada dos seus docentes, da sua direção e dos seus alunos, sem apagar nada. Só se apaga uma escola vazia.
- **Quotas** (ícone do disco): espaço total da escola (0 = sem limite) e quota predefinida dos seus projetos (vazia = a do servidor). Quando o espaço da escola se enche, os exemplos novos são recusados com o aviso «O espaço da escola está cheio».
- **Gerir** (ícone do edifício) abre a vista da escola, a mesma que a sua direção vê.
- No **Painel**, o seletor *Escola* mostra toda a instalação ou uma escola.

### O que é de cada escola e o que é de toda a instalação

| De toda a instalação (administração) | De cada escola |
| --- | --- |
| Instalar e remover módulos e exportadores, e as suas dependências | Ativá-los ou desativá-los na escola (direção) |
| Trabalhadores, perfil de recursos, épocas máximas | Quotas da escola (definidas pela administração) |
| Caducidade predefinida | Caducidade própria da escola (direção) |
| Cópias diárias de tudo, restaurar, migrar a base de dados | Cópias da escola, para as transferir (direção) |

## A minha escola (direção)

As contas com papel *Diretor/a* veem *A minha escola* no menu, com cinco separadores:

- **Contas e projetos**: os docentes da escola (criar, repor a palavra-passe, ativar e desativar) e todos os projetos da escola. A direção não nomeia administradores nem outros diretores.
- **Módulos e exportadores**: os que a administração tem ativados no servidor. Os que se desativam aqui desaparecem do passo *Gerar modelo* ou do passo *Transferências* nos projetos da escola. O que a administração não tem ativado não se pode ativar aqui.
- **Caducidade e quotas**: dias próprios para arquivar e apagar os projetos sem uso (se não, valem os do servidor), com a lista de projetos afetados; e o espaço usado face à quota.
- **Cópias da escola**: uma cópia só com as contas, grupos, projetos, exemplos e modelos da escola. Conservam-se as 5 últimas. Restaura-se com o mesmo comando que as outras cópias, numa instalação vazia (por exemplo, para levar a escola para o seu próprio servidor); depois cria-se um administrador com `entrenamodelosml crear-admin`. Não leva palavras-passe de administradores.
- **Auditoria**: a atividade da sua escola, com os mesmos filtros que a administração (ver [Auditoria](#auditoria)).

O **Painel** da direção resume a sua escola: contas, grupos, projetos, espaço usado e a fila de treinos dos seus projetos. A direção também vê e gere os grupos e projetos de todos os docentes da sua escola.

![Módulos e exportadores da escola](../img/guia/pt/82-centro-modulos.webp)

## Módulos

![Instalar módulos e lista de algoritmos](../img/guia/pt/95-admin-modulos.webp)

- **Instalar um módulo ou um exportador**: envia um .zip com a pasta do módulo (ou os seus ficheiros na raiz). Se tiver `modulo.py` é um algoritmo; se tiver `exportador.py`, um exportador. É verificado antes de ser copiado: nada fora da sua pasta, 50 MB e 2000 ficheiros no máximo, manifesto válido e `id` diferente dos integrados. Para substituir uma versão instalada marca *Substituir se já estiver instalado*.
- Um **algoritmo** fica desativado e põe-se em fila o seu teste com dados sintéticos de cada tipo (treina, prevê e, se tiver destinos, verifica o modelo portátil). Se passar, ativa-se sozinho (salvo `habilitar_al_instalar = false`); se falhar, fica desativado com o motivo.
- Se lhe faltarem pacotes de Python, a linha oferece instalá-los com `pip` no ambiente do servidor (o mesmo dos trabalhadores) e depois testa-o. Só se aceitam nomes de pacote com versão (`scikit-learn>=1.3`); das opções do pip, só o índice do PyTorch sem CUDA (`pip_indice`) e `--ignore-requires-python` (`pip_ignorar_version_python`). Pode-se desativar com `[modulos] instalar_dependencias = false`. O manifesto pode indicar `paquetes_pip` quando o nome para o pip não coincide com o de importação (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Desativar** um algoritmo retira-o da lista dos alunos. **Eliminar** (só os instalados) apaga a sua pasta; os modelos já treinados conservam-se, mas não se podem testar nem transferir até o reinstalar.
- **Exportadores**: podem-se desativar (o destino passa a outro exportador ou desaparece de *Transferências*) e eliminar os instalados. Se a um lhe faltarem pacotes de Python, os seus destinos não aparecem até os instalar com o botão da sua linha (o diálogo diz quanto disco vão ocupar).
- **Módulos experimentais** (2.0): «Entende frases», «Detetor de sons para placas», ESP-NN e ESP-DL não vêm com a plataforma. Transfere o seu .zip das *releases* do repositório (ou cria-o com `python modulos-experimentales/empaquetar.py`) e envia-o aqui. Levam a etiqueta «Experimental» no painel, ao escolher algoritmo e nas transferências. ESP-DL precisa do PyTorch (versão sem CUDA, uns 1,2 GB); «Entende frases» transfere o seu modelo de frases (433 MB) da primeira vez que se usa. Ver `modulos-experimentales/README.md`.
- O módulo de exemplo `ejemplos/modulos/texto_centroide` empacota-se com `python ejemplos/modulos/empaquetar.py` e serve para testar tudo isto.

Um módulo é código que o servidor executa: instala só módulos de confiança.

## Servidor

![Estado do servidor e perfil de recursos](../img/guia/pt/97-admin-servidor.webp)

Processador, memória, disco de dados, fila e trabalhadores vivos (cada trabalhador dá sinal a cada 10 s; se passar um minuto sem sinal deixa de contar). Atualiza-se a cada 5 segundos.

**Perfil de recursos**: pequeno, médio ou grande, com o recomendado segundo os núcleos e a memória.

| Perfil | Épocas máximas | Quota por projeto | Entradas por teste |
|---|---|---|---|
| Pequeno (menos de 8 GB ou de 4 threads) | 100 | 200 MB | 10 |
| Médio | 200 | 500 MB | 20 |
| Grande (32 GB e 12 threads ou mais) | sem limite | 1000 MB | 30 |

Os trabalhadores recomendados são metade das threads, com 4 GB por trabalhador e 8 no máximo. Todos os valores se podem mudar à mão (perfil *Personalizado*). As épocas máximas limitam o parâmetro de épocas de cada algoritmo (`coste.parametro_epocas` do manifesto). O número de trabalhadores aplica-se ao reiniciar o serviço; o resto, de imediato.

**Limites por treino**: na secção `[cola]` de `config.toml`, `max_minutos` e `max_memoria_mb` põem um limite de tempo e de memória a cada treino (0, o valor inicial, é sem limite). O que o ultrapassar é parado e fica como falhado, com o motivo à vista. As pausas não contam. Uma rede precisa de cerca de 1000 MB, por isso não ponhas menos de 2000. Aplicam-se ao reiniciar o serviço dos trabalhadores.

As definições do painel guardam-se na base de dados (tabela `ajustes`) e **mandam sobre config.toml**. Em config.toml ficam os valores iniciais.

**Versão nova:** uma vez por dia o servidor pergunta ao GitHub qual é a última versão publicada. Se for posterior à instalada, a página de acesso dos docentes di-lo, com uma ligação para ver as mudanças. As versões de teste não contam e não se envia nenhum dado. Sem saída para a internet não há aviso. Para o retirar, põe `avisar_versiones = false` em `[general]` de config.toml e reinicia o serviço.

## Caducidade

![Caducidade dos projetos](../img/guia/pt/98-admin-caducidad.webp)

Por proteção de dados (RGPD): arquivar os projetos após N dias sem ninguém entrar e apagá-los definitivamente após M dias arquivados. 0 desativa cada passo; vem desativada. *Ver que projetos são afetados* mostra a lista antes de guardar. É revista de hora a hora enquanto o servidor está a funcionar; *Aplicar agora* fá-lo no momento. Os projetos com um treino em curso ou em fila não são tocados. Na consola: `entrenamodelosml caducidad --revisar` e `entrenamodelosml caducidad`. Os dias deste separador são os do servidor: as escolas que definem os seus em *A minha escola* usam os seus.

## Cópias de segurança

![Cópias de segurança](../img/guia/pt/99-admin-copias.webp)

Uma cópia é um .zip em `<datos>/copias/` com a base de dados (uma cópia lógica, tabela a tabela, que vale para SQLite e MySQL) e os ficheiros dos projetos e dos módulos e exportadores instalados. Não inclui caches, redes pré-treinadas, registos (nem os de auditoria) nem temporários.

- No painel: criar (com barra de progresso), transferir e apagar. Cópia diária opcional à hora escolhida, conservando as N últimas.
- Na consola: `entrenamodelosml copia crear`, `copia listar`.
- **Restaurar** só na consola, com o serviço parado: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Deve ser uma instalação vazia (ou `--forzar`, que apaga o que houver). Uma cópia de uma versão anterior restaura-se numa instalação nova: o esquema é atualizado antes de carregar as linhas.

## Base de dados

![Migrar para MySQL ou MariaDB](../img/guia/pt/100-admin-bd.webp)

Com SQLite, o painel permite migrar para MySQL ou MariaDB:

1. Cria uma base de dados vazia e um utilizador:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. Em *Base de dados*, escreve os dados e carrega em *Testar a ligação* e depois em *Migrar*. Cria-se o esquema, copiam-se todas as tabelas e verifica-se que não falta nenhuma linha. O SQLite não é alterado. Se a base de dados for partilhada com outras aplicações, escreve um prefixo para as tabelas (por exemplo, `ml_`): ver [MySQL sem root](installation-existing-server.md#caso-4-mysql-sem-root-com-uma-base-de-dados-já-criada).
3. Põe as linhas que o painel mostra em `[base_datos]` de config.toml e reinicia o serviço.

Fá-lo quando não houver aulas: o que mudar durante a cópia não passa para MySQL. Na consola: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (com `--prefijo ml_` se for preciso).

## Auditoria

![Auditoria de toda a instalação](../img/guia/pt/101-admin-auditoria.webp)

O que fez cada utilizador, quando e a partir de que endereço IP. A administração vê toda a instalação; a direção, em *A minha escola → Auditoria*, só o da sua escola.

### Procurar

Mostram-se os registos mais recentes que cumprem **todos** os filtros. Sem filtros, os últimos.

| Filtro | O que procura |
| --- | --- |
| Perfil | Administração, direção, docente, alunos, sistema (tarefas automáticas e consola) ou desconhecido (alguém que não chegou a entrar) |
| Utilizador | Parte do nome de utilizador, sem distinguir maiúsculas nem acentos. Os alunos não têm conta: o seu «utilizador» é o nome do projeto |
| Escola | Uma, ou *Nenhuma (todo o servidor)* para o que não é de nenhuma escola. Só na administração |
| Grupo | Parte do nome do grupo |
| Módulo | Parte do nome ou do `id` do algoritmo ou exportador |
| Atividade | Um acontecimento concreto (*Modelo eliminado*) ou toda uma categoria (*Treinos e modelos (tudo)*) |
| Desde o dia, até ao dia | Ambos os dias incluídos, na hora do teu computador |
| Máximo de registos | 10, 20, 50, 100, 200, 500 ou 1000. Se houver mais, é indicado por cima da tabela |

Os títulos das colunas ordenam os registos mostrados. Os filtros são lembrados até terminar a sessão. O que se tentou e não se fez aparece a vermelho como *Não realizado*, com o motivo.

### O que se regista

| Categoria | Acontecimentos |
| --- | --- |
| Acessos | Entradas, entradas falhadas, saídas, mudanças de palavra-passe e de perfil, acessos não permitidos |
| Contas, escolas e grupos | Criar, modificar e apagar |
| Projetos | Criar, abrir (docentes, direção e administração), modificar, arquivar, restaurar, apagar e exportar |
| Classes e exemplos | Criar, modificar e apagar classes; acrescentar, mover, deitar no lixo, restaurar e apagar exemplos, com o número de exemplos |
| Treinos e modelos | Pedir, pausar, retomar, cancelar e como acaba cada treino; modificar, apagar, testar e transferir modelos |
| Módulos e exportadores | Instalar, eliminar, ativar, desativar e verificar; instalar os seus pacotes |
| Servidor e cópias | Definições, caducidade, cópias e migração da base de dados |

- **Não se guardam** palavras-passe, nem o conteúdo dos exemplos, nem o que se testa. De uma mudança anota-se que campo mudou, não o valor.
- Consultar listas e fichas não se regista. Os testes seguidos do mesmo modelo agrupam-se (um por minuto), e as vezes que se abre um projeto, também (uma a cada 10 minutos).
- A direção vê ainda o que a administração faz na sua escola. Uma entrada falhada com um nome de projeto que existe em várias escolas não se pode atribuir a nenhuma: só a administração a vê.
- Um registo conserva os nomes que havia então, mesmo que a conta ou o grupo já não existam.

### Os ficheiros

Os registos são ficheiros de texto em `<datos>/registros/`, um por mês: `auditoria-AAAA-MM.log`. Cada linha é um acontecimento em JSON, com a hora em UTC, por isso podem-se ler com qualquer ferramenta:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

No painel não se podem mudar nem apagar. Conservam-se 12 meses completos além do atual; muda-se em `config.toml` e aplica-se ao reiniciar:

```toml
[auditoria]
conservar_meses = 12   # 0 = sempre
```

Contêm nomes de utilizador e endereços IP, que são dados pessoais: não os guardes mais tempo do que o necessário e explica-o na página de *Termos e privacidade* (já inclui uma secção; se mudares o prazo, muda-o também aí). As cópias de segurança não os incluem: para os guardar à parte, copia os ficheiros. A auditoria começa ao instalar a 2.0 (a 2.0.0rc3, se usaste as versões de teste); não há registos anteriores.
