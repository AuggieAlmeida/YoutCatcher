# AugCatcher 🎬

Um aplicativo desktop simples, intuitivo e robusto para baixar vídeos do YouTube, desenvolvido em Python com interface moderna usando **CustomTkinter**.

## 🎯 Características

- **Interface moderna e intuitiva** com CustomTkinter
- **Múltiplas qualidades de download** (1080p, 720p, MP3)
- **Histórico de downloads** com persistência em JSON
- **Barra de progresso em tempo real**
- **Validação robusta** de URLs e caminhos
- **Logging estruturado** para debugging
- **Arquitetura MVC** bem organizada
- **Testes unitários** com cobertura >80%
- **Configurações personalizáveis**

## 📋 Requisitos

- Python 3.11 ou superior (Nota: evite Python 3.13 no macOS Sequoia beta)
- Sistema operacional: Windows, macOS ou Linux
- **Recomendação para macOS**: Use Python 3.12 até que o macOS Sequoia seja estável

## 🚀 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/AugCatcher.git
cd AugCatcher
```

### 2. Crie um ambiente virtual (recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

## 🎮 Como usar

### Executar a aplicação

```bash
python main.py
```

### Argumentos da linha de comando

```bash
# Iniciar normalmente
python main.py

# Testar conexão com YouTube
python main.py --test-connection

# Modo debug
python main.py --debug

# Usar configuração customizada
python main.py --config /caminho/para/config.json

# Ver versão
python main.py --version
```

### Interface do usuário

1. **Cole a URL** do vídeo do YouTube no campo de texto
2. **Selecione a qualidade** desejada:
   - Alta qualidade (1080p)
   - Qualidade média (720p)
   - Apenas áudio (MP3)
3. **Escolha a pasta** onde salvar o arquivo
4. **Clique em "Baixar"** e acompanhe o progresso
5. **Visualize o histórico** de downloads na parte inferior

## 🏗️ Arquitetura

O projeto segue o padrão **MVC (Model-View-Controller)**:

```
AugCatcher/
├── config/                 # Configurações e localizações
│   ├── config.json        # Configurações da aplicação
│   └── locales/           # Arquivos de idioma
├── controller/            # Lógica de controle
│   └── app_controller.py  # Controller principal
├── model/                 # Modelos de dados
│   ├── video_model.py     # Modelo de vídeo
│   └── history_model.py   # Modelo de histórico
├── service/               # Camada de serviços
│   ├── download_service.py # Serviço de download
│   └── history_service.py  # Serviço de histórico
├── view/                  # Interface do usuário
│   └── main_view.py       # Interface principal
├── utils/                 # Utilitários
│   ├── logger.py          # Sistema de logging
│   └── validators.py      # Validadores
├── tests/                 # Testes
├── logs/                  # Arquivos de log
└── main.py               # Ponto de entrada
```

## ⚙️ Configuração

### Arquivo de configuração (`config/config.json`)

```json
{
  "app": {
    "name": "AugCatcher",
    "version": "1.0.0"
  },
  "download": {
    "default_quality": "high_quality",
    "default_output_path": "Vídeos",
    "max_concurrent_downloads": 1
  },
  "ui": {
    "theme": "system",
    "window_size": {"width": 800, "height": 600},
    "show_notifications": true
  },
  "history": {
    "max_entries": 100,
    "auto_cleanup_days": 30
  }
}
```

### Variáveis de ambiente (`.env`)

```env
# Opcional: configurações avançadas
YT_DLP_OPTS={"proxy": "http://proxy:port"}
DEBUG_MODE=false
```

## 🧪 Testes

### Executar todos os testes

```bash
pytest
```

### Executar com cobertura

```bash
pytest --cov=. --cov-report=html
```

### Executar testes específicos

```bash
# Apenas testes unitários
pytest -m unit

# Apenas testes de integração
pytest -m integration

# Excluir testes lentos
pytest -m "not slow"
```

## 📦 Distribuição

### Gerar executável com PyInstaller

```bash
# Instalar PyInstaller
pip install pyinstaller

# Gerar executável
pyinstaller --onefile --windowed --name AugCatcher main.py
```

### Build para diferentes plataformas

```bash
# Windows
pyinstaller --onefile --windowed --name AugCatcher-Windows main.py

# macOS
pyinstaller --onefile --windowed --name AugCatcher-macOS main.py

# Linux
pyinstaller --onefile --name AugCatcher-Linux main.py
```

## 🔧 Desenvolvimento

### Estrutura de commits

Seguimos o padrão [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: adiciona nova funcionalidade
fix: corrige bug
docs: atualiza documentação
style: formatação de código
refactor: refatoração
test: adiciona testes
chore: tarefas de manutenção
```

