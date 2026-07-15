# Dicionários de Português — skills + MCP unificado

Coleção de dicionários clássicos de português em língua, empacotados como
skills e agora unificados sob um **servidor MCP** comum.

## Servidor MCP unificado → [`server/`](server/)

Um único servidor [Model Context Protocol](https://modelcontextprotocol.io) que
expõe as três obras como ferramentas (`definicoes`, `sinonimos`, `analogico`,
`grupo`, `classificacao`, `buscar_tudo`). Veja [`server/README.md`](server/README.md)
para instalação, configuração no Claude Desktop/Cowork e detalhes das tools.

## As três obras

| Dicionário | Autor / edição | Pasta | Skill |
|---|---|---|---|
| **Ad Verbum** (definições comparadas de 4 obras) | Figueiredo 1931 · Aurélio 2010 · Aulete · Morais 1789 | `dicionario/data/` *(combined.json não versionado)* | `dicionario.skill` |
| **Sinônimos** | Rocha Pombo — Dic. de Sinônimos (ABL) | `sinonimos-skill/`, `sinonimos-rag/` | `sinonimos.skill` |
| **Analógico** (método Roget) | F. F. dos Santos Azevedo | `analogico/` | `dicionario-analogico.skill` |

Cada obra reproduz a mesma lógica de busca: normalização sem acentos +
sugestões *fuzzy* (`difflib`, cutoff `0.72`, `n=6`). As skills originais
(consulta via CLI + cards HTML para o Cowork) continuam em suas pastas; o
servidor MCP apenas as reúne numa interface única.

## Estrutura

```
.
├── server/            # servidor MCP unificado (Python / FastMCP)  ← comece aqui
├── analogico/         # skill + dados do Dicionário Analógico (Roget)
├── sinonimos-skill/   # skill + dados do Dic. de Sinônimos (Rocha Pombo)
├── sinonimos-rag/     # variante RAG dos sinônimos (mesmo sinonimos.json)
├── dicionario.skill   # pacote da skill Ad Verbum (definições)
├── sinonimos.skill    # pacote da skill Sinônimos
└── dicionario-analogico.skill  # pacote da skill Analógico (apresentação)
```
