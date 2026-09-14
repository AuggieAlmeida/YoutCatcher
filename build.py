#!/usr/bin/env python3
"""
Script de build para gerar executáveis do YoutCatcher.
"""
import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path


def run_command(command, description):
    """Executa um comando e trata erros."""
    print(f"{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"{description} concluído.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Erro ao {description.lower()}: {e}")
        if e.stdout:
            print(f"Saída: {e.stdout}")
        if e.stderr:
            print(f"Erro: {e.stderr}")
        return False


def clean_build():
    """Limpa builds anteriores."""
    dirs_to_clean = ["build", "dist", "__pycache__"]
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Removido: {dir_name}")
    
    # Remove arquivos .spec antigos
    for spec_file in Path(".").glob("*.spec"):
        if spec_file.name != "YoutCatcher.spec":
            spec_file.unlink()
            print(f"Removido: {spec_file}")


def install_build_dependencies():
    """Instala dependências para build."""
    pip_command = "pip"
    if os.path.exists("venv"):
        if platform.system() == "Windows":
            pip_command = "venv\\Scripts\\pip"
        else:
            pip_command = "venv/bin/pip"
    
    return run_command(f"{pip_command} install pyinstaller", "Instalando PyInstaller")


def build_executable():
    """Constrói o executável."""
    system = platform.system()
    
    if system == "Windows":
        name = "YoutCatcher-Windows"
        command = "pyinstaller --onefile --windowed --name YoutCatcher-Windows main.py"
    elif system == "Darwin":  # macOS
        name = "YoutCatcher-macOS"
        command = "pyinstaller --onefile --windowed --name YoutCatcher-macOS main.py"
    else:  # Linux
        name = "YoutCatcher-Linux"
        command = "pyinstaller --onefile --name YoutCatcher-Linux main.py"
    
    success = run_command(command, f"Construindo {name}")
    
    if success:
        # Verifica se o executável foi criado
        exe_path = Path("dist") / name
        if system == "Windows":
            exe_path = exe_path.with_suffix(".exe")
        
        if exe_path.exists():
            size = exe_path.stat().st_size / (1024 * 1024)  # MB
            print(f"Executável criado: {exe_path} ({size:.1f} MB)")
            return True
        else:
            print(f"Executável não encontrado: {exe_path}")
            return False
    
    return False


def build_with_spec():
    """Constrói usando o arquivo .spec."""
    if not os.path.exists("YoutCatcher.spec"):
        print("Arquivo YoutCatcher.spec não encontrado.")
        return False
    
    return run_command("pyinstaller YoutCatcher.spec", "Construindo com arquivo .spec")


def create_portable_version():
    """Cria uma versão portável."""
    system = platform.system()
    
    if system == "Windows":
        exe_name = "YoutCatcher-Windows.exe"
    elif system == "Darwin":
        exe_name = "YoutCatcher-macOS"
    else:
        exe_name = "YoutCatcher-Linux"
    
    exe_path = Path("dist") / exe_name
    if not exe_path.exists():
        print(f"Executável não encontrado: {exe_path}")
        return False
    
    # Cria diretório portável
    portable_dir = Path("dist") / "YoutCatcher-Portable"
    portable_dir.mkdir(exist_ok=True)
    
    # Copia executável
    portable_exe = portable_dir / exe_name
    shutil.copy2(exe_path, portable_exe)
    
    # Copia arquivos de configuração
    config_files = ["config", "README.md", "LICENSE"]
    for file_name in config_files:
        if os.path.exists(file_name):
            if os.path.isdir(file_name):
                shutil.copytree(file_name, portable_dir / file_name, dirs_exist_ok=True)
            else:
                shutil.copy2(file_name, portable_dir / file_name)
    
    # Cria diretórios necessários
    (portable_dir / "Vídeos").mkdir(exist_ok=True)
    (portable_dir / "logs").mkdir(exist_ok=True)
    
    # Cria script de inicialização
    if system == "Windows":
        launcher_content = f"""@echo off
echo Iniciando YoutCatcher...
{exe_name}
pause
"""
        launcher_path = portable_dir / "Iniciar-YoutCatcher.bat"
    else:
        launcher_content = f"""#!/bin/bash
echo "Iniciando YoutCatcher..."
./{exe_name}
read -p "Pressione Enter para continuar..."
"""
        launcher_path = portable_dir / "iniciar-youtcatcher.sh"
    
    with open(launcher_path, "w", encoding="utf-8") as f:
        f.write(launcher_content)

    if system != "Windows":
        os.chmod(launcher_path, 0o755)
    
    print(f"Versão portável criada: {portable_dir}")
    return True


def show_build_info():
    """Mostra informações do build."""
    system = platform.system()
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    
    print("Informações do build:")
    print(f"   Sistema: {system}")
    print(f"   Python: {python_version}")
    print(f"   Arquitetura: {platform.machine()}")
    
    # Lista arquivos criados
    dist_dir = Path("dist")
    if dist_dir.exists():
        print("\nArquivos criados:")
        for file_path in dist_dir.rglob("*"):
            if file_path.is_file():
                size = file_path.stat().st_size / (1024 * 1024)  # MB
                print(f"   {file_path.relative_to(dist_dir)} ({size:.1f} MB)")


def main():
    """Função principal de build."""
    print("Construindo YoutCatcher...")
    print("=" * 50)
    
    # Limpa builds anteriores
    clean_build()
    
    # Instala dependências de build
    if not install_build_dependencies():
        sys.exit(1)
    
    # Constrói o executável
    if not build_executable():
        print("Falha na construção do executável.")
        sys.exit(1)
    
    # Cria versão portável
    create_portable_version()
    
    # Mostra informações
    show_build_info()
    
    print("=" * 50)
    print("Build concluído com sucesso.")
    print("\nArquivos criados em:")
    print("   dist/ - Executáveis")
    print("   dist/YoutCatcher-Portable/ - Versão portável")
    
    print("\nPara testar:")
    system = platform.system()
    if system == "Windows":
        print("   dist\\YoutCatcher-Windows.exe")
    elif system == "Darwin":
        print("   dist/YoutCatcher-macOS")
    else:
        print("   dist/YoutCatcher-Linux")


if __name__ == "__main__":
    main()
