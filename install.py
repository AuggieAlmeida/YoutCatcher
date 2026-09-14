#!/usr/bin/env python3
"""
Script de instalação para o YoutCatcher.
"""
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

SUPPORTED_MIN = (3, 11)
SUPPORTED_MAX = (3, 12)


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


def _is_supported_version(version_info):
    return (
        version_info[0] == 3
        and SUPPORTED_MIN[1] <= version_info[1] <= SUPPORTED_MAX[1]
    )


def _python_version(command):
    try:
        result = subprocess.run(
            [
                command,
                "-c",
                "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        major, minor, micro = result.stdout.strip().split(".")
        return int(major), int(minor), int(micro)
    except Exception:
        return None


def _python_runtime_is_healthy(command):
    try:
        subprocess.run(
            [command, "-c", "import xml.parsers.expat; import venv"],
            check=True,
            capture_output=True,
            text=True,
        )
        return True
    except Exception:
        return False


def find_compatible_python():
    """Encontra Python 3.11 ou 3.12 para criar o venv."""
    candidates = [sys.executable, "python3.12", "python3.11"]
    seen = set()

    for candidate in candidates:
        path = shutil.which(candidate) if candidate != sys.executable else candidate
        if not path or path in seen:
            continue
        seen.add(path)

        version = _python_version(path)
        if (
            version
            and _is_supported_version(version)
            and _python_runtime_is_healthy(path)
        ):
            print(f"Python compatível encontrado: {path} ({version[0]}.{version[1]}.{version[2]}).")
            return path

    return None


def check_python_version():
    """Verifica se há uma versão do Python compatível para o app."""
    if shutil.which("uv"):
        print("uv encontrado. O ambiente será criado com Python 3.12 gerenciado pelo uv.")
        return "uv"

    python_command = find_compatible_python()
    if not python_command:
        version = sys.version_info
        print("YoutCatcher precisa de Python 3.11 ou 3.12.")
        print(f"Versão atual: {version.major}.{version.minor}.{version.micro}.")
        print("Instale Python 3.12 e execute novamente: python3.12 -m venv venv")
        return False

    return python_command


def get_venv_python_version():
    """Retorna a versão do Python no venv atual, se existir."""
    if platform.system() == "Windows":
        python_cmd = Path("venv") / "Scripts" / "python"
    else:
        python_cmd = Path("venv") / "bin" / "python"

    if not python_cmd.exists():
        return None

    return _python_version(str(python_cmd))


def create_virtual_environment(python_command):
    """Cria um ambiente virtual."""
    if python_command == "uv":
        if os.path.exists("venv"):
            print("Recriando ambiente virtual com uv.")
        if not run_command("uv python install 3.12", "Instalando Python 3.12 via uv"):
            return False
        return run_command(
            "uv venv --clear --python 3.12 --seed venv",
            "Criando ambiente virtual com uv",
        )

    if os.path.exists("venv"):
        version = get_venv_python_version()
        if version and _is_supported_version(version):
            print(f"Ambiente virtual já existe com Python {version[0]}.{version[1]}.{version[2]}.")
            return True

        print("Ambiente virtual existente usa Python incompatível ou está incompleto.")
        print("Remova o diretório venv ou execute ./recreate_venv.sh para recriar.")
        return False
    
    return run_command(
        f"{python_command} -m venv venv",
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
        print(f"Diretório criado: {directory}")
    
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
        print("Pre-commit não configurado, mas não é crítico.")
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
    print("CustomTkinter importado com sucesso.")
except ImportError as e:
    print(f"Erro ao importar CustomTkinter: {e}")
    sys.exit(1)

try:
    import yt_dlp
    print("yt-dlp importado com sucesso.")
except ImportError as e:
    print(f"Erro ao importar yt-dlp: {e}")
    sys.exit(1)

try:
    from model.video_model import VideoInfo
    print("Modelos importados com sucesso.")
except ImportError as e:
    print(f"Erro ao importar modelos: {e}")
    sys.exit(1)

print("Todos os imports funcionando.")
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
    print("Instalando YoutCatcher...")
    print("=" * 50)
    
    # Verifica versão do Python
    python_command = check_python_version()
    if not python_command:
        sys.exit(1)
    
    # Cria ambiente virtual
    if not create_virtual_environment(python_command):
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
        print("Falha no teste de instalação.")
        sys.exit(1)
    
    print("=" * 50)
    print("Instalação concluída com sucesso.")
    print("\nPróximos passos:")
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
    print("   python build.py")
    
    print("\nYoutCatcher está pronto para uso.")


if __name__ == "__main__":
    main()
