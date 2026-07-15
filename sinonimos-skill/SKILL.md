---
name: sinonimos
description: >-
  Consulta ao Dicionario de Sinonimos da Lingua Portuguesa de Rocha Pombo (2a ed.,
  Academia Brasileira de Letras, Colecao Antonio de Morais Silva v.10) a partir do
  indice local sinonimos.json (951 verbetes, 6.227 chaves). Use quando o usuario
  pedir sinonimos de uma palavra em portugues, quiser a distincao de sentido entre
  palavras proximas (ex.: "diferenca entre esperanca e confianca"), procurar o
  termo mais preciso para uma ideia, ou mencionar "sinonimo", "sinonimos", "Rocha
  Pombo", "dicionario de sinonimos". Fonte unica. Mesma arquitetura da skill
  `dicionario` (Ad Verbum): reproduz a busca do app (normalizacao sem acentos/
  pontos/hifens e sugestoes fuzzy difflib cutoff 0.72, n=6) e renderiza o resultado
  dentro do Cowork como cards HTML, sem abrir navegador nem servidor.
---

# Dicionario de Sinonimos - Rocha Pombo

Consulta os grupos de sinonimos do classico **Dicionario de Sinonimos da Lingua
Portuguesa** de Rocha Pombo (Jose Francisco da Rocha Pombo, 1857-1933), na 2a
edicao da Academia Brasileira de Letras (Rio de Janeiro, 2011; Colecao Antonio de
Morais Silva, v. 10), a partir do indice local `sinonimos.json`:

- **951 verbetes** (grupos de sinonimos numerados), da 3 a 949 mais os dois
  verbetes iniciais sobre as preposicoes.
- **6.227 chaves de busca** - cada cabeca de verbete e cada sinonimo listado
  aponta para o(s) grupo(s) a que pertence; reforcado pelo Indice Remissivo
  original da obra (resolucao por pagina).

Diferente da skill `dicionario` (que compara quatro obras), esta e de **fonte
unica** e centrada em **sinonimia com distincao de sentido**: cada verbete traz o
grupo de palavras proximas e a discussao que as diferencia (as famosas notas de
Roquete, Bruns., Lacerda, etc. compiladas por Rocha Pombo).

## Como funciona (paridade com o app)

Reproduz a mesma logica de busca do `/api/lookup` do Ad Verbum:

1. `norm(palavra)` = minusculas, remove `.` e `-`, e remove acentos (NFD, descarta
   marcas Mn). Ex.: `ADVENTÍCIO`, `adventicio` e `adventício` caem na mesma chave
   `adventicio`.
2. Acerto exato: a chave aponta para uma lista de verbetes (um sinonimo pode
   pertencer a mais de um grupo - ex.: `confianca` aparece em AFOITO, CONFIANCA e
   ESPERANCA).
3. Se nao houver acerto: `difflib.get_close_matches(chave, KEYS, n=6, cutoff=0.72)`,
   com `KEYS` na ordem de insercao do indice (mesmo desempate do app).

## Passo a passo

1. **Localizar os dados.** O script precisa de `sinonimos.json`. Ele vem junto na
   pasta `data/` da skill e e descoberto automaticamente por `scripts/lookup.py`.
   Se voce mantiver o JSON em outra pasta (ex.: a pasta do projeto conectada no
   Cowork), passe `--data /caminho/para/data` ou defina `SINONIMOS_DATA`.

2. **Consultar.** Rode o script (na 1a vez ele constroi o cache SQLite; depois as
   consultas sao instantaneas):

   ```bash
   python scripts/lookup.py PALAVRA [PALAVRA ...]     # texto legivel (para o chat)
   python scripts/lookup.py --json PALAVRA            # JSON (query/normalized/results/suggestions)
   python scripts/lookup.py --html PALAVRA            # fragmento HTML (cards) p/ Cowork
   ```

   Em Cowork o script roda no shell do sandbox; se o JSON estiver na pasta
   conectada, aponte `--data .../mnt/<pasta-conectada>/data`.

3. **Mostrar dentro do Cowork (sem navegador).** Rode com `--html`, capture a saida
   (um fragmento `<style>...<div class="sinon">...`) e renderize-a inline com a
   ferramenta de visualizacao do Cowork (show_widget) OU salve como artifact
   (create_artifact) para uma pagina persistente. Para resposta so em texto, use a
   saida padrao (sem `--html`).

## O que cada verbete traz (campos)

`publisher` (Rocha Pombo - Dicionario de Sinonimos), `headword_display` (a cabeca
do grupo, como impressa), `synonyms` (a lista completa de sinonimos do grupo),
`definition` (a discussao que distingue os termos), `page` (pagina na obra),
`number` (numero do verbete), `matched` (a chave consultada - realcada nos cards).

## Velocidade

- Cache SQLite construido 1x a partir do `sinonimos.json` (~1s), gravado por padrao
  em `data/sinonimos.sqlite` (ao lado da fonte). Reusado em todas as sessoes.
- Acerto exato: SELECT indexado, poucos ms por invocacao.
- Sugestao fuzzy (palavra inexistente): ~0,1-0,3 s (mesmo custo do difflib do app).
- `--cache-dir DIR` muda o destino do cache; `--rebuild` reconstroi apos atualizar o
  JSON. Se a pasta for somente-leitura, o cache cai automaticamente para um
  diretorio temporario.

## Observacoes

- Um mesmo termo pode aparecer em varios grupos (polissemia) - a busca retorna
  todos. Ao apresentar, mostre a cabeca do grupo, a lista de sinonimos (realcando o
  termo consultado) e a discussao de distincao.
- O texto tem otima camada de texto (edicao moderna da ABL); nao ha ruido de OCR
  do tipo "s longo". Uma unica correcao tipografica foi aplicada: a capital inicial
  estilizada que o PDF exporta com espaco (ex.: "A VE" -> "AVE").
- Para reconstruir o indice a partir do PDF, veja `reference/DADOS.md`.
