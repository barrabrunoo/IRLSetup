import os
import json
import time
import threading
import telebot
from obswebsocket import obsws, requests as obs_requests

CONFIG_FILE = "config.json"

def carregar_ou_criar_config():
    # Verifica se já existe um arquivo de configuração salvo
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
    
    cena_estrada = input("6. Nome da Cena Principal/Estrada [padrão: IRL]: ").strip() or "IRL"
    cena_sinal_fraco = input("7. Nome da Cena de Sinal Fraco [padrão: LOW SIGNAL]: ").strip() or "LOW SIGNAL"
    cena_queda_total = input("8. Nome da Cena de Queda Total [padrão: NO SIGNAL]: ").strip() or "NO SIGNAL"
    cena_abertura = input("9. Nome da Cena de Abertura [padrão: STARTING]: ").strip() or "STARTING"
    cena_final = input("10. Nome da Cena de Encerramento [padrão: ENDING]: ").strip() or "ENDING"
    
    fonte_celular = input("11. Nome da Fonte de Mídia do Celular [padrão: IRLCAM]: ").strip() or "IRLCAM"

    config = {
        "TELEGRAM_TOKEN": telegram_token,
        "SEU_CHAT_ID_REAL": chat_id,
        "OBS_HOST": obs_host,
        "OBS_PORT": obs_port,
        "OBS_PASSWORD": obs_password,
        "CENA_ESTRADA": cena_estrada,
        "CENA_SINAL_FRACO": cena_sinal_fraco,
        "CENA_QUEDA_TOTAL": cena_queda_total,
        "CENA_ABERTURA": cena_abertura,
        "CENA_FINAL": cena_final,
        "FONTE_CELULAR": fonte_celular
    }

    # Salva as configurações em disco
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

CENA_ESTRADA     = CFG["CENA_ESTRADA"]
CENA_SINAL_FRACO = CFG["CENA_SINAL_FRACO"]
CENA_QUEDA_TOTAL = CFG["CENA_QUEDA_TOTAL"]
CENA_ABERTURA    = CFG["CENA_ABERTURA"]
CENA_FINAL       = CFG["CENA_FINAL"]
FONTE_CELULAR    = CFG["FONTE_CELULAR"]

bot = telebot.TeleBot(TELEGRAM_TOKEN)
live_em_andamento = False
ws = None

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
            print(f"🎬 OBS alterado para: [{nome_cena}]")
    except Exception as e:
        print(f"⚠️ Erro ao mudar para a cena {nome_cena}: {e}")

def checar_status_camera():
    try:
        if ws:
            response = ws.call(obs_requests.GetMediaInputStatus(inputName=FONTE_CELULAR))
            estado = response.getMediaState()
            if estado in ["OBS_MEDIA_STATE_PLAYING", "OBS_MEDIA_STATE_BUFFERING"]:
                return True
        return False
    except:
        return False

# --- FUNÇÕES DE CONTROLE DE TRANSMISSÃO ---

def rotina_iniciar_live(chat_id):
    global live_em_andamento
    try:
        bot.send_message(chat_id, "⏳ Iniciando rotina: Colocando tela de início e abrindo a live...")
        trocar_cena(CENA_ABERTURA)
        
        ws.call(obs_requests.StartStream())
        bot.send_message(chat_id, "📡 OBS está AO VIVO! Aguardando 2 minutos na tela de início...")
        
        time.sleep(120)
        
        live_em_andamento = True
        trocar_cena(CENA_ESTRADA)
        bot.send_message(chat_id, "🎥 Tela de início finalizada! Transmissão cortada para a câmera da rua.")
    except Exception as e:
        bot.send_message(chat_id, f"❌ Erro ao iniciar live: {e}")

def rotina_parar_live(chat_id):
    global live_em_andamento
    try:
        bot.send_message(chat_id, "⏳ Encerrando: Desativando monitoramento e mudando para tela final...")
        live_em_andamento = False
        trocar_cena(CENA_FINAL)
        bot.send_message(chat_id, "🎬 Tela final ativa. Mantendo por 2 minutos antes de desligar o sinal...")
        
        time.sleep(120)
        
        ws.call(obs_requests.StopStream())
        bot.send_message(chat_id, "🛑 Live encerrada no OBS com sucesso! Até a próxima.")
    except Exception as e:
        bot.send_message(chat_id, f"❌ Erro ao encerrar live: {e}")

# --- COMANDOS DO BOT DO TELEGRAM COM FILTRO DE SEGURANÇA ---

@bot.message_handler(commands=['start'])
def cmd_start(message):
    if message.chat.id != SEU_CHAT_ID_REAL:
        bot.send_message(message.chat.id, "⛔ Acesso negado. Você não tem permissão para controlar este sistema.")
        print(f"🚨 Tentativa de acesso não autorizada do Chat ID: {message.chat.id}")
        return

    if not live_em_andamento:
        threading.Thread(target=rotina_iniciar_live, args=(message.chat.id,)).start()
    else:
        bot.send_message(message.chat.id, "⚠️ A live já está ativa ou em processo de inicialização!")

@bot.message_handler(commands=['stop'])
def cmd_stop(message):
    if message.chat.id != SEU_CHAT_ID_REAL:
        bot.send_message(message.chat.id, "⛔ Acesso negado. Você não tem permissão para controlar este sistema.")
        return

    threading.Thread(target=rotina_parar_live, args=(message.chat.id,)).start()

# --- LOOP DO SUPERVISOR DE SINAL ---
def loop_supervisor_sinal():
    estado_atual = "normal"
    contagem_sem_sinal = 0
    
    while True:
        if live_em_andamento:
            sinal_vivo = checar_status_camera()
            
            if sinal_vivo and estado_atual != "normal":
                print("⚡ Sinal restaurado! Voltando para a rua...")
                time.sleep(1)
                trocar_cena(CENA_ESTRADA)
                estado_atual = "normal"
                contagem_sem_sinal = 0
                
            elif not sinal_vivo:
                contagem_sem_sinal += 1
                
                if contagem_sem_sinal == 1 and estado_atual == "normal":
                    print("⚠️ Alerta: Instabilidade detectada. Mudando para [Sinal Fraco]...")
                    trocar_cena(CENA_SINAL_FRACO)
                    estado_atual = "fraco"
                    
                elif contagem_sem_sinal >= 3 and estado_atual != "queda":
                    print("🚨 Queda total confirmada! Mudando para [Cena Sem Sinal]...")
                    trocar_cena(CENA_QUEDA_TOTAL)
                    estado_atual = "queda"
            
            if sinal_vivo:
                contagem_sem_sinal = 0
                
        time.sleep(2)

# --- INICIALIZAÇÃO DO SISTEMA ---
ws = conectar_obs()

if ws:
    print("🚀 Sistema Supervisor Integrado Iniciado!")
    thread_sinal = threading.Thread(target=loop_supervisor_sinal, daemon=True)
    thread_sinal.start()
    
    print("🤖 Bot Privado do Telegram operando... Aguardando comandos.")
    bot.infinity_polling()
else:
    print("❌ Falha crítica ao conectar ao OBS.")