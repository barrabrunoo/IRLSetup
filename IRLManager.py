import os
import json
import time
import threading
import requests
import telebot
from obswebsocket import obsws, requests as obs_requests

CONFIG_FILE = "config.json"

def carregar_ou_criar_config():
    if os.path.exists(CONFIG_FILE):
        print(f"⚙️ Carregando configurações salvas de '{CONFIG_FILE}'...")
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
        
        resposta = input("Deseja usar a configuração existente? (S/n): ").strip().lower()
        if resposta != 'n':
            return config

    print("\n--- 🛠️ CONFIGURAÇÃO INICIAL DO SISTEMA ---")
    
    telegram_token = input("1. Digite o TOKEN do Bot do Telegram: ").strip()
    chat_id = int(input("2. Digite o seu CHAT ID do Telegram (apenas números): ").strip())
    
    obs_host = input("3. IP do OBS WebSocket [padrão: localhost]: ").strip() or "localhost"
    obs_port = int(input("4. Porta do OBS WebSocket [padrão: 4455]: ").strip() or 4455)
    obs_password = input("5. Senha do OBS WebSocket: ").strip()
    
    mediamtx_api = input("6. URL da API do MediaMTX [padrão: http://127.0.0.1:9997]: ").strip() or "http://127.0.0.1:9997"
    mediamtx_path = input("7. Nome do Path da Stream no MediaMTX [padrão: live/stream]: ").strip() or "live/stream"

    cena_estrada = input("8. Nome da Cena Principal/Estrada [padrão: IRL]: ").strip() or "IRL"
    cena_sinal_fraco = input("9. Nome da Cena de Sinal Fraco [padrão: LOW SIGNAL]: ").strip() or "LOW SIGNAL"
    cena_queda_total = input("10. Nome da Cena de Queda Total [padrão: NO SIGNAL]: ").strip() or "NO SIGNAL"
    cena_abertura = input("11. Nome da Cena de Abertura [padrão: STARTING]: ").strip() or "STARTING"
    cena_final = input("12. Nome da Cena de Encerramento [padrão: ENDING]: ").strip() or "ENDING"
    
    fonte_celular = input("13. Nome da Fonte de Mídia do Celular [padrão: IRLCAM]: ").strip() or "IRLCAM"

    config = {
        "TELEGRAM_TOKEN": telegram_token,
        "SEU_CHAT_ID_REAL": chat_id,
        "OBS_HOST": obs_host,
        "OBS_PORT": obs_port,
        "OBS_PASSWORD": obs_password,
        "MEDIAMTX_API": mediamtx_api,
        "MEDIAMTX_PATH": mediamtx_path,
        "CENA_ESTRADA": cena_estrada,
        "CENA_SINAL_FRACO": cena_sinal_fraco,
        "CENA_QUEDA_TOTAL": cena_queda_total,
        "CENA_ABERTURA": cena_abertura,
        "CENA_FINAL": cena_final,
        "FONTE_CELULAR": fonte_celular
    }

    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    
    print(f"✅ Configurações salvas com sucesso em '{CONFIG_FILE}'!\n")
    return config

# --- CARREGAMENTO DAS CONFIGURAÇÕES ---
CFG = carregar_ou_criar_config()

TELEGRAM_TOKEN   = CFG["TELEGRAM_TOKEN"]
SEU_CHAT_ID_REAL = CFG["SEU_CHAT_ID_REAL"]
HOST             = CFG["OBS_HOST"]
PORT             = CFG["OBS_PORT"]
PASSWORD         = CFG["OBS_PASSWORD"]

MEDIAMTX_API     = CFG.get("MEDIAMTX_API", "http://127.0.0.1:9997")
MEDIAMTX_PATH    = CFG.get("MEDIAMTX_PATH", "live/stream")
API_STREAM_URL   = f"{MEDIAMTX_API}/v3/paths/get/{MEDIAMTX_PATH}"

CENA_ESTRADA     = CFG["CENA_ESTRADA"]
CENA_SINAL_FRACO = CFG["CENA_SINAL_FRACO"]
CENA_QUEDA_TOTAL = CFG["CENA_QUEDA_TOTAL"]
CENA_ABERTURA    = CFG["CENA_ABERTURA"]
CENA_FINAL       = CFG["CENA_FINAL"]
FONTE_CELULAR    = CFG["FONTE_CELULAR"]

