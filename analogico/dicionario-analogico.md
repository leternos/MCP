---
name: dicionario-analogico
description: Consulta interativa do Dicionário Analógico da Língua Portuguesa com navegação entre verbetes
---

# Dicionário Analógico — Consulta Interativa

> Nota: este arquivo era um protótipo (schema `entries.json`/`word_index.json`).
> Foi atualizado para a base real extraída do EPUB. A skill canônica, com o
> cartão visual (Artifact), está em
> `projectA/.claude/skills/dicionario-analogico/SKILL.md`.

Consulta ao *Dicionário Analógico da Língua Portuguesa* (F. F. dos Santos
Azevedo, método Roget). Base verbatim do EPUB: **1029 grupos** + índice geral.

## Dados (em `data/`)

- `data/grupos.json` — grupos: `numero`, `titulo`, `polo`, `antagonico`,
  classificação, `secoes` (por classe gramatical), `remissoes`.
- `data/indice.json` — índice geral (~80,9 mil termos → grupos).
- `data/classificacao.json` — árvore Classe›Divisão›Subdivisão›Grupos.
- `data/buscar.py` — busca (stdlib): exata, prefixo, fuzzy difflib.

## Fluxo de consulta interativa

1. **Busca** — palavra do usuário → `buscar_palavra` (via `indice.json`),
   retorna os grupos candidatos.
2. **Resultados** — liste os grupos (número + título) como itens clicáveis.
3. **Detalhe** — ao escolher um grupo, mostre `secoes` (substantivos, V., Adj.,
   Adv., Interj., FRASES), o antagônico e as remissões.
4. **Navegação** — números de remissão e o antagônico levam a outros grupos.

## Exemplo (mínimo)

```python
from buscar import buscar_palavra, grupo, resumo_grupo

r = buscar_palavra("moderação")     # {'exatos': [...], 'sugestoes': [...]}
for e in r["exatos"]:
    print(e["t"], "→", ", ".join(e["g"]))

print(resumo_grupo(grupo("174")))   # verbete formatado
```

Para o HTML/cartão visual completo (tese ▲ / antítese ▼, tema claro/escuro),
use o `assets/template.html` da skill `dicionario-analogico` em `projectA/`.
