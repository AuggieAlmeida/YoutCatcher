#!/usr/bin/env python3
"""
Versão de desenvolvimento do AugCatcher com tratamento para macOS Sequoia + Python 3.13
"""

import sys
import os
import platform

# Verifica se estamos em macOS Sequoia com Python 3.13
is_macos_sequoia = platform.system() == 'Darwin' and platform.mac_ver()[0].startswith('15.')
is_python_313 = sys.version_info >= (3, 13)

if is_macos_sequoia and is_python_313:
    print("⚠️  Detectado macOS Sequoia + Python 3.13")
    print("🔧 Aplicando workarounds para tkinter...")

    # Workarounds para tkinter no macOS Sequoia
    os.environ['TK_SILENCE_DEPRECATION'] = '1'

    # Tenta importar tkinter com tratamento de erro
    try:
        import tkinter
        import customtkinter as ctk
        print("✅ Tkinter carregado com sucesso")
    except Exception as e:
        print(f"❌ Erro ao carregar tkinter: {e}")
        print("💡 Soluções:")
        print("   1. Use Python 3.12: pyenv install 3.12 && pyenv local 3.12")
        print("   2. Instale Homebrew e Python 3.12: brew install python@3.12")
        print("   3. Use sistema com macOS Ventura ou anterior")
        sys.exit(1)

# Agora importa as dependências normais
from view.main_view import MainView
from utils.logger import setup_logger, get_logger
from controller.app_controller import AppController

def main():
    """Função principal com tratamento adicional para macOS."""
    print("🚀 Iniciando AugCatcher (modo desenvolvimento)...")

    # Configurações adicionais para macOS
    if platform.system() == 'Darwin':
        # Define backend tkinter para macOS
        try:
            import tkinter
            tkinter.Tk()
            print("✅ Interface gráfica inicializada")
        except Exception as e:
            print(f"❌ Erro na interface gráfica: {e}")
            print("💡 Execute em modo console: python main.py --help")
            return

    # Inicia aplicação normalmente
    from main import main as original_main
    original_main()

if __name__ == "__main__":
    main()