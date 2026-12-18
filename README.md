# IRLManager

Supervisor e utilitário para transmissões IRL em Windows, empacotado para distribuição simples via instalador.

## Visão geral

O **IRLManager** centraliza a execução e o suporte do seu setup de live sem exigir configuração manual de pastas antes do primeiro uso. O pacote de instalação distribui o executável principal e gera os arquivos locais necessários na primeira execução.

## Instalação

1. Baixe o instalador mais recente na aba **Releases** do repositório (`IRLManager-Setup-*.exe`).
2. Execute o instalador e siga o assistente do Inno Setup.
3. Abra o **IRLManager** pelo menu Iniciar ou pelo atalho da área de trabalho.

> Na primeira execução, o programa cria automaticamente os arquivos locais necessários (como `config.json`, `auto.crt` e `auto.key`) no diretório configurado.

## Estrutura do pacote de build

```text
IRLSetup/
├── IRLManager.iss
├── IRLManager.exe
└── README.md