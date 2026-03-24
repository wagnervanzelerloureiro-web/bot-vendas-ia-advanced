import os, time, schedule
from queue import Queue
from loguru import logger
from dotenv import load_dotenv
import openai
from telegram import Bot
from twilio.rest import Client

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM")
TWILIO_WHATSAPP_TO = os.getenv("TWILIO_WHATSAPP_TO")

openai.api_key = OPENAI_API_KEY
bot = Bot(token=TELEGRAM_TOKEN)
twilio_client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)

if not os.path.exists("logs"): os.mkdir("logs")
logger.add("logs/main.log", rotation="1 MB", level="INFO")
logger.info("Bot avançado iniciado!")

fila = Queue()

def enviar_telegram(msg):
    try: bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=msg)
    except Exception as e: logger.error(f"Erro Telegram: {e}")

def enviar_whatsapp(msg):
    try:
        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_FROM,
            body=msg,
            to=TWILIO_WHATSAPP_TO
        )
    except Exception as e: logger.error(f"Erro WhatsApp: {e}")

def gerar_resposta_openai(msg):
    try:
        r = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role":"user","content":msg}]
        )
        resp = r.choices[0].message.content.strip()
        logger.info(f"{msg} → {resp}")
        return resp
    except Exception as e:
        logger.error(f"Erro OpenAI: {e}")
        return "Erro no processamento."

def processar_fila():
    while not fila.empty():
        msg = fila.get()
        resp = gerar_resposta_openai(msg)
        enviar_telegram(f"Pergunta: {msg} | Resposta: {resp}")
        enviar_whatsapp(f"Pergunta: {msg} | Resposta: {resp}")

def rotina():
    logger.info("Executando rotina avançada...")
    fila.put("Detalhe caixa 24 horas")
    fila.put("Quanto dinheiro cabe no caixa eletrônico?")
    processar_fila()
    enviar_telegram("Rotina executada com sucesso!")
    enviar_whatsapp("Rotina executada com sucesso!")

schedule.every(1).hours.do(rotina)
logger.info("Bot rodando 24h avançado...")

while True:
    try:
        schedule.run_pending()
        time.sleep(10)
    except KeyboardInterrupt:
        logger.info("Bot finalizado manualmente.")
        break
    except Exception as e:
        logger.error(f"Erro inesperado: {e}")
        time.sleep(5)