# --- PARÂMETROS DE MONITORAMENTO DE SINAL ---
BITRATE_SINAL_BOM   = 800.0  # kbps: Acima disso é considerado Sinal Normal
BITRATE_SINAL_FRACO = 100.0  # kbps: Entre 100 e 800 kbps muda para Sinal Fraco

bot = telebot.TeleBot(TELEGRAM_TOKEN)
rotina_abertura_ativa = False
ws = None

# Variáveis globais para cálculo do bitrate
bytes_anteriores = 0
tempo_anterior = time.time()

def conectar_obs():
    try:
        conexao = obsws(HOST, PORT, PASSWORD)
        conexao.connect()
        print("🔗 Conectado ao OBS Studio com sucesso!")
        return conexao
    except Exception as e:
        print(f"❌ Erro ao conectar ao OBS: {e}")
        return None

def trocar_cena(nome_cena):
    try:
        if ws:
            ws.call(obs_requests.SetCurrentProgramScene(sceneName=nome_cena))
            print(f"\n🎬 OBS alterado para: [{nome_cena}]")
    except Exception as e:
        print(f"\n⚠️ Erro ao mudar para a cena {nome_cena}: {e}")

def checar_obs_transmitindo():
    """Verifica se o OBS está atualmente AO VIVO (iniciado por qualquer meio)."""
    try:
        if ws:
            res = ws.call(obs_requests.GetStreamStatus())
            return res.getOutputActive()
        return False
    except:
        return False

def obter_status_e_bitrate():
    """Consulta o MediaMTX e retorna (online: bool, bitrate_kbps: float)."""
    global bytes_anteriores, tempo_anterior
    try:
        r = requests.get(API_STREAM_URL, timeout=1)
        if r.status_code == 200:
            data = r.json()
            ready = data.get("ready", False)
            if not ready:
                bytes_anteriores = 0
                return False, 0.0

            bytes_atuais = data.get("inboundBytes", 0)
            tempo_atual = time.time()

            dt = tempo_atual - tempo_anterior
            if dt <= 0 or bytes_anteriores == 0:
                bytes_anteriores = bytes_atuais
                tempo_anterior = tempo_atual
                return ready, 0.0

            delta_bytes = bytes_atuais - bytes_anteriores
            bitrate_kbps = (delta_bytes * 8) / (dt * 1000)

            bytes_anteriores = bytes_atuais
            tempo_anterior = tempo_atual

            return ready, round(bitrate_kbps, 2)
        else:
            return False, 0.0
    except:
        return False, 0.0

# --- FUNÇÕES DE CONTROLE DE TRANSMISSÃO (TELEGRAM) ---

def rotina_iniciar_live(chat_id):
    global rotina_abertura_ativa
    try:
        rotina_abertura_ativa = True
        bot.send_message(chat_id, "⏳ Iniciando rotina: Colocando tela de início e abrindo a live...")
        trocar_cena(CENA_ABERTURA)
        
        ws.call(obs_requests.StartStream())
        bot.send_message(chat_id, "📡 OBS está AO VIVO! Aguardando 2 minutos na tela de início...")
        
        time.sleep(120)
        
        trocar_cena(CENA_ESTRADA)
        bot.send_message(chat_id, "🎥 Tela de início finalizada! Transmissão cortada para a câmera da rua.")
        rotina_abertura_ativa = False
    except Exception as e:
        rotina_abertura_ativa = False
        bot.send_message(chat_id, f"❌ Erro ao iniciar live: {e}")

def rotina_parar_live(chat_id):
    try:
        bot.send_message(chat_id, "⏳ Encerrando: Mudando para tela final...")
        trocar_cena(CENA_FINAL)
        bot.send_message(chat_id, "🎬 Tela final ativa. Mantendo por 2 minutos antes de desligar o sinal...")
        
        time.sleep(120)
        
        ws.call(obs_requests.StopStream())
        bot.send_message(chat_id, "🛑 Live encerrada no OBS com sucesso! Até a próxima.")
    except Exception as e:
        bot.send_message(chat_id, f"❌ Erro ao encerrar live: {e}")

