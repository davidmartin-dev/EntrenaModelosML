# Teste rápido no Windows

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../prueba-windows.md).

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · **Português**

> **Isto é um mecanismo de teste, não uma instalação.** Serve para conhecer a plataforma num PC com Windows e para uma só pessoa a experimentar, nesse mesmo computador. Para a usar com uma turma é preciso instalá-la num servidor Linux: [instalação clássica](installation-classic.md) ou [com Docker](installation-docker.md).

## O que este teste não tem

- **Não é um serviço.** A plataforma funciona enquanto a janela do PowerShell estiver aberta. Não arranca sozinha ao ligar o computador.
- **Só funciona no próprio PC** (`http://localhost:8000`). Não tem HTTPS. Se fosse aberta à rede, os navegadores dos outros computadores não deixariam usar a câmara nem o microfone.
- **Sem GPU.** O TensorFlow só usa a GPU em Linux. Os treinos com redes neuronais usam o processador.
- **O painel de administração dá menos informação.** A CPU, a memória e o tempo ligado aparecem vazios, e o perfil de recursos recomendado pode não se ajustar ao computador.
- **Os scripts de `instalacion/` não servem** (instalar, atualizar, cópia e desinstalar). Precisam de bash, systemd e Apache.
- **Só SQLite.** A base de dados é um ficheiro dentro da pasta `datos`.
- **Não é testado habitualmente no Windows.** Se algo falhar, avisa nas [incidências do GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## O que é preciso

- Windows 10 ou 11 de 64 bits, 8 GB de RAM e uns 6 GB livres em disco.
- Ligação à Internet durante a instalação, para transferir o Python, as bibliotecas e as redes pré-treinadas.
- Permissão de administrador no computador, só para o passo 1.

## 1. Instalar as ferramentas

Abre o **PowerShell como administrador**: menu Iniciar, escreve «PowerShell», clique direito e «Executar como administrador». Copia estes comandos:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Isto instala:

- **Python 3.12**, que executa a plataforma.
- **Git**, para transferir o código.
- **ffmpeg**, que converte os sons.
- **As bibliotecas do Visual C++**, de que o TensorFlow precisa.

O último comando ativa os caminhos longos do Windows. Sem eles, a instalação do TensorFlow pode falhar.

Se o teu Windows não tem `winget`, transfere os programas à mão:

- [Python 3.12](https://www.python.org/downloads/windows/). No instalador, marca «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Descomprime-o e acrescenta a sua pasta `bin` ao PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Fecha o PowerShell** quando terminar, para que as mudanças do PATH se apliquem.

## 2. Transferir a plataforma

Abre uma janela **normal** do PowerShell, sem administrador, e escreve:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Sem Git também dá: no GitHub, «Code» → «Download ZIP». Descomprime-o e entra na pasta com `cd`.

## 3. Preparar o Python e instalar as bibliotecas

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- O primeiro comando cria um ambiente de Python próprio na pasta `venv`, sem mexer no resto do computador.
- `.[redes]` instala o TensorFlow, de que precisam a MobileNet, a YAMNet e as redes neuronais. Ocupa uns 2 GB e demora vários minutos.
- Se queres um teste mais leve, usa `pip install -e .`. Nesse caso só funcionam os algoritmos do scikit-learn: Naive Bayes e regressão logística para texto, e MFCC para áudio. Não fica nenhum de imagem, e não é preciso `descargar-pesos`.
- `descargar-pesos` transfere as redes pré-treinadas.

Os comandos chamam `venv\Scripts\…` diretamente, por isso não é preciso «ativar» o ambiente. Assim evita-se o bloqueio de scripts que o Windows traz.

## 4. Arrancar

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- A primeira linha permite iniciar sessão sem HTTPS.
- Abre **http://localhost:8000** no navegador. Da primeira vez aparece o assistente para criar a conta de administração.
- Para parar a plataforma, carrega em **Ctrl+C** no PowerShell.
- Para a voltar a arrancar noutro dia, abre o PowerShell, entra na pasta com `cd $HOME\EntrenaModelosML` e repete este passo.

Se o Windows perguntar pela firewall, podes cancelar. A plataforma só escuta no próprio computador.

## Atualizar e apagar

- **Atualizar:** para a plataforma, executa `git pull` e repete `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Apagar tudo:** apaga a pasta `EntrenaModelosML`. Os projetos, os modelos e a base de dados estão lá dentro, em `datos`. As ferramentas do passo 1 desinstalam-se em «Aplicações» nas Definições.

## Problemas frequentes

- **`py` não é reconhecido.** O Python não está no PATH. Fecha e abre o PowerShell. Se continuar igual, reinstala o Python marcando «Add python.exe to PATH».
- **A instalação do TensorFlow falha.** Verifica se usas o Python 3.12 (`py -3.12 --version`) e se ativaste os caminhos longos no passo 1. Se continuar a falhar, instala sem `[redes]`.
- **Ao enviar sons diz que o servidor não tem ffmpeg.** O ffmpeg não está no PATH. Verifica `ffmpeg -version` numa janela nova do PowerShell.
- **A porta 8000 está ocupada.** Usa outra: `venv\Scripts\entrenamodelosml servir --puerto 8080` e abre `http://localhost:8080`.
- **A página aparece em branco.** Recarrega com Ctrl+F5. Se continuar igual, avisa no GitHub com o que a consola do navegador mostrar (F12).
