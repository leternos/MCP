#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sinonimos - consulta ao Dicionario de Sinonimos da Lingua Portuguesa (Rocha Pombo, ABL).
Fonte unica; mesma arquitetura da skill `dicionario` (Ad Verbum): indice local +
norm() identico + sugestoes fuzzy difflib (cutoff 0.72, n=6) + cards HTML p/ Cowork.

Modos: texto (default), --json, --html (fragmento p/ Cowork), --html-page (arquivo).
Cache SQLite construido 1x a partir de sinonimos.json (velocidade de app).
Uso: python lookup.py [--json|--html|--html-page|--rebuild] [--data DIR] [--cache-dir DIR] PALAVRA...
"""
import os, re, sys, json, glob, time, html, sqlite3, difflib, tempfile, unicodedata
from pathlib import Path

try:                       # saida UTF-8 tambem no console Windows (Cowork/Linux ja e UTF-8)
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PUBLISHER = "Rocha Pombo — Dicionário de Sinônimos da Língua Portuguesa"


def norm(word: str) -> str:
    """Identico ao /api/lookup do Ad Verbum: minusculas, remove . e -, remove acentos."""
    word = re.sub(r'[.\-]', '', word.strip().lower())
    return ''.join(c for c in unicodedata.normalize('NFD', word)
                   if unicodedata.category(c) != 'Mn')


def find_data(data_arg=None) -> Path:
    cands = []
    def add(x):
        p = Path(x); cands.append(p if p.name == "sinonimos.json" else p / "sinonimos.json")
    if data_arg: add(data_arg)
    for env in ("SINONIMOS_DATA", "DICT_RAG_DATA"):
        if os.environ.get(env): add(os.environ[env])
    here = Path(__file__).resolve().parent
    add(here); add(here.parent / "data"); add(here / "data")
    add(Path.cwd() / "data"); add(Path.cwd())
    for p in cands:
        if p.exists(): return p
    for pat in ("/sessions/*/mnt/*/data/sinonimos.json",
                "/sessions/*/mnt/*/*/data/sinonimos.json",
                "/sessions/*/mnt/*/**/sinonimos.json"):
        hits = sorted(glob.glob(pat, recursive=True))
        if hits: return Path(hits[0])
    raise FileNotFoundError("sinonimos.json nao encontrado. Use --data DIR ou SINONIMOS_DATA.")


def _preferred_cache(data, cache_dir=None):
    d = Path(cache_dir) if cache_dir else data.parent
    return d / "sinonimos.sqlite"


def _temp_cache():
    d = Path(tempfile.gettempdir()) / "sinonimos"; d.mkdir(parents=True, exist_ok=True)
    return d / "sinonimos.sqlite"


def _src_stamp(data):
    st = data.stat(); return f"{int(st.st_mtime)}:{st.st_size}"


def _is_fresh(sq, stamp):
    if not sq.exists(): return False
    try:
        con = sqlite3.connect(sq)
        row = con.execute("SELECT v FROM meta WHERE k='src'").fetchone(); con.close()
        return bool(row and row[0] == stamp)
    except sqlite3.Error:
        return False


def _entry_from_group(g, matched_key):
    members = g.get("members", [])
    return {
        "publisher": PUBLISHER,
        "headword_display": g.get("headword", members[0] if members else ""),
        "synonyms": members,
        "definition": g.get("definition", ""),
        "page": g.get("page"),
        "number": g.get("n"),
        "matched": matched_key,
    }


def build_cache(data_path, sq, verbose=False):
    t0 = time.time()
    with open(data_path, encoding="utf-8") as f:
        blob = json.load(f)
    groups = blob["groups"]; index = blob["index"]
    sq.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(sq)
    con.execute("PRAGMA journal_mode=OFF"); con.execute("PRAGMA synchronous=OFF")
    con.execute("DROP TABLE IF EXISTS entries"); con.execute("DROP TABLE IF EXISTS meta")
    con.execute("CREATE TABLE entries(key TEXT PRIMARY KEY, ord INTEGER, payload TEXT)")
    con.execute("CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT)")
    rows = []
    for i, (k, gids) in enumerate(index.items()):
        payload = [_entry_from_group(groups[g], k) for g in gids]
        rows.append((k, i, json.dumps(payload, ensure_ascii=False)))
    con.executemany("INSERT INTO entries(key,ord,payload) VALUES(?,?,?)", rows)
    con.execute("INSERT INTO meta VALUES('src',?)", (_src_stamp(data_path),))
    con.execute("INSERT INTO meta VALUES('n',?)", (str(len(index)),))
    con.execute("INSERT INTO meta VALUES('groups',?)", (str(len(groups)),))
    con.commit(); con.close()
    if verbose:
        print(f"[cache] {len(index)} chaves / {len(groups)} verbetes -> {sq}  ({time.time()-t0:.1f}s)",
              file=sys.stderr)


def ensure_cache(data_path, preferred, verbose=False):
    stamp = _src_stamp(data_path); last = None
    for sq in (preferred, _temp_cache()):
        try:
            if _is_fresh(sq, stamp): return sq
            build_cache(data_path, sq, verbose=verbose); return sq
        except (OSError, sqlite3.Error) as e:
            last = e; continue
    raise RuntimeError(f"Nao consegui criar o cache SQLite: {last}")


class Sinonimos:
    def __init__(self, data=None, cache_dir=None, verbose=False):
        self.data = find_data(data)
        self.sq = ensure_cache(self.data, _preferred_cache(self.data, cache_dir), verbose=verbose)
        self.con = sqlite3.connect(self.sq); self._keys = None

    def keys(self):
        if self._keys is None:
            self._keys = [r[0] for r in self.con.execute("SELECT key FROM entries ORDER BY ord")]
        return self._keys

    def lookup(self, word):
        word = word.strip()
        if not word:
            return {"query": word, "found": False, "results": [], "suggestions": []}
        key = norm(word)
        row = self.con.execute("SELECT payload FROM entries WHERE key=?", (key,)).fetchone()
        if row:
            return {"query": word, "normalized": key, "found": True, "results": json.loads(row[0])}
        sug = difflib.get_close_matches(key, self.keys(), n=6, cutoff=0.72)
        return {"query": word, "normalized": key, "found": False, "results": [], "suggestions": sug}


# ---------------------------------------------------------------- texto (chat)
def render_text(data):
    q = data.get("query", "")
    if not data.get("found"):
        out = [f'X  Nenhum verbete para "{q}" (chave: {data.get("normalized","")})']
        if data.get("suggestions"):
            out.append("   Voce quis dizer: " + ", ".join(data["suggestions"]))
        return "\n".join(out)
    out = [f'>> "{q}" (chave: {data.get("normalized","")}) - {len(data["results"])} verbete(s)']
    key = data.get("normalized", "")
    for r in data["results"]:
        syns = r.get("synonyms", [])
        tags = []
        if r.get("number"): tags.append(f"verbete {r['number']}")
        tags.append(f"p. {r.get('page','?')}")
        # sinonimos marcando o termo consultado
        marked = " · ".join(("[%s]" % s) if norm(s) == key else s for s in syns)
        out += ["", "-"*68, r.get("publisher", ""),
                f'  {r.get("headword_display","")}   ({" · ".join(tags)})', "",
                "  Sinonimos: " + marked, "",
                "  " + (r.get("definition", "") or "").replace("\n", "\n  ")]
    return "\n".join(out)


# ---------------------------------------------------------------- HTML (Cowork)
CSS = """
.sinon{font-family:Georgia,'Times New Roman',serif;color:#222;max-width:820px;margin:0 auto}
.sinon .brand-name{font-size:1.05em;font-weight:bold;color:#3a5a40;letter-spacing:.5px}
.sinon .brand-tagline{font-size:.72em;font-weight:bold;color:#888;letter-spacing:3px;border-bottom:2px solid #3a5a40;padding-bottom:8px;margin-bottom:14px}
.sinon h2.q{font-size:1.25em;border-bottom:2px solid #333;padding-bottom:6px;margin:18px 0 4px}
.sinon .key{color:#888;font-size:.8em;font-weight:normal}
.sinon .entry{margin:14px 0;padding:14px 18px;border-left:4px solid #3a5a40;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.08);border-radius:2px}
.sinon .publisher{font-weight:bold;color:#3a5a40;font-size:.86em;margin-bottom:6px}
.sinon .headword{font-size:1.3em;font-weight:bold;font-style:italic}
.sinon .meta{color:#888;font-size:.82em;margin-left:8px}
.sinon .syns{margin:8px 0 4px;line-height:1.9}
.sinon .syn{display:inline-block;background:#eef2ee;border:1px solid #d5e0d5;border-radius:12px;padding:1px 10px;margin:2px 3px;font-size:.9em}
.sinon .syn.match{background:#3a5a40;color:#fff;border-color:#3a5a40}
.sinon .definition{margin-top:8px;line-height:1.6;text-align:justify}
.sinon .not-found{color:#a33}
.sinon .suggestions a{margin-right:12px;color:#3a5a40;text-decoration:underline;cursor:pointer}
"""


def _entry_html(r, key):
    e = html.escape
    tags = []
    if r.get("number"): tags.append("verbete %s" % e(str(r["number"])))
    tags.append("p. %s" % e(str(r.get("page", "?"))))
    syns = r.get("synonyms", [])
    chips = "".join(
        '<span class="syn%s">%s</span>' % (" match" if norm(s) == key else "", e(s))
        for s in syns)
    return ('<div class="entry">'
            f'<div class="publisher">{e(r.get("publisher",""))}</div>'
            f'<div><span class="headword">{e(r.get("headword_display",""))}</span>'
            f'<span class="meta">({" · ".join(tags)})</span></div>'
            f'<div class="syns">{chips}</div>'
            f'<div class="definition">{e(r.get("definition","") or "")}</div></div>')


def render_fragment(items):
    e = html.escape; blocks = []
    for data in items:
        q = data.get("query", ""); key = data.get("normalized", "")
        head = f'<h2 class="q">{e(q)} <span class="key">- chave {e(key)}</span></h2>'
        if data.get("found"):
            body = "".join(_entry_html(r, key) for r in data["results"])
        else:
            sug = data.get("suggestions") or []
            body = f'<p class="not-found">Nenhum verbete encontrado para "<b>{e(q)}</b>".</p>'
            if sug:
                body += ('<p class="suggestions">Voce quis dizer: '
                         + " ".join(f'<a>{e(s)}</a>' for s in sug) + '</p>')
        blocks.append(head + body)
    return (f'<style>{CSS}</style><div class="sinon">'
            '<div class="brand-name">ROCHA POMBO</div>'
            '<div class="brand-tagline">DICIONÁRIO DE SINÔNIMOS</div>'
            + "".join(blocks) + '</div>')


def render_page(items):
    return ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Dicionário de Sinônimos - Rocha Pombo</title></head>'
            '<body style="background:#fdfcf9;margin:0;padding:28px 16px">'
            + render_fragment(items) + '</body></html>')


def main(argv):
    mode = "text"; data_dir = cache_dir = None; words = []
    it = iter(argv)
    for a in it:
        if a in ("--json", "--html", "--html-page", "--rebuild"): mode = a.lstrip("-")
        elif a == "--data": data_dir = next(it, None)
        elif a == "--cache-dir": cache_dir = next(it, None)
        elif a in ("-h", "--help"): print(__doc__); return 0
        else: words.append(a)
    if mode == "rebuild":
        data_path = find_data(data_dir); sq = _preferred_cache(data_path, cache_dir)
        build_cache(data_path, sq, verbose=True); print("OK: cache reconstruido em %s" % sq); return 0
    if not words: print(__doc__); return 0
    sn = Sinonimos(data=data_dir, cache_dir=cache_dir, verbose=True)
    items = [sn.lookup(w) for w in words]
    if mode == "json":
        print(json.dumps(items if len(items) > 1 else items[0], ensure_ascii=False, indent=2))
    elif mode == "html":
        print(render_fragment(items))
    elif mode == "html-page":
        print(render_page(items))
    else:
        print(("\n\n" + "="*68 + "\n\n").join(render_text(d) for d in items))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
