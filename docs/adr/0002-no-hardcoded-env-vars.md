# ADR-0002: Não Usar Variáveis de Ambiente Hardcoded

**Status:** Accepted
**Date:** 2026-06-09
**Deciders:** Projeto YoutCatcher

## Context

Configurações hardcoded via variáveis de ambiente tornam o comportamento do app menos previsível, especialmente em ambiente desktop. Também aumentam o risco de vazar valores sensíveis ou mascarar dependências implícitas.

## Decision

Não definir nem depender de variáveis de ambiente hardcoded no código do YoutCatcher.

Configurações do aplicativo devem usar mecanismos explícitos, como `config/config.json`, argumentos de linha de comando futuros ou seletores na interface. Caso uma integração futura precise ler variáveis de ambiente, ela deve ser opt-in, documentada e nunca conter valores sensíveis ou nomes de ambiente fixados diretamente no fluxo principal.

## Options Considered

### Option A: Usar `.env` e `python-dotenv`

| Dimension | Assessment |
|-----------|------------|
| Complexity | Medium |
| Cost | Low |
| Desktop fit | Low |
| Team familiarity | Medium |

**Pros:** Popular em serviços backend e fácil de usar em desenvolvimento.
**Cons:** Menos natural para app desktop, incentiva configuração implícita e amplia risco de valores sensíveis locais.

### Option B: Usar configuração local explícita

| Dimension | Assessment |
|-----------|------------|
| Complexity | Low |
| Cost | Low |
| Desktop fit | High |
| Team familiarity | High |

**Pros:** Mais previsível para usuário final, auditável e compatível com UI de preferências.
**Cons:** Exige migração se algum fluxo futuro realmente precisar de segredos externos.

## Trade-off Analysis

A opção B encaixa melhor em um aplicativo desktop. O app deve ser configurável sem exigir conhecimento de shell, sessão ou arquivos `.env`.

## Consequences

- `python-dotenv` não faz parte das dependências padrão.
- O app não deve chamar `os.environ[...] = ...` para alterar comportamento de dependências.
- Configurações persistentes pertencem ao arquivo JSON local.
- Integrações futuras que precisem de segredos devem passar por nova ADR ou revisão explícita.

## Action Items

1. [x] Remover dependência de `python-dotenv`.
2. [x] Remover documentação que recomenda `.env`.
3. [x] Remover alteração hardcoded de variável de ambiente em script de desenvolvimento.
4. [ ] Adicionar teste ou lint para detectar `os.environ[...] =` no código.
