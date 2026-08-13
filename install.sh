#!/bin/bash

# Encerra a execução em caso de erro
set -e

echo "=================================================="
echo "    INSTALADOR AUTOMÁTICO - OBS & BOT TELEGRAM    "
echo "=================================================="

# 1. ATUALIZAÇÃO DO SISTEMA E DEPENDÊNCIAS BÁSICAS
echo -e "\n[1/5] Atualizando o sistema e instalando ferramentas essenciais..."
sudo apt update
sudo apt install -y python3 python3-pip python3-venv curl wget tar git jq

# 2. INSTALAÇÃO DO TAILSCALE
echo -e "\n[2/5] Instalando o Tailscale..."
if ! command -v tailscale &> /dev/null; then
    curl -fsSL https://tailscale.com/install.sh | sh
    echo "✅ Tailscale instalado com sucesso."
else
    echo "ℹ️ Tailscale já está instalado."
fi

# 3. INSTALAÇÃO E CONFIGURAÇÃO DO MEDIAMTX (COM API ATIVADA)
echo -e "\n[3/5] Instalando e configurando o MediaMTX..."
ARCH=$(uname -m)
case $ARCH in
    x86_64)  MEDIAMTX_ARCH="linux_amd64" ;;
    aarch64) MEDIAMTX_ARCH="linux_arm64v8" ;;
    armv7l)  MEDIAMTX_ARCH="linux_armv7" ;;
    *) echo "❌ Arquitetura não suportada: $ARCH"; exit 1 ;;
esac

# Obtém a versão mais recente via API do GitHub
LATEST_TAG=$(curl -s https://api.github.com/repos/bluenviron/mediamtx/releases/latest | jq -r .tag_name)
DOWNLOAD_URL="https://github.com/bluenviron/mediamtx/releases/download/${LATEST_TAG}/mediamtx_${LATEST_TAG}_${MEDIAMTX_ARCH}.tar.gz"

echo "Baixando MediaMTX ${LATEST_TAG} para ${MEDIAMTX_ARCH}..."
wget -q --show-progress "$DOWNLOAD_URL" -O /tmp/mediamtx.tar.gz

sudo mkdir -p /opt/mediamtx
sudo tar -xzf /tmp/mediamtx.tar.gz -C /opt/mediamtx
rm /tmp/mediamtx.tar.gz

# Gera o arquivo mediamtx.yml padrão rodando o executável rapidamente (se não existir)
if [ ! -f "/opt/mediamtx/mediamtx.yml" ]; then
    echo "📄 Gerando arquivo de configuração padrão..."
    sudo /opt/mediamtx/mediamtx & 
    PID=$!
    sleep 2
    kill $PID 2>/dev/null || true
fi

# Injeta/Corrige as configurações para habilitar a API automaticamente
echo "⚙️ Habilitando API do MediaMTX no arquivo mediamtx.yml..."
CONFIG_FILE="/opt/mediamtx/mediamtx.yml"

if [ -f "$CONFIG_FILE" ]; then
    # Habilita a API (api: yes)
    if grep -q "^api:" "$CONFIG_FILE"; then
        sudo sed -i 's/^api:.*/api: yes/' "$CONFIG_FILE"
    else
        echo "api: yes" | sudo tee -a "$CONFIG_FILE" > /dev/null
    fi

    # Garante o endereço da API (127.0.0.1:9997)
    if grep -q "^apiAddress:" "$CONFIG_FILE"; then
        sudo sed -i 's|^apiAddress:.*|apiAddress: 127.0.0.1:9997|' "$CONFIG_FILE"
    else
        echo "apiAddress: 127.0.0.1:9997" | sudo tee -a "$CONFIG_FILE" > /dev/null
    fi
fi

# Cria o serviço systemd para o MediaMTX
sudo bash -c 'cat <<EOF > /etc/systemd/system/mediamtx.service
[Unit]
Description=MediaMTX RTSP/RTMP Server
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/mediamtx
ExecStart=/opt/mediamtx/mediamtx
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF'

sudo systemctl daemon-reload
sudo systemctl enable mediamtx.service
sudo systemctl restart mediamtx.service
echo "✅ MediaMTX instalado, configurado com API ativa (127.0.0.1:9997) e iniciado."

# 4. CONFIGURAÇÃO DO AMBIENTE PYTHON E DEPENDÊNCIAS
echo -e "\n[4/5] Configurando ambiente virtual e dependências Python..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
# Incluído 'requests' para consumo da API do MediaMTX
pip install pyTelegramBotAPI obs-websocket-py requests

# 5. CONFIGURAÇÃO DO SERVIÇO DO PROGRAMA
echo -e "\n[5/5] Criando serviço systemd para o Bot do Telegram/OBS..."
WORKING_DIR=$(pwd)
SERVICE_NAME="obs_bot"

sudo bash -c "cat <<EOF > /etc/systemd/system/${SERVICE_NAME}.service
[Unit]
Description=OBS Telegram Bot Supervisor
After=network.target mediamtx.service

[Service]
Type=simple
User=${USER}
WorkingDirectory=${WORKING_DIR}
ExecStart=${WORKING_DIR}/venv/bin/python ${WORKING_DIR}/IRLManager.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF"

sudo systemctl daemon-reload
sudo systemctl enable ${SERVICE_NAME}.service

echo -e "\n=================================================="
echo "      INSTALAÇÃO E CONFIGURAÇÃO CONCLUÍDAS!       "
echo "=================================================="
echo "1. Para rodar o Tailscale e autenticar, execute: sudo tailscale up"
echo "2. Para iniciar o bot de monitoramento: sudo systemctl start ${SERVICE_NAME}"
echo "3. Para checar o status do MediaMTX: sudo systemctl status mediamtx"
echo "=================================================="