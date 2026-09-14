#!/usr/bin/env python3
"""
Entrada de desenvolvimento do YoutCatcher com verificações para macOS.
"""

import platform
import sys


def _check_python_version() -> bool:
    version = sys.version_info
    if version.major == 3 and 11 <= version.minor <= 12:
        return True

    print("YoutCatcher precisa de Python 3.11 ou 3.12 para a interface desktop.")
    print(f"Versão atual: Python {version.major}.{version.minor}.{version.micro}.")
    print("Execute ./recreate_venv.sh com Python 3.12 ou 3.11 instalado.")
    return False


def _check_tkinter() -> bool:
    if platform.system() != "Darwin":
        return True

    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()
        root.destroy()
        print("Tkinter inicializado com sucesso.")
        return True
    except Exception as exc:
        print(f"Erro ao inicializar tkinter: {exc}")
        print("Use Python 3.12 ou uma distribuição com tkinter funcional.")
        return False


def main() -> None:
    """Executa a aplicação em modo de desenvolvimento."""
    print("Iniciando YoutCatcher em modo de desenvolvimento...")

    if not _check_python_version():
        sys.exit(1)

    if not _check_tkinter():
        sys.exit(1)

    from main import main as original_main

    original_main()


if __name__ == "__main__":
    main()
