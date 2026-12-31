# Várias escolas num servidor

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../multicentro.md).

Guia para a administração que quer servir **várias escolas** com uma só instalação (por exemplo, um servidor partilhado pelas escolas de uma zona) e para a direção de cada escola. O detalhe de cada ecrã está no [painel de administração](administration.md#escolas).

Com uma só escola não é preciso nada disto: a plataforma funciona como na 1.0 e não aparece nenhum seletor de escola.

## Como funciona

- Cada escola tem as suas **contas, grupos e projetos**. Ninguém de uma escola vê nada de outra: nem no painel, nem nas listas, nem na API.
- Os **alunos** entram como sempre, com o nome do projeto e a sua palavra-passe. Duas escolas podem ter um projeto com o mesmo nome; entra-se no que tem essa palavra-passe.
- A **administração** gere toda a instalação: as escolas, as suas quotas, os módulos e exportadores instalados, o servidor e as cópias completas.
- A **direção** (papel *Diretor/a*) gere a sua escola: os seus docentes, os seus grupos e projetos, que algoritmos e transferências nela se usam, a sua caducidade e as suas cópias. Não instala nada nem muda quotas.

| Quem | O que vê e o que faz |
| --- | --- |
| Administração | Tudo: escolas, quotas, módulos e exportadores, servidor, cópias completas, migração da base de dados, auditoria de todas as escolas |
| Direção | A sua escola: docentes, grupos e projetos, módulos e exportadores da escola, caducidade, cópias da escola, auditoria da escola |
| Docente | Os seus grupos e projetos |
| Alunos | O seu projeto |

![Escolas](../img/guia/pt/93-admin-centros.webp)

## Antes de começar

- **Um responsável pelo servidor.** A administração tem acesso aos dados de todas as escolas. Combinem por escrito quem é, que dados se guardam e durante quanto tempo, e revejam a página de *Termos e privacidade* (em `locales/paginas/terminos.es.md`) para que diga quem é o responsável pelo tratamento.
- **Recursos.** A fila de treinos é **uma só para todas as escolas**, por ordem de chegada. Um servidor de 16 GB sem GPU serve bem um ou dois grupos a treinar ao mesmo tempo. Se várias escolas o vão usar no mesmo horário, aumenta os trabalhadores e a memória (*Administração → Servidor*, perfil de recursos) e define quotas.
- **Espaço em disco.** Calcula o espaço de cada escola: as imagens e os sons ocupam muito mais do que os textos ou os números. As quotas por escola evitam que uma encha o disco de todas.

## Passo a passo (administração)

1. **Muda o nome da escola que já existe.** *Administração → Escolas*: o «Centro por defecto» é a tua (ou a primeira que usou a plataforma).
2. **Cria as outras escolas** no mesmo separador.
3. **Define as quotas** de cada escola (ícone do disco): espaço total e quota predefinida dos seus projetos.
4. **Cria uma conta de direção por escola.** *Administração → Contas e projetos*, com função *Diretor/a* e a sua escola. Envia a cada diretor ou diretora o seu utilizador e uma palavra-passe provisória por um canal seguro, e pede que a mude ao entrar.
5. **Ativa os módulos e exportadores** que todos vão usar (*Administração → Módulos*). Cada direção poderá desativar na sua escola os que não quiser.
6. **Ativa a cópia diária completa** (*Administração → Cópias*). As cópias da direção são só da sua escola e não substituem esta.

## Passo a passo (direção)

![Contas e projetos da escola](../img/guia/pt/81-centro-cuentas.webp)

1. Entra com a tua conta e muda a palavra-passe (*O meu perfil*).
2. **Cria as contas dos teus docentes** em *A minha escola → Contas e projetos*.
3. **Escolhe os algoritmos e transferências** da escola em *A minha escola → Módulos e exportadores*. Por exemplo, desativa as transferências para placas se a escola não as tiver.
4. **Decide a caducidade** em *A minha escola → Caducidade e quotas*: quantos dias sem uso passam antes de arquivar e de apagar os projetos. Se não definires nada, valem os dias do servidor.
5. **Transfere uma cópia da escola** no fim de cada período (*A minha escola → Cópias da escola*) e guarda-a fora do servidor.
6. **Consulta quem fez o quê** em *A minha escola → Auditoria*: entradas, mudanças, treinos e transferências da tua escola, com filtros por pessoa, grupo, atividade e datas (ver [Auditoria](administration.md#auditoria)).

## Situações frequentes

| Situação | O que fazer |
| --- | --- |
| Um docente muda de escola | A administração muda-o com *Mudar a função ou a escola*. Só é possível se não tiver grupos: antes, que outro docente da escola fique com eles ou que sejam arquivados |
| Uma escola deixa de usar a plataforma durante um tempo | *Desativar* a escola: ninguém dela pode entrar e nada se apaga. Quem tenta com a sua palavra-passe lê que a escola está desativada |
| Uma escola vai para o seu próprio servidor | A direção transfere uma cópia da escola; no servidor novo, vazio, restaura-se com `entrenamodelosml copia restaurar` e cria-se um administrador com `entrenamodelosml crear-admin`. Depois, a administração apaga a escola do servidor partilhado |
| Uma escola fica sem espaço | Os exemplos novos são recusados com o aviso «O espaço da escola está cheio». A administração aumenta a quota, ou a direção apaga projetos antigos |
| Sai a pessoa da direção | A administração nomeia outra conta *Diretor/a* e desativa a anterior |
| Um aluno não consegue entrar com um nome de projeto que existe noutra escola | É normal se a palavra-passe não coincidir: cada escola tem os seus projetos. Verifica o nome e a palavra-passe com o seu docente |
