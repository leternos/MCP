# projectA
Storminders Project A

## Skills

### `dicionario-analogico`

Skill do Claude que replica o *Dicionário Analógico da Língua Portuguesa* de
Francisco Ferreira dos Santos Azevedo (método Roget), para ajudar em escrita,
revisão, tradução, poesia e escolha estilística em português.

**Agora com o dicionário inteiro.** Os dados foram extraídos do EPUB (edição
digital, não OCR) e cobrem **todos os ~1000 grupos** — não mais só até o 135.

Estrutura em `.claude/skills/dicionario-analogico/`:

- `SKILL.md` — ponto de entrada (quando ativar, procedimento, formato do cartão)
- `references/metodo.md` — o método analógico em profundidade
- `references/classificacao.md` — árvore dos 1000 grupos (referência textual)
- `references/abreviaturas.md` — legenda das abreviaturas
- **`data/grupos.json`** — os **1029 grupos** verbatim (seções por classe
  gramatical, polo tese/antítese, antagônico, remissões)
- **`data/indice.json`** — índice geral alfabético (~80,9 mil termos → grupos)
- **`data/classificacao.json`** — árvore navegável Classe›Divisão›Subdivisão›Grupos
- **`data/buscar.py`** — helper de consulta sem dependências (palavra→grupos,
  grupo por número, navegação, fuzzy difflib)
- `data/prefacios/` — prólogo, apresentação, "como usar", abreviaturas, quadro sinóptico
- `data/LEIA-ME.md` / `data/QUALIDADE.md` — esquema dos dados e relatório de extração
- `assets/template.html` + `assets/exemplo-*.html` — template e exemplos do
  cartão visual (Artifact) publicado a cada consulta

A mesma base está espelhada em `../data/` na raiz do projeto, para uso fora da skill.
