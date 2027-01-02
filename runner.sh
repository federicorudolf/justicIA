#!/bin/sh
cd "$(dirname "$0")" || exit 1
LOG_FILE="logs.txt"

if [ ! -x .venv/bin/python ]; then
  echo "$(date '+%Y-%m-%d %H:%M:%S') - Error: falta el entorno virtual .venv" >> "$LOG_FILE"
  exit 1
fi

.venv/bin/python app.py
status=$?
if [ $status -eq 0 ]; then
  echo "$(date '+%Y-%m-%d %H:%M:%S') - Script ejecutado correctamente" >> "$LOG_FILE"
else
  echo "$(date '+%Y-%m-%d %H:%M:%S') - Error ejecutando el script" >> "$LOG_FILE"
fi
exit $status
