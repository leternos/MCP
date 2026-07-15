# Base de dados — Dicionário Analógico da Língua Portuguesa

Extração estruturada do EPUB de **Francisco Ferreira dos Santos Azevedo**,
*Dicionário Analógico da Língua Portuguesa — ideias afins / thesaurus*
(método Roget). Edição digital limpa (não OCR).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `grupos.json` | **1029 grupos** (1–1000 + 29 intercalados) verbatim |
| `indice.json` | Índice geral alfabético — **80.859 termos → grupos** |
| `classificacao.json` | Árvore Classe › Divisão › Subdivisão › Grupos (6 classes, 24 divisões) |
| `buscar.py` | Helper de consulta sem dependências (só stdlib) |
| `prefacios/` | Prólogo, apresentação, "como usar", abreviaturas, quadro sinóptico |
| `indice_suspeitos.json` | 51 entradas do índice com números defeituosos na fonte |
| `QUALIDADE.md` | Relatório de extração e cobertura |

## Esquema — `grupos.json`

Array de objetos:

```json
{
  "numero": "858",
  "titulo": "Esperança",
  "polo": "tese",              // tese | antitese | neutro
  "antagonico": "859",         // número do grupo oposto, ou null
  "classe": "CLASSE VI. AFEIÇÕES",
  "divisao": "Divisão II. AFEIÇÕES PESSOAIS",
  "subdivisao": "2o) Particulares",
  "subsubdivisao": "",
  "secoes": {
    "substantivos": "...", "verbos": "...", "adjetivos": "...",
    "adverbios": "...", "interjeicoes": "...", "frases": "...", "outros": "..."
  },
  "remissoes": ["443","484","515","705","865"],
  "marcador_img": "image_rsrc2ZTW.jpg"
}
```

## Esquema — `indice.json`

Array de `{ "t": termo, "g": [números de grupo] }`, na ordem alfabética original:

```json
{ "t": "esperança", "g": ["484", "507"] }
```

## Uso — `buscar.py`

```bash
python buscar.py esperança         # palavra → grupos (exato, prefixo, fuzzy)
python buscar.py --grupo 858       # imprime o grupo já formatado
python buscar.py --classe          # árvore de classes e divisões
```

Como módulo:

```python
from buscar import grupo, buscar_palavra, grupos_de, antagonico, buscar_titulo
g   = grupo("858")            # objeto do grupo 858
gs  = grupos_de("coragem")    # lista de grupos onde "coragem" aparece
opp = antagonico("858")       # grupo 859
```

A normalização (sem acento/pontuação, minúsculas) e o fuzzy `difflib`
(cutoff 0.72) reproduzem o comportamento de busca dos apps do projeto.
