#!/bin/bash

# Script to recreate virtual environment with Python 3.12
# This fixes tkinter compatibility issues on macOS Sequoia

echo "🔧 Recriando ambiente virtual com Python 3.12..."

# Remove existing venv
if [ -d "venv" ]; then
    echo "🗑️  Removendo venv existente..."
    rm -rf venv
fi

# Create new venv with Python 3.12
echo "🐍 Criando novo venv com Python 3.12..."
python3.12 -m venv venv

# Activate and install dependencies
echo "📦 Ativando venv e instalando dependências..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Ambiente virtual recriado com sucesso!"
echo "🚀 Execute: source venv/bin/activate && python main.py"