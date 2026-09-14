# YoutCatcher

YoutCatcher é um aplicativo desktop em Python para baixar vídeos do YouTube em MP4 ou extrair áudio em MP3. A interface usa CustomTkinter e prioriza um fluxo simples: colar URL, revisar dados do vídeo, escolher qualidade, selecionar pasta e acompanhar o download.

## Características

- Interface desktop moderna com tema claro, escuro ou sistema.
- Busca prévia de título, canal, duração e visualizações antes do download.
- Download em alta qualidade, qualidade média ou apenas áudio.
- Nome de arquivo seguro gerado a partir do título do vídeo.
- Histórico persistente com status, data, qualidade, tamanho e ação para abrir a pasta.
- Estatísticas básicas de uso.
- Configuração local em JSON, sem variáveis de ambiente hardcoded.
- Regra visual do projeto: não usar emojis na interface, documentação ou scripts.

## Requisitos

- Python 3.11 ou 3.12.
- Windows, macOS ou Linux.
- FFmpeg disponível no sistema para extração de áudio em MP3.

Python 3.13 ou 3.14 não é suportado neste app desktop por enquanto. No macOS, essas versões podem quebrar tkinter, pip ou dependências transitivas como `darkdetect`. Use Python 3.12 de preferência.

## Instalação

```bash
git clone https://github.com/seu-usuario/YoutCatcher.git
cd YoutCatcher
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Se você já tem um `venv` criado com Python 3.13 ou 3.14, recrie o ambiente:

```bash
./recreate_venv.sh
```

Quando o Python do Homebrew falhar com erro de `pyexpat` ou `libexpat`, instale `uv` e use o mesmo script. Ele baixa um Python 3.12 isolado e cria o `venv` a partir dele:

```bash
brew install uv
./recreate_venv.sh
```

No Windows:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Fluxo principal:

1. Cole a URL do YouTube.
2. Clique em `Buscar dados` para revisar o vídeo.
3. Escolha a qualidade.
4. Selecione a pasta de destino.
5. Clique em `Baixar`.
6. Acompanhe o progresso e consulte o histórico ao final.

## Estrutura

```text
YoutCatcher/
├── config/                 # Locales e configuração gerada localmente
├── controller/             # Coordenação entre UI, serviços e modelos
├── model/                  # Modelos de vídeo, requisição, resultado e histórico
├── service/                # Download e persistência de histórico
├── view/                   # Interface CustomTkinter
├── utils/                  # Logger e validadores
├── tests/                  # Testes unitários
├── docs/adr/               # Decisões arquiteturais
├── main.py                 # Entrada principal
├── install.py              # Instalação assistida
└── build.py                # Build com PyInstaller
```

## Configuração

O app cria `config/config.json` quando necessário. Configurações sensíveis ou dependentes do ambiente devem ser feitas por arquivo de configuração local, argumentos explícitos ou integração futura segura. Não adicione variáveis de ambiente hardcoded ao código.

Exemplo de configuração:

```json
{
  "app": {
    "name": "YoutCatcher",
    "version": "1.0.0"
  },
  "download": {
    "default_quality": "high_quality",
    "max_concurrent_downloads": 1
  },
  "ui": {
    "theme": "system",
    "window_size": {"width": 1080, "height": 760},
    "show_notifications": true
  },
  "history": {
    "max_entries": 100,
    "auto_cleanup_days": 30
  }
}
```

## Testes

```bash
pytest
```

Para cobertura:

```bash
pytest --cov=. --cov-report=term-missing
```

## Build

```bash
python build.py
```

O script gera executáveis em `dist/` e uma versão portável em `dist/YoutCatcher-Portable/`.

## Regras de ouro

As decisões estão documentadas em `docs/adr/`.

- Não usar emojis em UI, documentação, logs ou scripts.
- Não usar variáveis de ambiente hardcoded.

## Licença

MIT. Consulte `LICENSE`.