### Formatação de código

```bash
# Formatar código com black
black .

# Verificar com ruff
ruff check .

# Executar pre-commit hooks
pre-commit run --all-files
```

### Adicionar nova funcionalidade

1. Crie uma branch: `git checkout -b feature/nova-funcionalidade`
2. Implemente a funcionalidade
3. Adicione testes
4. Execute os testes: `pytest`
5. Faça commit: `git commit -m "feat: adiciona nova funcionalidade"`
6. Abra um Pull Request

## 🐛 Solução de problemas

### Problemas comuns

**Erro: "ModuleNotFoundError"**
```bash
# Verifique se o ambiente virtual está ativado
# Reinstale as dependências
pip install -r requirements.txt
```

**Erro: "Permission denied" ao salvar**
- Verifique as permissões da pasta de destino
- Execute como administrador (Windows) ou com sudo (Linux/macOS)

**Download falha com "Network error"**
- Verifique sua conexão com a internet
- Teste a conexão: `python main.py --test-connection`
- Verifique se o vídeo não está privado ou restrito

**Interface não carrega / Segmentation Fault (macOS Sequoia + Python 3.13)**
```bash
# Este é um bug conhecido de compatibilidade
# Soluções alternativas:

# 1. Use Python 3.12 (recomendado)
pyenv install 3.12.0
pyenv local 3.12.0
./recreate_venv.sh

# 2. Ou use o script de desenvolvimento
python main_dev.py

# 3. Aguarde atualizações do macOS Sequoia stable
```

**Erro: "tkinter.TkVersion" - Tkinter não encontrado**
- No macOS: `brew install python-tk@3.12`
- No Ubuntu: `sudo apt-get install python3-tk`
- No Windows: Tkinter vem com Python por padrão

### Logs

Os logs são salvos em `logs/app.log`. Para debug:

```bash
# Ver logs em tempo real
tail -f logs/app.log

# Filtrar erros
grep "ERROR" logs/app.log
```

## 📊 Métricas de qualidade

- **Cobertura de testes**: >80%
- **Tempo de resposta**: <5 segundos para iniciar download
- **Usabilidade**: Download em <2 minutos sem ajuda
- **Confiabilidade**: Tratamento de erros com mensagens amigáveis

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 👨‍💻 Autor

**Augusto Almeida**
- GitHub: [@seu-usuario](https://github.com/seu-usuario)
- Email: seu.email@exemplo.com

## 🙏 Agradecimentos

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Biblioteca para download de vídeos
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Interface moderna
- [pytest](https://pytest.org/) - Framework de testes
- Comunidade Python por todas as bibliotecas incríveis

## 📈 Roadmap

### Versão 1.1
- [ ] Suporte a playlists
- [ ] Conversão automática para MP3
- [ ] Tema claro/escuro automático

### Versão 1.2
- [ ] Integração com menu de contexto
- [ ] Atualizações automáticas
- [ ] Suporte a mais sites (Vimeo, etc.)

### Versão 2.0
- [ ] Interface web
- [ ] API REST
- [ ] Suporte a downloads em lote

---

## 🔧 Solução de Problemas

### Problemas Comuns

**Crash durante download:**
```bash
# Verifique os logs
tail -f logs/app.log

# Execute o teste de download
python test_download.py

# Teste a conexão
python main.py --test-connection
```

**Interface não responde:**
```bash
# Force o fechamento
pkill -f "python.*main.py"

# Reinicie a aplicação
python main.py
```

**Erro de dependências:**
```bash
# Reinstale as dependências
pip install -r requirements.txt

# Ou use o script de instalação
python install.py
```

**URL inválida:**
- Verifique se é uma URL do YouTube válida
- Teste com: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`

**Caminho inválido:**
- Use caminhos absolutos
- Verifique permissões da pasta
- Evite caracteres especiais no nome

### Debugging

```bash
# Modo debug
python main.py --debug

# Verifique logs em tempo real
tail -f logs/app.log

# Teste de componentes
python -c "from utils.validators import URLValidator; v = URLValidator(); print(v.is_youtube_url('https://www.youtube.com/watch?v=dQw4w9WgXcQ'))"
```

### URLs de Teste
```
# Vídeo curto (para testes)
https://www.youtube.com/watch?v=dQw4w9WgXcQ

# Vídeo educativo
https://www.youtube.com/watch?v=9bZkp7q19f0

# Música (para teste de MP3)
https://www.youtube.com/watch?v=L_jWHffIx5E
```

---

**⭐ Se este projeto foi útil para você, considere dar uma estrela!**
