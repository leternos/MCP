# Estrutura de dados - Sinonimos (Rocha Pombo)

## Fonte
Dicionario de Sinonimos da Lingua Portuguesa, Rocha Pombo. 2a ed., Academia
Brasileira de Letras, Rio de Janeiro, 2011. Colecao Antonio de Morais Silva, v. 10.
PDF: `cams-10-dicionario_de_sinonimos_da_lingua_portuguesa-para_internet.pdf`
(526 paginas; boa camada de texto).

## Indice: sinonimos.json
Um unico objeto JSON:

```jsonc
{
  "source": { "author", "title", "edition", "collection", "groups", "keys" },
  "groups": [                       // 951 verbetes, na ordem da obra
    {
      "n": 164,                     // numero do verbete (int) ou null (2 verbetes iniciais)
      "headword": "ADVENTÍCIO",     // cabeca do grupo, como impressa
      "members": ["ADVENTÍCIO", "ádvena", "alienígena", "forasteiro", "estrangeiro"],
      "definition": "Todas estas palavras designam ...",  // discussao de distincao
      "page": 113                   // pagina impressa na obra
    }
  ],
  "index": {                        // norm(palavra) -> [indices em groups]
    "adventicio": [123],
    "estrangeiro": [123, ...]
  }
}
```

`norm(palavra)`:
1. `palavra.strip().lower()`
2. remove `.` e `-`  (regex `[.\-]`)
3. remove acentos: `unicodedata.normalize('NFD', x)` descartando categoria `Mn`
(Nao remove espacos - identico ao app Ad Verbum.)

## Como o indice e montado
1. **Membros (primario).** Cada palavra da linha de cabeca do verbete (a cabeca em
   MAIUSCULAS + os sinonimos ate o travessao) vira uma chave -> aquele grupo. Um
   termo em varios grupos acumula varios indices.
2. **Indice Remissivo (reforco).** A obra traz, no fim, um indice remissivo
   `palavra -> pagina(s)`. Cada palavra e resolvida para o grupo daquela pagina:
   se a pagina tem 1 so grupo, anexa direto; se tem varios, so anexa quando ha um
   unico grupo cujo membro casa por prefixo (senao ignora, deixando p/ o fuzzy).
   Isso acrescenta flexoes e formas que nao aparecem na linha de cabeca.

## Verbete resolvido (o que lookup.py devolve por chave)
| campo             | tipo        | descricao                                        |
|-------------------|-------------|--------------------------------------------------|
| publisher         | str         | "Rocha Pombo — Dicionario de Sinonimos ..."      |
| headword_display  | str         | cabeca do grupo (com acentos/maiusculas)         |
| synonyms          | list[str]   | lista completa de sinonimos do grupo             |
| definition        | str         | discussao que distingue os termos                |
| page              | int         | pagina na obra                                   |
| number            | int \| null | numero do verbete                                |
| matched           | str         | chave consultada (realcada nos cards)            |

## Busca replicada (paridade com app/main.py)
```
key = norm(word)
results = INDEX.get(key)              # lista de verbetes resolvidos
if results: return {"query","normalized","found":True,"results"}
suggestions = difflib.get_close_matches(key, KEYS, n=6, cutoff=0.72)
return {"query","normalized","found":False,"results":[],"suggestions"}
```
`KEYS` = chaves de `index` na ordem de insercao.

## Numeros do parser (referencia)
- 951 grupos (100% dos verbetes; nenhum ausente no intervalo 1-949 + 2 iniciais).
- 6.227 chaves de busca (5.990 de membros + reforco do remissivo).
- Corpo cortado no fim do ultimo verbete (ZUMBIDO, p.482), antes da bibliografia
  "Autores que foram consultados" e do Indice Remissivo.

## Notas de extracao (para reconstruir)
- Cabecalhos de pagina ("Dicionario de Sinonimos ... /ornament NN") sao removidos;
  o numero da pagina impressa vem desse cabecalho.
- Fronteira de verbete = linha so com o numero seguida da linha da cabeca em
  MAIUSCULAS (aceita tambem cabeca de 1 letra + virgula, ex.: "A, para ...").
- De-hifenizacao de fim de linha ("foras-\nteiro" -> "forasteiro").
- Capital inicial estilizada exportada com espaco: colapsa espaco entre duas
  maiusculas ("A VE" -> "AVE", "A V ALIAR" -> "AVALIAR"). Cabecas separadas por
  virgula (co-cabecas) nao sao afetadas.
- Membros separados por `,` e `;`; discussao comeca no primeiro travessao `–`.
- Variantes entre parenteses sao preservadas na cabeca (ex.: "AVARENTO (avaro)").

## Variaveis de ambiente
- `SINONIMOS_DATA` (ou `DICT_RAG_DATA`): pasta que contem `sinonimos.json`
  (senao autodescoberta relativa a skill / pasta conectada no Cowork).
