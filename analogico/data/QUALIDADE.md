# Relatório de extração e qualidade

Fonte: EPUB *Dicionário Analógico da Língua Portuguesa* (F. F. dos Santos Azevedo).
Edição digital com texto real (não OCR) — extração de alta fidelidade.

## Cobertura

- **Grupos:** 1029 no total.
  - Inteiros **1–1000: completos, sem furos** (o grupo 412 "Vozes de animais",
    de formatação atípica, foi recuperado).
  - **29 grupos intercalados** (sufixo "a"–"e"): 16a, 20a, 100a, 175a, 180a,
    356a, 374a, 383a, 402a, 408a, 420a, 440a–440e, 465a, 480a, 604a, 609a,
    615a, 692a, 777a, 901a, 914a, 927a, 954a, 983a, 988a.
- **Pares tese/antítese:** 740 grupos pareados (370 pares) via marcador ▲/▼;
  258 grupos neutros (sem oposto).
- **Seções preenchidas:** substantivos 1029, verbos 896, adjetivos 957,
  advérbios 580, interjeições 102, frases 226.
- **Índice geral:** 80.859 entradas, 147.314 remissões termo→grupo.
- **Classificação:** 6 classes, 24 divisões, faixas conferidas contra a
  tabela-mestra do próprio livro (I:1–179, II:180–315, III:316–449,
  IV:450–599, V:600–819, VI:820–1000).

## Fidelidade e limitações conhecidas

- O texto dos grupos é **verbatim**: termos, marcadores de registro
  (`bras./port./poét./p. us.` etc.) e remissões numéricas preservados.
- **51 entradas do índice** (0,06%) trazem números de grupo grudados/quebrados
  **no próprio EPUB** (ex.: "8236", "760826", "40a"). Não foram "adivinhados";
  estão listados em `indice_suspeitos.json` para conferência manual.
- Números separados por espaço (sem vírgula) no índice foram corrigidos
  automaticamente (recuperando remissões que ficariam presas ao termo).
- A categorização "FRASES" segue os rótulos do livro (FRASES:/FRASE:/Frases:);
  em pouquíssimos casos frases-feitas podem aparecer coladas à seção anterior.

## Como foi extraído

Parsing direto do XHTML do EPUB (âncoras: `class_s2ZMZ` para verbetes,
`class_s2ZMY-0` para V./Adj./Adv./Interj., `class_sG4F` para o índice,
`alt=""` das imagens para abreviaturas e quadro sinóptico). Sem OCR.
