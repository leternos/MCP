# -*- coding: utf-8 -*-
"""sinonimos.json (Rocha Pombo, cams-10) v5: recupera headwords de 1 letra (A,...). --emit grava."""
import sys, io, re, json, os, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from pypdf import PdfReader

PDF = r"G:\Meu Drive\Skill-Dicionário\SIn\cams-10-dicionario_de_sinonimos_da_lingua_portuguesa-para_internet.pdf"
OUT = r"G:\Meu Drive\Skill-Dicionário\SIn\sinonimos.json"
EMIT = "--emit" in sys.argv
UP = "A-ZÁÉÍÓÚÂÊÔÃÕÀÜÇ"; LO = "a-zá-ÿ"; DASH = "–"

def norm(word):
    word = re.sub(r'[.\-]', '', word.strip().lower())
    return ''.join(c for c in unicodedata.normalize('NFD', word) if unicodedata.category(c) != 'Mn')

TITLE = re.compile(r'Dicion[aá]rio\s+de\s+Sin[oó]nimos', re.I)
def is_header(s): return ('ornament' in s) or bool(TITLE.search(s))
DESPACE = re.compile(r'(?<=[%s]) (?=[%s])' % (UP, UP))
def despace_caps(t):
    prev = None
    while prev != t: prev = t; t = DESPACE.sub('', t)
    return t

reader = PdfReader(PDF); alllines = []
for idx, page in enumerate(reader.pages):
    raw = page.extract_text() or ""; printed = None; kept = []
    for ln in raw.split('\n'):
        s = ln.strip()
        if not s: continue
        if is_header(s):
            m = re.search(r'\b(\d{1,4})\b', s)
            if m: printed = int(m.group(1))
            continue
        kept.append(s)
    if printed is None: printed = idx - 7
    for s in kept: alllines.append((printed, s))

cut = next((i for i,(p,s) in enumerate(alllines) if s.startswith('Autores que foram consultados')), len(alllines))
body = [(p, despace_caps(s)) for (p, s) in alllines[:cut]]
tail = alllines[cut:]

NUMLINE = re.compile(r'^(\d{1,4})$'); NUMHEAD = re.compile(r'^(\d{1,4})\s+([%s].*)$' % UP)
HEAD = re.compile(r'^(?:[%s]{2,}|[%s](?=[,;]))' % (UP, UP))     # 2+ CAPS ou 1 CAP + virgula
HEADLINE = re.compile(r'^[%s]{2,}(?:[ \-][%s]{2,})*\s*[,;]\s+[%s]' % (UP, UP, LO))

starts = {}; n = len(body); i = 0
while i < n:
    pg, s = body[i]
    m = NUMLINE.match(s)
    if m and i+1 < n and HEAD.match(body[i+1][1]):
        starts[i+1] = int(m.group(1)); i += 1; continue
    m2 = NUMHEAD.match(s)
    if m2 and HEAD.match(m2.group(2)): starts.setdefault(i, int(m2.group(1)))
    i += 1
for i,(pg,s) in enumerate(body):
    if i in starts: continue
    if HEADLINE.match(s): starts[i] = None

start_idx = sorted(starts); filtered = []; last_num = 0; began = False
for si in start_idx:
    num = starts[si]
    if not began:
        if num is not None and num <= 3: began = True
        else: continue
    if num is not None:
        if num < last_num - 1: continue
        last_num = num
    filtered.append(si)
start_idx = filtered

def dehyphen_join(seg):
    out = ""
    for s in seg:
        s = s.strip()
        if not s: continue
        if not out: out = s
        elif out.endswith('-') and not out.endswith('--'): out = out[:-1] + s
        else: out = out + ' ' + s
    return out
def fix_spaced_caps(t): return re.sub(r'\b([BCDFGHJKLMNPQRSTVWXZ]) ([%s]{2,})' % LO, r'\1\2', t)
def clean(t):
    t = fix_spaced_caps(t); t = re.sub(r'\s+([,;.:!?)])', r'\1', t); t = re.sub(r'\(\s+', '(', t)
    return re.sub(r'\s{2,}', ' ', t).strip()

