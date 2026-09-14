# ADR-0001: Não Usar Emojis

**Status:** Accepted
**Date:** 2026-06-09
**Deciders:** Projeto YoutCatcher

## Context

YoutCatcher é um aplicativo desktop utilitário. A experiência precisa ser clara, profissional, previsível e consistente entre sistemas operacionais. Emojis podem renderizar de formas diferentes, criar ruído visual e dificultar acessibilidade em leitores de tela, logs e documentação técnica.

## Decision

Não usar emojis na interface, documentação, scripts, logs, mensagens de erro ou arquivos de configuração do projeto.

Símbolos técnicos só devem aparecer quando forem parte necessária de um formato, comando, código, expressão regular ou saída de biblioteca externa.

## Options Considered

### Option A: Permitir emojis em textos informais

| Dimension | Assessment |
|-----------|------------|
| Complexity | Low |
| Cost | Low |
| Consistency | Low |
| Team familiarity | High |

**Pros:** Comunicação mais casual em scripts e documentação.
**Cons:** Visual inconsistente, mais ruído e maior chance de regressões de UX.

### Option B: Proibir emojis no projeto

| Dimension | Assessment |
|-----------|------------|
| Complexity | Low |
| Cost | Low |
| Consistency | High |
| Team familiarity | High |

**Pros:** Interface mais limpa, documentação mais técnica e logs mais fáceis de ler.
**Cons:** Requer revisão ativa ao escrever mensagens novas.

## Trade-off Analysis

A opção B favorece consistência e manutenção. Para um app desktop utilitário, clareza pesa mais que expressividade informal.

## Consequences

- Textos de UI e documentação devem usar palavras claras em vez de emojis.
- Scripts devem imprimir mensagens sem ícones decorativos.
- Revisões devem tratar emojis como regressão visual.

## Action Items

1. [x] Remover emojis existentes da UI, README e scripts.
2. [x] Documentar a regra como ADR aceita.
3. [ ] Adicionar verificação automatizada para bloquear emojis em CI.
