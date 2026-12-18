# IRLManager

Supervisor e utilitário para transmissões IRL em Windows, empacotado para distribuição simples via instalador.

## Visão geral

O **IRLManager** centraliza a execução e o suporte do seu setup de live sem exigir configuração manual de pastas antes do primeiro uso. O pacote de instalação distribui o executável principal e gera os arquivos locais necessários na primeira execução.

## Instalação

1. Baixe o instalador mais recente na aba **Releases** do repositório (`IRLManager-Setup-*.exe`).
2. Execute o instalador e siga o assistente do Inno Setup.
3. Abra o **IRLManager** pelo menu Iniciar ou pelo atalho da área de trabalho.

> **Aviso do Windows SmartScreen:** por ser um instalador independente sem assinatura digital paga, o Windows pode exibir a tela *"O Windows protegeu o seu computador"*. Para prosseguir, clique em **Mais informações** → **Executar assim mesmo**.

> Na primeira execução, o programa cria automaticamente os arquivos locais necessários (como `config.json`, `auto.crt` e `auto.key`) no diretório configurado e solicita permissão de administrador (UAC) quando necessário.

---

## Configuração de rede com Tailscale

O **Tailscale** cria uma rede privada segura entre o seu PC e o seu celular, permitindo transmitir a imagem da rua para casa **sem precisar abrir portas no roteador** (port forwarding).

1. Crie uma conta gratuita no [Tailscale](https://tailscale.com/).
2. Instale e faça login com a **mesma conta** no **PC (Windows)** e no **celular (Android/iOS)**.
3. Ative a conexão do Tailscale nos dois dispositivos.
4. No PC, abra o aplicativo do Tailscale (ícone na bandeja do sistema) ou o painel web e **copie o IP Tailscale do seu PC** (formato `100.x.y.z`).

---

## Configurando o servidor no celular (envio da imagem)

No aplicativo de transmissão do celular (como **Streamlabs Mobile**, **Larix Broadcaster** ou similar com suporte a RTMP/SRT):

1. Abra as configurações de **Transmissão / Servidor (Custom RTMP / SRT)**.
2. No campo **URL do Servidor**, informe o endereço usando o IP do Tailscale do seu PC e a porta configurada no IRLManager/OBS:
   * Exemplo RTMP: `rtmp://100.x.y.z:1935/live`
   * Exemplo SRT: `srt://100.x.y.z:9000`
3. No campo **Chave de Transmissão (Stream Key)**, coloque a mesma chave definida no seu servidor/IRLManager (ou deixe em branco se o protocolo SRT não exigir).
4. Salve as configurações e inicie a transmissão de teste com o Tailscale ligado no celular.

---

## Configurando o OBS Studio (recebimento da imagem)

No **OBS Studio** do PC onde o IRLManager está rodando:

1. Vá em **Fontes (Sources)** → clique em **+** → adicione uma **Fonte de Mídia (Media Source)**.
2. Desmarque a opção **Arquivo Local (Local File)**.
3. No campo **Entrada (Input)**, cole o endereço de recebimento do servidor local:
   * Exemplo RTMP: `rtmp://127.0.0.1:1935/live/<sua-chave>`
   * Exemplo SRT: `srt://127.0.0.1:9000?mode=listener` *(ou conforme a porta/modo usado no seu servidor)*
4. Deixe marcada a opção **Reiniciar reprodução quando a fonte se tornar ativa** para evitar tela travada ao reconectar.
5. Clique em **OK**. Quando o celular começar a enviar o sinal pelo Tailscale, a imagem aparecerá automaticamente no OBS.

---

## Estrutura do pacote de build

```text
IRLSetup/
├── IRLManager.iss
├── IRLManager.exe
└── README.md