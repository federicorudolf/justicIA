import os
import requests

def setup_download_path(directory):
  if not os.path.exists(directory):
    os.makedirs(directory)
  return directory

def download_file(url, file_path):
  print('Descargando sentencia: ', file_path)
  response = requests.get(url, stream=True, verify=False)
  content_type = response.headers.get('Content-Type', '')
  if response.status_code != 200 or 'application/pdf' not in content_type:
    raise RuntimeError(f"Hubo un problema guardando el PDF. Codigo del error: {response.status_code}, Content-Type: {content_type}")
  with open(file_path, 'wb') as file:
    for chunk in response.iter_content(chunk_size=1024):
      if chunk:
        file.write(chunk)
