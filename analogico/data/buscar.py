#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
buscar.py — Consulta ao Dicionário Analógico da Língua Portuguesa
(Francisco Ferreira dos Santos Azevedo, método Roget).

Módulo sem dependências externas (só stdlib). Carrega os JSON extraídos
do EPUB e oferece busca por palavra (via índice geral), consulta de grupo
por número, busca por título e navegação pela classificação.

Uso CLI:
    python buscar.py esperança          # busca palavra -> grupos
    python buscar.py --grupo 858        # mostra o grupo 858
    python buscar.py --classe           # imprime a árvore de classes
"""
import json, re, sys, unicodedata, difflib, os

BASE = os.path.dirname(os.path.abspath(__file__))
def _load(name):
    with open(os.path.join(BASE, name), encoding='utf-8') as f:
        return json.load(f)

GRUPOS = {g['numero']: g for g in _load('grupos.json')}
INDICE = _load('indice.json')
try:
    CLASSIF = _load('classificacao.json')
except Exception:
    CLASSIF = None

def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r'[^a-z0-9 ]+', '', s)
    return re.sub(r'\s+', ' ', s).strip()

# índice normalizado: forma normalizada -> lista de (termo, [grupos])
_IDX = {}
for e in INDICE:
    _IDX.setdefault(norm(e['t']), []).append(e)
_KEYS = list(_IDX.keys())

def buscar_palavra(palavra, fuzzy=True, cutoff=0.72, n=6):
    """Retorna dict com 'exatos' (entradas do índice) e, se preciso, 'sugestoes'."""
    q = norm(palavra)
    if q in _IDX:
        return {'query': palavra, 'match': q, 'exatos': _IDX[q], 'sugestoes': []}
    # prefixo/substring
    pref = [k for k in _KEYS if k.startswith(q)][:n] if q else []
    if pref:
        ent = [x for k in pref for x in _IDX[k]]
        return {'query': palavra, 'match': None, 'exatos': ent[:n], 'sugestoes': pref}
    sug = difflib.get_close_matches(q, _KEYS, n=n, cutoff=cutoff) if fuzzy else []
    ent = [x for k in sug for x in _IDX[k]]
    return {'query': palavra, 'match': None, 'exatos': ent[:n], 'sugestoes': sug}

def grupo(numero):
    """Grupo por número (str ou int). Ex.: grupo(858) ou grupo('465a')."""
    return GRUPOS.get(str(numero))

def antagonico(numero):
    g = grupo(numero)
    return grupo(g['antagonico']) if g and g.get('antagonico') else None

def buscar_titulo(texto):
    """Grupos cujo título contém o texto (normalizado)."""
    q = norm(texto)
    return [g for g in GRUPOS.values() if q in norm(g['titulo'])]

def grupos_de(palavra):
    """Atalho: lista de grupos (objetos) para uma palavra, via índice."""
    r = buscar_palavra(palavra)
    nums, seen = [], set()
    for e in r['exatos']:
        for x in e['g']:
            if x not in seen and x in GRUPOS:
                seen.add(x); nums.append(GRUPOS[x])
    return nums

def resumo_grupo(g, largura=90):
    linhas = [f"{g['numero']}. {g['titulo']}  [{g['polo']}]" +
              (f"  ↔ {g['antagonico']}" if g.get('antagonico') else '')]
    trilha = ' › '.join(x for x in [g['classe'], g['divisao'], g['subdivisao'], g['subsubdivisao']] if x)
    if trilha: linhas.append('   ' + trilha[:largura])
    rot = {'substantivos':'S','verbos':'V','adjetivos':'Adj','adverbios':'Adv',
           'interjeicoes':'Interj','frases':'FRASES','outros':'Outros'}
    for k, r in rot.items():
        v = g['secoes'].get(k)
        if v: linhas.append(f"   {r}: {v[:largura]}" + ('…' if len(v) > largura else ''))
    if g.get('remissoes'): linhas.append('   → ' + ', '.join(g['remissoes'][:15]))
    return '\n'.join(linhas)

def _cli():
    args = sys.argv[1:]
    if not args:
        print(__doc__); return
    if args[0] == '--grupo' and len(args) > 1:
        g = grupo(args[1])
        print(resumo_grupo(g) if g else f"Grupo {args[1]} não encontrado."); return
    if args[0] == '--classe':
        if not CLASSIF: print("classificacao.json ausente"); return
        for c in CLASSIF['classes']:
            print(f"CLASSE {c['classe']}. {c['nome']}  ({c['faixa'][0]}–{c['faixa'][1]})")
            for d in c['divisoes']:
                print(f"   Divisão {d['divisao']}. {d['nome']}")
        return
    termo = ' '.join(args)
    r = buscar_palavra(termo)
    if r['match']:
        print(f'"{termo}" encontrado no índice.')
    elif r['sugestoes']:
        print(f'"{termo}" não exato. Sugestões: {", ".join(r["sugestoes"])}')
    else:
        print(f'"{termo}" sem correspondência.'); return
    vistos = []
    for e in r['exatos']:
        print(f'  • {e["t"]}: grupos {", ".join(e["g"])}')
        for x in e['g']:
            if x in GRUPOS and x not in vistos: vistos.append(x)
    print()
    for x in vistos[:6]:
        print(resumo_grupo(GRUPOS[x])); print()

if __name__ == '__main__':
    _cli()
