"""Servidor MCP unificado dos dicionarios de portugues (leternos/mcp).

Reune, em um unico servidor Model Context Protocol, as tres skills de
dicionario do projeto:

- **definicoes** — Ad Verbum: consulta comparada de 4 obras (Candido de
  Figueiredo 1931, Aurelio 2010, Aulete Caldas, Morais e Silva 1789).
- **sinonimos** — Dicionario de Sinonimos de Rocha Pombo (ABL).
- **analogico** — Dicionario Analogico (metodo Roget) de F. F. dos Santos
  Azevedo, com navegacao por grupos, antagonicos e classificacao.

Cada backend reproduz a mesma logica de busca das skills originais
(normalizacao sem acentos + sugestoes fuzzy `difflib`).
"""

__version__ = "0.1.0"