# --- COMANDOS DO BOT DO TELEGRAM ---

@bot.message_handler(commands=['start'])
def cmd_start(message):
    if message.chat.id != SEU_CHAT_ID_REAL:
        bot.send_message(message.chat.id, "⛔ Acesso negado. Você não tem permissão para controlar este sistema.")
        return

    if not checar_obs_transmitindo():
        threading.Thread(target=rotina_iniciar_live, args=(message.chat.id,)).start()
    else:
        bot.send_message(message.chat.id, "⚠️ O OBS já está AO VIVO no momento!")

@bot.message_handler(commands=['stop'])
def cmd_stop(message):
    if message.chat.id != SEU_CHAT_ID_REAL:
        bot.send_message(message.chat.id, "⛔ Acesso negado.")
        return

    threading.Thread(target=rotina_parar_live, args=(message.chat.id,)).start()

# --- LOOP DO SUPERVISOR DE SINAL (MONITORAMENTO DE BITRATE) ---
def loop_supervisor_sinal():
    estado_atual = "normal"
    contagem_sem_sinal = 0
    
    print("👁️ Supervisor de sinal rodando em segundo plano...\n")
    
    while True:
        ao_vivo = checar_obs_transmitindo()
        
        if ao_vivo and not rotina_abertura_ativa:
            online, bitrate = obter_status_e_bitrate()
            status_str = "🟢 ONLINE" if online else "🔴 OFFLINE"
            mbps = bitrate / 1000.0
            
            # Imprime o log de bitrate atualizando na mesma linha do terminal
            print(f"\r[{status_str}] Bitrate: {bitrate:.2f} kbps ({mbps:.2f} Mbps) | Estado Cena: [{estado_atual.upper()}]   ", end="", flush=True)
            
            # 1. Caso o sinal esteja bom (Bitrate saudável)
            if online and bitrate >= BITRATE_SINAL_BOM:
                contagem_sem_sinal = 0
                if estado_atual != "normal":
                    print("\n⚡ Sinal forte restaurado! Voltando para a cena principal...")
                    trocar_cena(CENA_ESTRADA)
                    estado_atual = "normal"
            
            # 2. Caso o sinal esteja oscilando/fraco
            elif online and BITRATE_SINAL_FRACO <= bitrate < BITRATE_SINAL_BOM:
                if estado_atual == "normal":
                    print("\n⚠️ Alerta: Bitrate em queda/instável. Mudando para [Sinal Fraco]...")
                    trocar_cena(CENA_SINAL_FRACO)
                    estado_atual = "fraco"

            # 3. Caso o bitrate caia a 0 ou desconecte
            elif not online or bitrate < BITRATE_SINAL_FRACO:
                contagem_sem_sinal += 1
                
                if contagem_sem_sinal == 1 and estado_atual == "normal":
                    print("\n⚠️ Alerta: Oscilação detectada. Mudando para [Sinal Fraco]...")
                    trocar_cena(CENA_SINAL_FRACO)
                    estado_atual = "fraco"
                    
                elif contagem_sem_sinal >= 3 and estado_atual != "queda":
                    print("\n🚨 Queda total de sinal confirmada! Mudando para [Cena Sem Sinal]...")
                    trocar_cena(CENA_QUEDA_TOTAL)
                    estado_atual = "queda"
        else:
            if estado_atual != "normal":
                estado_atual = "normal"
                contagem_sem_sinal = 0
            print("\r💤 OBS offline ou em rotina de abertura... Aguardando transmissão.                  ", end="", flush=True)
                
        time.sleep(1)

# --- INICIALIZAÇÃO DO SISTEMA ---
ws = conectar_obs()

if ws:
    print("🚀 Sistema Supervisor Integrado Iniciado!")
    thread_sinal = threading.Thread(target=loop_supervisor_sinal, daemon=True)
    thread_sinal.start()
    
    print("🤖 Bot Privado do Telegram operando... Aguardando comandos.\n")
    bot.infinity_polling()
else:
    print("❌ Falha crítica ao conectar ao OBS.")