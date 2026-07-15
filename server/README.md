# Dicionários MCP — servidor unificado

Um único servidor [Model Context Protocol](https://modelcontextprotocol.io) que
reúne as **três skills de dicionário** de português do projeto, cada uma
preservando a mesma lógica de busca já validada (normalização sem acentos +
sugestões *fuzzy* `difflib`, cutoff `0.72`, `n=6`):

| Ferramenta MCP | Obra | Fonte |
|---|---|---|
| `definicoes` | **Ad Verbum** — definições comparadas de 4 obras (Cândido de Figueiredo 1931, Aurélio 2010, Aulete Caldas, Morais e Silva 1789) | `combined.json` (161.946 verbetes) |
| `sinonimos` | **Rocha Pombo** — Dicionário de Sinônimos da Língua Portuguesa (ABL) | `sinonimos.json` (951 verbetes / 6.227 chaves) |
| `analogico` · `grupo` · `classificacao` | **Analógico / Roget** — Dicionário Analógico de F. F. dos Santos Azevedo | `grupos.json`, `indice.json`, `classificacao.json` (1.029 grupos, ~80,9 mil termos) |
| `buscar_tudo` | consulta as três obras de uma vez | — |
| `status` | diagnóstico das fontes de dados | — |

## Ferramentas

- **`definicoes(palavra)`** — definições comparadas; se não houver acerto exato,
  retorna sugestões. (Morais 1789: leia "f" como "s" — tipografia do "s longo".)
- **`sinonimos(palavra)`** — grupos de sinônimos com a discussão que distingue os
  termos. Um termo polissêmico retorna vários grupos.
- **`analogico(palavra)`** — resumo dos grupos temáticos (conceitos) em que a
  palavra aparece. Para o verbete completo, use `grupo`.
- **`grupo(numero)`** — verbete analógico completo (substantivos, verbos,
  adjetivos, advérbios, interjeições, frases) + o grupo **antagônico** (tese/antítese).
- **`classificacao(classe?)`** — árvore Classe › Divisão; com `classe` (ex.: `"I"`)
  detalha as subdivisões e grupos daquela classe.
- **`buscar_tudo(palavra)`** — definições + sinônimos + analógico juntos.

## Dados

Os dados moram no próprio repositório (fonte única, sem duplicação). O servidor
os descobre a partir da raiz do repo:

- Sinônimos → `sinonimos-skill/data/sinonimos.json` (fallback `sinonimos-rag/data/`)
- Analógico → `analogico/data/` (`grupos.json`, `indice.json`, `classificacao.json`)
- Ad Verbum → `dicionario/data/combined.json` **(não versionado — ver abaixo)**

Cada fonte pode ser sobrescrita por variável de ambiente:

| Variável | Aponta para |
|---|---|
| `SINONIMOS_DATA` | pasta ou arquivo `sinonimos.json` |
| `ANALOGICO_DATA` | pasta com os JSON do analógico |
| `DICT_RAG_DATA` | pasta ou arquivo `combined.json` (Ad Verbum) |

> ⚠️ **Ad Verbum precisa do `combined.json`.** Esse índice (~161 mil verbetes)
> não acompanha o repositório por tamanho. Coloque-o em
> `dicionario/data/combined.json` **ou** aponte `DICT_RAG_DATA` para a pasta que o
> contém. Sem ele, `definicoes` responde `available: false` e as demais
> ferramentas seguem funcionando normalmente.

## Instalação e execução

**Windows (mais fácil):** dê um duplo clique em
**`Instalar e Testar Dicionarios.bat`** — ele cria o `.venv`, instala, testa os
dicionários e **imprime a configuração pronta** (com os caminhos da sua máquina)
para colar no Claude Desktop. Guia amigável em [`LEIA-ME.txt`](LEIA-ME.txt).

**Manual:**

```bash
cd server
uv venv && uv pip install -e .        # ou: python -m venv .venv && pip install -e .
python -m dicionarios_mcp             # roda o servidor (stdio)
dicionarios-mcp-check                 # autoteste + imprime a config pronta
```

## Configuração no cliente MCP

### Claude Desktop / Cowork (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "dicionarios": {
      "command": "python",
      "args": ["-m", "dicionarios_mcp"],
      "cwd": "/CAMINHO/PARA/mcp/server",
      "env": {
        "DICT_RAG_DATA": "/CAMINHO/PARA/combined/data"
      }
    }
  }
}
```

Ou, se instalado como pacote, use o entry point `dicionarios-mcp` em `command`.
Exemplos prontos: [`examples/claude_desktop_config.json`](examples/claude_desktop_config.json)
e [`examples/claude_desktop_config.windows.json`](examples/claude_desktop_config.windows.json).

### Windows

O servidor MCP roda **na sua máquina**, então ele lê os arquivos locais direto do
disco — não é preciso subir nada. Aponte `DICT_RAG_DATA` para a pasta do
`combined.json` (ex.: `C:\Users\<voce>\OneDrive\Desktop\dict-rag\data`).

> ⚠️ Em JSON, as barras invertidas do caminho precisam ser **duplicadas**
> (`C:\\Users\\...`) — ou use barras normais (`C:/Users/...`). Prefira o
> `python.exe` do venv em `command` para garantir o `mcp` disponível. Veja
> [`examples/claude_desktop_config.windows.json`](examples/claude_desktop_config.windows.json).

## Arquitetura

```
server/dicionarios_mcp/
├── server.py       # FastMCP: registra as ferramentas
├── normalize.py    # norm() (Ad Verbum/Sinônimos) e norm_analogico() (Roget)
├── datasource.py   # descoberta dos dados no repo + overrides por env
├── adverbum.py     # backend Ad Verbum (definições)
├── sinonimos.py    # backend Rocha Pombo (sinônimos)
└── analogico.py    # backend Roget (grupos, antagônicos, classificação)
```

Os backends carregam os dados em memória na primeira consulta (*lazy*) e os
reutilizam enquanto o servidor vive — sem SQLite, já que o processo é
persistente (ao contrário dos scripts CLI das skills originais).

## Origem

As skills originais e seus dados continuam no repositório
(`analogico/`, `sinonimos-skill/`, `sinonimos-rag/`, e os pacotes `*.skill`).
Este servidor apenas as unifica sob uma interface MCP comum.