groups = []
for gi, si in enumerate(start_idx):
    num = starts[si]
    end = start_idx[gi+1] if gi+1 < len(start_idx) else len(body)
    seg = [body[k][1] for k in range(si, end)]
    while seg and NUMLINE.match(seg[-1].strip()): seg = seg[:-1]
    full = dehyphen_join(seg)
    if DASH in full: head_str, disc = full.split(DASH, 1)
    else:
        mm = re.match(r'^(.*?[.;])\s+(.*)$', full)
        head_str, disc = (mm.group(1), mm.group(2)) if mm else (full, "")
    head_str = head_str.strip().rstrip('.').strip()
    members = [clean(x) for x in re.split(r'[,;]', head_str)]
    members = [m for m in members if m and len(m) <= 40]
    disc = clean(disc)
    if not members: continue
    groups.append({"n": num, "headword": members[0], "members": members,
                   "definition": disc, "page": body[si][0]})
print("Grupos:", len(groups))
nums = [g["n"] for g in groups if g["n"] is not None]
print("Ausentes:", sorted(set(range(1, max(nums)+1)) - set(nums)))
print("Sem numero:", sum(1 for g in groups if g["n"] is None))

REM = re.compile(r'^(.+?),\s*(\d+(?:\s*,\s*\d+)*)\s*$'); remissive = {}
for p, s in tail:
    m = REM.match(s)
    if m:
        w = clean(m.group(1)); pages = [int(x) for x in re.findall(r'\d+', m.group(2)) if int(x) <= 500]
        if w and pages:
            remissive.setdefault(w, [])
            for x in pages:
                if x not in remissive[w]: remissive[w].append(x)
print("Remissivo:", len(remissive))

by_page = {}
for gi, g in enumerate(groups): by_page.setdefault(g["page"], []).append(gi)
index = {}
def add(k, gid):
    lst = index.setdefault(k, [])
    if gid not in lst: lst.append(gid)
for gi, g in enumerate(groups):
    for w in g["members"]:
        k = norm(w)
        if k: add(k, gi)
members_keys = len(index)
for w, pages in remissive.items():
    k = norm(w)
    if not k: continue
    for p in pages:
        gids = by_page.get(p, [])
        if len(gids) == 1: add(k, gids[0])
        elif len(gids) > 1:
            best = [gid for gid in gids if any(norm(m).startswith(k) or k.startswith(norm(m)) for m in groups[gid]["members"])]
            if len(set(best)) == 1: add(k, best[0])
print("Chaves membros:", members_keys, " total:", len(index))

def resolve(word):
    gids = index.get(norm(word))
    return [(groups[g]["headword"], groups[g]["page"]) for g in gids] if gids else None
print("\n--- checagens ---")
for w in ["a","para","aba","estrangeiro","avaliar","ave","esperança","zumbido","belo","medo"]:
    print(f"  {w:12} ->", resolve(w))
mw = sorted({g["headword"] for g in groups if ' ' in g["headword"]})
print("\nHeadwords com espaco (%d):" % len(mw), mw[:8])
susp = sorted({g["headword"] for g in groups if len(g["headword"]) >= 18 and ' ' not in g["headword"]})
print("Headwords >=18 sem espaco:", susp)

if EMIT:
    data = {"source": {"author": "Rocha Pombo",
                       "title": "Dicionário de Sinônimos da Língua Portuguesa",
                       "edition": "2ª ed., Academia Brasileira de Letras, Rio de Janeiro, 2011",
                       "collection": "Coleção Antônio de Morais Silva, v. 10",
                       "groups": len(groups), "keys": len(index)},
            "groups": groups, "index": index}
    with open(OUT, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False)
    print("\nGRAVADO:", OUT, "(%.2f MB)" % (os.path.getsize(OUT)/1e6))
