# 🎥 OBS IRL Stream Manager & Supervisor

Sistema automatizado de gerenciamento e supervisão de lives IRL (In Real Life) com suporte a transição automática de cenas no OBS Studio por perda de sinal, controle via Telegram Bot, servidor **MediaMTX** e rede privada **Tailscale**.

---

## 📋 Conteúdo

- [Recursos do Sistema](#-recursos-do-sistema)
- [Pré-requisitos](#-pré-requisitos)
- [Como obter as chaves do Telegram](#-como-obter-as-chaves-do-telegram)
  - [1. Criando o Bot e pegando o Token](#1-criando-o-bot-e-pegando-o-token)
  - [2. Descobrindo o seu Chat ID](#2-descobrindo-o-seu-chat-id)
- [Instalação](#-instalação)
  - [🐧 Instalação no Linux (Ubuntu / Debian / Raspberry Pi / Orange Pi)](#-instalação-no-linux)
  - [🪟 Instalação no Windows](#-instalação-no-windows)
- [Primeira Execução e Configuração](#-primeira-execução-e-configuração)
- [Comandos do Bot do Telegram](#-comandos-do-bot-do-telegram)

---

## 🚀 Recursos do Sistema

- 📡 **Monitoramento em Tempo Real:** Detecta automaticamente a perda de sinal da câmera do celular.
- 🎬 **Troca Automática de Cenas:** Alterna entre as cenas do OBS (Estrada, Sinal Fraco, Queda Total, Abertura e Encerramento).
- 🤖 **Controle Remoto via Telegram:** Inicie e encerre a live diretamente pelo chat.
- 🔒 **Segurança Privada:** Apenas o seu Chat ID tem permissão para enviar comandos ao sistema.
- 🌐 **MediaMTX + Tailscale:** Servidor de streaming local configurado para rodar em rede mesh segura.

---

## 🛠️ Pré-requisitos

Antes de iniciar a instalação, certifique-se de ter:

1. **Python 3.10 ou superior** instalado no computador.
2. **OBS Studio** instalado com a opção **WebSocket Server** ativada:
   - No OBS Studio, vá em `Ferramentas` -> `Configurações do WebSocket Server`.
   - Marque **Habilitar o servidor WebSocket**.
   - Defina a porta (padrão: `4455`) e defina uma **Senha de Acesso**.

---

## 🔑 Como obter as chaves do Telegram

### 1. Criando o Bot e pegando o Token

1. Abra o Telegram e procure por `@BotFather`.
2. Clique em **Começar** (ou envie o comando `/start`).
3. Envie o comando `/newbot`.
4. Digite um **nome** para o seu bot (exemplo: `Meu Supervisor de Live`).
5. Digite um **nome de usuário** para o bot que termine com `bot` (exemplo: `meu_irl_live_bot`).
6. O `@BotFather` responderá enviando o seu **HTTP API TOKEN** (algo no formato `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`). Guarde essa chave!

---

### 2. Descobrindo o seu Chat ID

Para garantir que **apenas você** consiga controlar o sistema:

1. No Telegram, procure pelo bot `@userinfobot`.
2. Clique em **Começar** (ou envie o comando `/start`).
3. O bot responderá com uma lista de dados. Copie o número indicado em **`Id:`** (exemplo: `6905990970`).

---

## 💻 Instalação

### 🐧 Instalação no Linux

1. Abra o Terminal e clone/baixe o repositório em seu computador:
   ```bash
   git clone [https://github.com/barrabrunoo/IRLSetup.git](https://github.com/barrabrunoo/IRLSetup.git)
   cd IRLSetup


## 🪟 Instalação no Windows

1.  Abra o menu Iniciar, digite PowerShell, clique com o botão direito nele e escolha Executar como Administrador.

2.  Execute o comando abaixo para liberar a execução de scripts no PowerShell (caso necessário):

### Powershell

    Set-ExecutionPolicy Unrestricted -Scope Process

3. Navegue até a pasta onde você baixou os arquivos do projeto:

    cd C:\caminho\para\sua-pasta

4. Execute o script de instalação do Windows:

    .\setup.ps1

5. Autentique o Tailscale abrindo o aplicativo instalado no menu Iniciar.


## ⚙️ Primeira Execução e Configuração

Ao executar o script IRLManager.py pela primeira vez, ele exibirá um assistente interativo no terminal perguntando suas configurações:

--- 🛠️ CONFIGURAÇÃO INICIAL DO SISTEMA ---
1. Digite o TOKEN do Bot do Telegram: 123456789:ABC...
2. Digite o seu CHAT ID do Telegram: 6905990970
3. IP do OBS WebSocket [padrão: localhost]: 
4. Porta do OBS WebSocket [padrão: 4455]: 
5. Senha do OBS WebSocket: sua_senha_aqui
6. Nome da Cena Principal/Estrada [padrão: IRL]: 
7. Nome da Cena de Sinal Fraco [padrão: LOW SIGNAL]: 
...

### 🎮 Comandos do Bot do Telegram

 Envie esses comandos no chat privado com o bot que você criou:
Comando	Descrição
/start	Coloca a cena de abertura, inicia a transmissão no OBS e, após 2 minutos, muda automaticamente para a cena da câmera de rua.
/stop	Coloca a cena final, aguarda 2 minutos e encerra a transmissão no OBS com segurança.
## 🛡️ Segurança

## O arquivo config.json contém suas credenciais e senhas privadas. Nunca envie o arquivo config.json para o GitHub ou compartilhe com terceiros!