import requests
from dotenv import load_dotenv
import os

load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

if not TELEGRAM_TOKEN or not CHAT_ID:
  raise RuntimeError('Faltan TELEGRAM_TOKEN o TELEGRAM_CHAT_ID en el .env')

def send_telegram_message(message, url, id):
  urlMessage = f"_Para visualizar la sentencia {id} completa podes ir acá {url}_"
  text = f"""
  {message}


  {urlMessage}
"""
  url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
  payload = {
    "chat_id": CHAT_ID,
    "text": text if url else message,
    "parse_mode": "Markdown"
  }
  try:
    result = requests.post(url, json=payload).json()
  except requests.RequestException as e:
    # El mensaje original incluye la URL con el token
    raise RuntimeError(f"No se pudo contactar a Telegram: {type(e).__name__}") from None
  if not result.get('ok'):
    raise RuntimeError(f"Telegram rechazó el mensaje: {result.get('description')}")
  return result

def format_text(text):
  escape_chars = r'\_*[]()~`>#+-=|{}.!'
  escaped_text = ''.join(['\\' + char if char in escape_chars else char for char in text])
  return escaped_text.replace('\n', '\\n')

def post_to_telegram(text):
  token = TELEGRAM_TOKEN
  CHAT_ID = 'YOUR_CHAT_ID'
  BASE_URL = f"https://api.telegram.org/bot{token}/sendMessage?chat_id={CHAT_ID}&text={text}"
  requests.get(BASE_URL)

def post_to_twitter(text):
  # Use Twitter API client like Tweepy or directly make requests to Twitter's API
  pass