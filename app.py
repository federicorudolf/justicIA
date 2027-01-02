import os
import sys
import time
from alembic import command
from alembic.config import Config
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from flask_sqlalchemy import SQLAlchemy
from models.Sentence import Sentence
from controllers.pdf_text_extractor import extract_text_from_file
from controllers.text_summarizer import summarize_text, get_title
from controllers.telegram_publisher import send_telegram_message
from controllers.load_data import load_data
from controllers.file_downloader import download_file, setup_download_path

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
DOWNLOAD_DIR = "https://sjconsulta.csjn.gov.ar/sjconsulta/novedades/consulta.html"
PDFS_BASE_URL = "https://sjconsulta.csjn.gov.ar/sjconsulta/documentos/verDocumentoById.html?idDocumento="

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
buttonIds = load_data(DOWNLOAD_DIR)
pdfUrls = [PDFS_BASE_URL + doc_id for doc_id, title in buttonIds]
db = SQLAlchemy()
home_directory = os.path.expanduser('~')
sentencias_folder = os.getenv('SENTENCIAS_DIR') or os.path.join(home_directory, 'Desktop', 'Sentencias')
setup_download_path(sentencias_folder)
url_and_filenames = []
filenames = []
downloaded_sentencias = os.listdir(sentencias_folder)
print('Las sentencias se guardan en:', sentencias_folder)
sentencias_to_download = []
failed = []

start_time = time.time()

def init_db():
  # Si la migración falla, la app corta acá, antes de publicar
  base_dir = os.path.dirname(os.path.abspath(__file__))
  config = Config(os.path.join(base_dir, 'alembic.ini'))
  config.set_main_option('script_location', os.path.join(base_dir, 'alembic'))
  command.upgrade(config, 'head')

def add_sentence_to_db(sentence):
  session = SessionLocal()
  try:
    session.add(sentence)
    session.commit()
    print('Sentencia guardada correctamente')
  except Exception as e:
    session.rollback()
    print('Error guardando sentencia', e)
  finally:
    session.close()

init_db()

for index, url in enumerate(pdfUrls):
  url_and_filenames.append((url, f'sentencia_{buttonIds[index][0]}.pdf', buttonIds[index][0]))
  filenames.append(f'sentencia_{buttonIds[index][0]}.pdf')

for sentencia in filenames:
  if sentencia not in downloaded_sentencias:
    print('Nueva sentencia para descargar: ', sentencia)
    sentencias_to_download.append(sentencia)

if len(sentencias_to_download) == 0:
  print('No hay nuevas sentencias para descargar. Nos vemos mañana!')
else:
  print('Vamos a descargar las siguientes sentencias: ', sentencias_to_download)
  pending = [item for item in url_and_filenames if item[1] in sentencias_to_download]

  for url, filename, id in pending:
    path = os.path.join(sentencias_folder, filename)
    # El PDF queda como .part hasta que se publica, así una falla se reintenta en la próxima corrida
    temp_path = path + '.part'
    try:
      download_file(url, temp_path)
      print('Extrayendo texto de la sentencia ', id)
      text = extract_text_from_file(temp_path)
      summary = summarize_text(text)
      title = get_title(summary)
      print("Titulo de la sentencia: ", title)
      print("Url de la sentencia: ", url)
      print('El resumen de la sentencia es: ', summary)
      send_telegram_message(summary, url, id)
      os.replace(temp_path, path)
    except Exception as e:
      print(f'Error procesando la sentencia {id}, se reintenta en la próxima corrida:', e)
      failed.append(id)
      continue
    add_sentence_to_db(Sentence(
      source='csjn',
      external_id=id,
      court='Corte Suprema de Justicia de la Nación',
      jurisdiction='Federal',
      url=url,
      sentence_title=title,
      pdf_url=path,
      full_text=text,
      summary_text=summary
    ))

end_time = time.time()
execution_time = end_time - start_time
print(f"Tiempo de ejecución: {execution_time} segundos")

if failed:
  print('Sentencias con error: ', failed)
  sys.exit(1)
