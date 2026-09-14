# Projeto: YoutCatcher

## Objetivo

Criar um aplicativo desktop simples, moderno e robusto para baixar vídeos do YouTube no computador. O app deve ser confortável para uso não técnico e manter boas práticas de arquitetura, testes, logging e qualidade de código.

## Regras de Ouro

- Não usar emojis na interface, documentação, scripts ou logs.
- Não usar variáveis de ambiente hardcoded.
- Preferir configuração explícita em `config/config.json`.

## Funcionalidades Principais

1. Entrada de URL
   - Campo para colar o link do YouTube.
   - Validação antes de buscar dados ou baixar.

2. Revisão do vídeo
   - Exibir título, canal, duração e visualizações quando disponíveis.
   - Gerar nome de arquivo seguro a partir do título.

3. Opções de download
   - Alta qualidade (1080p).
   - Qualidade média (720p).
   - Apenas áudio (MP3).
   - Pasta de destino com padrão em `YoutCatcher` dentro da pasta de vídeos do sistema.

4. Progresso
   - Barra de progresso em tempo real.
   - Status textual claro.
   - Cancelamento solicitado pelo usuário.

5. Histórico
   - Lista dos downloads recentes.
   - Status, data, qualidade e tamanho.
   - Ação para abrir a pasta do arquivo.

## Requisitos Técnicos

- Python 3.11 ou superior.
- `yt-dlp` para download.
- `customtkinter` para interface.
- `logging` para logs estruturados.
- `pytest` para testes.
- PyInstaller para distribuição desktop.

## Arquitetura

O projeto segue MVC com camada de serviços:

- `model/`: modelos de vídeo, resultado de download e histórico.
- `view/`: interface CustomTkinter.
- `controller/`: coordenação de estado, validação e callbacks.
- `service/`: download com yt-dlp e persistência de histórico.
- `utils/`: logger e validadores.

## Configuração

As preferências do app ficam em `config/config.json`, criado automaticamente quando necessário. Configurações sensíveis ou dependentes do ambiente devem passar por revisão antes de entrar no projeto.

## Testes e Qualidade

- Testes unitários para modelos e validadores.
- Testes de integração futuros para fluxo completo.
- Meta de cobertura: acima de 80%.
- Usar `ruff`, `black` e `pytest` antes de releases.

## Métricas de Sucesso

- Usuário consegue baixar um vídeo sem ajuda em até 2 minutos.
- Download inicia em menos de 5 segundos após confirmar dados, desconsiderando latência externa.
- Erros aparecem com mensagem amigável e log técnico.
- A pasta final do arquivo é fácil de encontrar pelo histórico.

## Futuras Melhorias

- Suporte a playlists.
- Tela de preferências completa.
- Verificação automatizada para bloquear emojis.
- Verificação automatizada para bloquear `os.environ[...] =`.
- Empacotamento e assinatura por plataforma.

## Estrutura de Pastas

```text
YoutCatcher/
├── config/
├── controller/
├── docs/adr/
├── model/
├── service/
├── tests/
├── utils/
├── view/
├── main.py
├── requirements.txt
└── README.md
```
