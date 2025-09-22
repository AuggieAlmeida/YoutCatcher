# Projeto: Downloader de Vídeos do YouTube

## 🎯 Objetivo
Criar um aplicativo desktop simples, intuitivo e robusto para que meu pai possa baixar vídeos do YouTube no computador, com uma interface moderna feita em **CustomTkinter**.  
O app deve seguir **boas práticas de arquitetura, testes, logging e qualidade de código**, garantindo escalabilidade e fácil manutenção.

---

## 📌 Funcionalidades Principais
1. **Entrada de URL**
   - Caixa de texto para colar o link do YouTube.
   - Validação do link antes de prosseguir.

2. **Opções de Download**
   - Dropdown para escolher qualidade:
     - Alta resolução (vídeo + áudio)
     - Resolução média
     - Apenas áudio (MP3)
   - Definir pasta de destino (padrão: "Vídeos").

3. **Progresso do Download**
   - Barra de progresso em tempo real.
   - Exibição de status (ex.: "Iniciando", "50% concluído", "Download concluído!").

4. **Histórico**
   - Exibir últimos vídeos baixados com título + data/hora.
   - Persistência inicial em **JSON**, com possibilidade futura de migrar para **SQLite**.

---

## 🖥️ Requisitos Técnicos
- **Linguagem:** Python 3.11+
- **Bibliotecas:**
  - `yt-dlp` (download de vídeos)
  - `customtkinter` (interface gráfica)
  - `logging` (logs estruturados)
  - `pytest` ou `unittest` (testes unitários)
  - `python-dotenv` (variáveis de ambiente)
- **Distribuição:**
  - Windows `.exe` via PyInstaller
  - (Opcional) Linux/Mac binários

---

## 🏛️ Arquitetura do Projeto
O app seguirá o padrão **MVC (Model-View-Controller)**:

- **Model**  
  - Representação de vídeos e histórico  
  - Persistência em JSON (futuro: SQLite)  
  - Validação de URLs  

- **View**  
  - Interface gráfica em **CustomTkinter**  
  - Componentes: campo de link, dropdown, botões, barra de progresso, histórico  

- **Controller**  
  - Intermediação entre View e Model  
  - Lida com eventos da UI  
  - Atualiza barra de progresso e status em tempo real  

- **Service Layer (camada de serviços)**  
  - `download_service` (gerencia yt-dlp e callbacks de progresso)  
  - `history_service` (manipula histórico de downloads)  

- **Utils**  
  - `logger.py` (configuração de logs)  
  - `validators.py` (validação de links, paths, etc.)  

---

## ⚙️ Configuração
- Arquivo `config/config.json` para preferências do app:
  - Pasta padrão de downloads  
  - Qualidade preferida  
  - Tema (claro/escuro)  
- Arquivo `.env` para variáveis sensíveis (se necessário).  

---

## 🌍 Internacionalização (i18n)
- Suporte inicial em `pt-BR` (mensagens amigáveis).  
- Estrutura preparada para outros idiomas (`locales/pt.json`, `locales/en.json`).  

---

## 📝 Logging
- Usar `logging` com níveis: `INFO`, `WARNING`, `ERROR`.  
- Salvar logs em `logs/app.log`.  
- Exemplo de entradas:  
  - `INFO`: Download iniciado/finalizado  
  - `WARNING`: Rede instável  
  - `ERROR`: Link inválido ou falha no yt-dlp  

---

## 🧪 Testes e Qualidade
- **Testes Unitários** para:
  - Funções de download  
  - Validação de URLs  
  - Manipulação de histórico  
- **Testes de Integração** para fluxo completo (download real).  
- **Meta:** >80% de cobertura de testes.  
- **Padrão de Código:**  
  - Seguir PEP8  
  - Usar `black` ou `ruff` para formatação automática  
  - `pre-commit hooks` para validação antes de commits  

---

## 🔄 CI/CD
- Configuração no **GitHub Actions** para:
  - Rodar testes em cada commit/pull request  
  - Gerar executáveis `.exe` a cada release  
- Possível futura integração com distribuição automática de builds.  

---

## 📊 Métricas de Sucesso
- **Usabilidade:** usuário consegue baixar um vídeo sem ajuda em até **2 minutos**.  
- **Tempo de Resposta:** download inicia em menos de **5 segundos** após colar o link.  
- **Confiabilidade:** erros tratados com mensagens amigáveis + registro em log.  
- **Qualidade:** padrão baixa sempre na **melhor resolução com áudio**.  

---

## 🚀 Futuras Melhorias
- Suporte a playlists completas.  
- Conversão automática para MP3.  
- Tema claro/escuro automático.  
- Multiplataforma (Mac/Linux).  
- Integração com menu de contexto (botão direito em links).  
- Atualizações automáticas do app.  

---

## 📂 Estrutura de Pastas
AugCatcher/
│
├── config/
│ ├── config.json
│ └── locales/
│ └── pt.json
│
├── controller/
│ └── app_controller.py
│
├── model/
│ ├── video_model.py
│ └── history_model.py
│
├── service/
│ ├── download_service.py
│ └── history_service.py
│
├── view/
│ └── main_view.py
│
├── utils/
│ ├── logger.py
│ └── validators.py
│
├── tests/
│ ├── test_download.py
│ └── test_history.py
│
├── logs/
│ └── app.log
│
├── main.py
├── requirements.txt
├── README.md
└── .env (opcional)