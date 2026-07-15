---
name: analogico
description: Consulta ao Dicionário Analógico da Língua Portuguesa com navegação interativa entre verbetes
---

# Dicionário Analógico — Consulta Interativa

Consulta ao *Dicionário Analógico da Língua Portuguesa* de Francisco Ferreira
dos Santos Azevedo (método Roget). Base extraída do EPUB, cobrindo **todos os
~1000 grupos** (1029 verbetes).

## Como usar

- Buscar uma palavra: "buscar moderação" ou "analogico moderação"
- Explorar um conceito: "palavras relacionadas a calma"
- Ver um verbete específico: "verbete 174" / "mostrar grupo 858"

## Dados (em `data/`)

- `data/grupos.json` — 1029 grupos verbatim: `numero`, `titulo`, `polo`,
  `antagonico`, trilha de classificação, `secoes` (substantivos, verbos,
  adjetivos, advérbios, interjeições, frases), `remissoes`.
- `data/indice.json` — índice geral (~80,9 mil termos → grupos).
- `data/classificacao.json` — árvore Classe›Divisão›Subdivisão›Grupos.
- `data/buscar.py` — helper de busca (stdlib), com fuzzy difflib.

## Consulta (helper)

```bash
python data/buscar.py moderação      # palavra → grupos
python data/buscar.py --grupo 174    # grupo formatado
```

```python
from buscar import buscar_palavra, grupo, grupos_de, antagonico
grupos_de("esperança")   # grupos onde a palavra aparece
grupo("858")             # verbete completo
antagonico("858")        # grupo oposto (859)
```

## Apresentação

Para o cartão visual (tese ▲ / antítese ▼, navegação entre verbetes), use a
skill `dicionario-analogico` em `projectA/.claude/skills/`, que já traz o
template do Artifact e as regras de preenchimento.

## Notas

- Total de verbetes: 1029 (grupos 1–1000 + 29 intercalados).
- Conteúdo verbatim do EPUB; navegação fluida por remissões e antagônicos.
