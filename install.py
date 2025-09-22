#!/usr/bin/env python3
"""
Script de instalação para o AugCatcher.
"""
import os
import sys
import subprocess
import platform
from pathlib import Path


def run_command(command, description):
    """Executa um comando e trata erros."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} concluído!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao {description.lower()}: {e}")
        if e.stdout:
            print(f"Saída: {e.stdout}")
        if e.stderr:
            print(f"Erro: {e.stderr}")
        return False


def check_python_version():
    """Verifica se a versão do Python é compatível."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print("❌ Python 3.11 ou superior é necessário!")
        print(f"Versão atual: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True


def create_virtual_environment():
    """Cria um ambiente virtual."""
    if os.path.exists("venv"):
        print("📁 Ambiente virtual já existe")
        return True
    
    return run_command(
        f"{sys.executable} -m venv venv",
        "Criando ambiente virtual"
    )


def activate_virtual_environment():
    """Ativa o ambiente virtual."""
    if platform.system() == "Windows":
        activate_script = "venv\\Scripts\\activate"
        pip_command = "venv\\Scripts\\pip"
    else:
        activate_script = "source venv/bin/activate"
        pip_command = "venv/bin/pip"
    
    return pip_command


def install_dependencies():
    """Instala as dependências."""
    pip_command = activate_virtual_environment()
    
    # Atualiza pip
    if not run_command(f"{pip_command} install --upgrade pip", "Atualizando pip"):
        return False
    
    # Instala dependências
    if not run_command(f"{pip_command} install -r requirements.txt", "Instalando dependências"):
        return False
    
    return True


def create_directories():
    """Cria diretórios necessários."""
    directories = ["logs", "Vídeos", "config/locales"]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"📁 Diretório criado: {directory}")
    
    return True


def setup_pre_commit():
    """Configura pre-commit hooks."""
    pip_command = activate_virtual_environment()
    
    if not run_command(f"{pip_command} install pre-commit", "Instalando pre-commit"):
        return False
    
    # Configura pre-commit usando o caminho correto
    if platform.system() == "Windows":
        pre_commit_cmd = "venv\\Scripts\\pre-commit"
    else:
        pre_commit_cmd = "venv/bin/pre-commit"
    
    if not run_command(f"{pre_commit_cmd} install", "Configurando pre-commit hooks"):
        print("⚠️ Pre-commit não configurado, mas não é crítico")
        return False
    
    return True


def test_installation():
    """Testa a instalação."""
    pip_command = activate_virtual_environment()
    
    # Testa imports
    test_script = """
import sys
sys.path.insert(0, '.')

try:
    import customtkinter
    print("✅ CustomTkinter importado com sucesso")
except ImportError as e:
    print(f"❌ Erro ao importar CustomTkinter: {e}")
    sys.exit(1)

try:
    import yt_dlp
    print("✅ yt-dlp importado com sucesso")
except ImportError as e:
    print(f"❌ Erro ao importar yt-dlp: {e}")
    sys.exit(1)

try:
    from model.video_model import VideoInfo
    print("✅ Modelos importados com sucesso")
except ImportError as e:
    print(f"❌ Erro ao importar modelos: {e}")
    sys.exit(1)

print("🎉 Todos os imports funcionando!")
"""
    
    with open("test_imports.py", "w") as f:
        f.write(test_script)
    
    # Usa o python do ambiente virtual
    if platform.system() == "Windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    success = run_command(f"{python_cmd} test_imports.py", "Testando imports")
    
    # Remove arquivo de teste
    if os.path.exists("test_imports.py"):
        os.remove("test_imports.py")
    
    return success


def main():
    """Função principal de instalação."""
    print("🚀 Instalando AugCatcher...")
    print("=" * 50)
    
    # Verifica versão do Python
    if not check_python_version():
        sys.exit(1)
    
    # Cria ambiente virtual
    if not create_virtual_environment():
        sys.exit(1)
    
    # Instala dependências
    if not install_dependencies():
        sys.exit(1)
    
    # Cria diretórios
    if not create_directories():
        sys.exit(1)
    
    # Configura pre-commit (opcional)
    setup_pre_commit()
    
    # Testa instalação
    if not test_installation():
        print("❌ Falha no teste de instalação")
        sys.exit(1)
    
    print("=" * 50)
    print("🎉 Instalação concluída com sucesso!")
    print("\n📋 Próximos passos:")
    print("1. Ative o ambiente virtual:")
    
    if platform.system() == "Windows":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    
    print("\n2. Execute a aplicação:")
    print("   python main.py")
    
    print("\n3. Para executar os testes:")
    print("   pytest")
    
    print("\n4. Para gerar um executável:")
    print("   pyinstaller AugCatcher.spec")
    
    print("\n✨ Divirta-se usando o AugCatcher!")


if __name__ == "__main__":
    main()
