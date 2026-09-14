#!/bin/bash

set -e

echo "Recriando ambiente virtual do YoutCatcher..."

if command -v uv >/dev/null 2>&1; then
    echo "Usando uv com Python 3.12."
    uv python install 3.12
    uv venv --clear --python 3.12 --seed venv
else
    PYTHON_CMD=""

    if command -v python3.12 >/dev/null 2>&1; then
        PYTHON_CMD="python3.12"
    elif command -v python3.11 >/dev/null 2>&1; then
        PYTHON_CMD="python3.11"
    else
        echo "Python 3.12 ou 3.11 não encontrado."
        echo "Instale Python 3.12 ou instale uv e execute este script novamente."
        exit 1
    fi

    echo "Usando $PYTHON_CMD."

    if [ -d "venv" ]; then
        echo "Removendo venv existente..."
        rm -rf venv
    fi

    echo "Criando novo venv..."
    "$PYTHON_CMD" -m venv venv
fi

echo "Instalando dependências..."
venv/bin/python -m pip install --upgrade pip
venv/bin/python -m pip install -r requirements.txt

echo "Ambiente virtual recriado com sucesso."
echo "Execute: source venv/bin/activate && python main.py"
