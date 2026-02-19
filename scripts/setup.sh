#!/bin/bash
# Instalación inicial del proyecto (Linux/Mac)
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data logs
echo "Listo. Activar con: source .venv/bin/activate"
