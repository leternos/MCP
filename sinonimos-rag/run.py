# -*- coding: utf-8 -*-
"""
Dicionario de Sinonimos - Rocha Pombo (app local).
Roda com a biblioteca padrao do Python (sem instalar nada). Mesmo funcionamento do
Ad Verbum: servidor local, o navegador abre sozinho, e da para consultar pelo celular
na mesma Wi-Fi. Busca identica ao app (norm sem acentos + sugestoes difflib 0.72).
"""
import json, os, re, sys, time, socket, platform, difflib, threading, webbrowser, subprocess, unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path

PROJECT_ROOT = Path(os.environ.get("SINONIMOS_HOME", Path(__file__).resolve().parent))
DATA_PATH = Path(os.environ.get("SINONIMOS_DATA", PROJECT_ROOT / "data")) / "sinonimos.json"
BIND_HOST = os.environ.get("SINONIMOS_HOST", "0.0.0.0")
PORT = int(os.environ.get("SINONIMOS_PORT", "8732"))
LOCAL_URL = f"http://localhost:{PORT}"
FIREWALL_RULE_NAME = "Sinonimos Local"
PUBLISHER = "Rocha Pombo — Dicionário de Sinônimos da Língua Portuguesa"

print(f"Carregando indice de sinonimos de {DATA_PATH} ...")
with open(DATA_PATH, encoding="utf-8") as f:
    BLOB = json.load(f)
GROUPS = BLOB["groups"]
INDEX = BLOB["index"]
KEYS = list(INDEX.keys())
print(f"Carregados {len(GROUPS)} verbetes / {len(INDEX)} chaves.")


def norm(word: str) -> str:
    word = re.sub(r'[.\-]', '', word.strip().lower())
    return ''.join(c for c in unicodedata.normalize('NFD', word) if unicodedata.category(c) != 'Mn')


def entry(g, key):
    members = g.get("members", [])
    return {
        "publisher": PUBLISHER,
        "headword_display": g.get("headword", members[0] if members else ""),
        "synonyms": members,
        "definition": g.get("definition", ""),
        "page": g.get("page"),
        "number": g.get("n"),
        "matched": key,
    }


def lookup(word: str):
    word = (word or "").strip()
    if not word:
        return {"query": word, "found": False, "results": [], "suggestions": []}
    key = norm(word)
    gids = INDEX.get(key)
    if gids:
        return {"query": word, "normalized": key, "found": True,
                "results": [entry(GROUPS[g], key) for g in gids]}
    sug = difflib.get_close_matches(key, KEYS, n=6, cutoff=0.72)
    return {"query": word, "normalized": key, "found": False, "results": [], "suggestions": sug}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/lookup":
            word = (parse_qs(u.query).get("word", [""])[0])
            self._send(200, json.dumps(lookup(word), ensure_ascii=False), "application/json")
        elif u.path in ("/", "/index.html"):
            self._send(200, HTML_PAGE, "text/html")
        else:
            self._send(404, "not found", "text/plain")

    def log_message(self, *a):
        pass


def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80)); return s.getsockname()[0]
    except Exception:
        return None
    finally:
        s.close()


def ensure_firewall_rule_windows(port):
    try:
        check = subprocess.run(
            ["netsh", "advfirewall", "firewall", "show", "rule", f"name={FIREWALL_RULE_NAME}"],
            capture_output=True, text=True, timeout=5)
        if check.returncode == 0 and "No rules match" not in check.stdout:
            return True
        r = subprocess.run(
            ["netsh", "advfirewall", "firewall", "add", "rule", f"name={FIREWALL_RULE_NAME}",
             "dir=in", "action=allow", "protocol=TCP", f"localport={port}"],
            capture_output=True, text=True, timeout=5)
        return r.returncode == 0
    except Exception:
        return False


def print_firewall_hint(system, port):
    if system == "Windows":
        print("Se o celular nao conseguir conectar, libere a porta no Firewall do Windows")
        print("(abra o PowerShell 'Executar como Administrador' e cole):")
        print(f'  New-NetFirewallRule -DisplayName "{FIREWALL_RULE_NAME}" -Direction Inbound '
              f'-Protocol TCP -LocalPort {port} -Action Allow -Profile Private')
    else:
        print(f"Se nao conseguir conectar, verifique o firewall do sistema para a porta {port}.")


def open_browser():
    time.sleep(1.2); webbrowser.open(LOCAL_URL)


def main():
    threading.Thread(target=open_browser, daemon=True).start()
    print(f"Neste computador: {LOCAL_URL}")
    if BIND_HOST in ("0.0.0.0", "::"):
        ip = get_lan_ip()
        if ip:
            print(f"No celular/tablet (mesma Wi-Fi): http://{ip}:{PORT}")
        if platform.system() == "Windows" and not ensure_firewall_rule_windows(PORT):
            print_firewall_hint(platform.system(), PORT)
    print("Para encerrar, feche esta janela.")
    ThreadingHTTPServer((BIND_HOST, PORT), Handler).serve_forever()


HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rocha Pombo — Dicionário de Sinônimos</title>
<style>
  body { font-family: Georgia, 'Times New Roman', serif; max-width: 760px; margin: 40px auto; padding: 0 20px; color: #222; background: #fdfcf9; }
  .brand-name { font-size: 1.1em; font-weight: bold; color: #2c3e50; letter-spacing: 0.5px; }
  .brand-tagline { font-size: 0.75em; font-weight: bold; color: #888; letter-spacing: 3px; border-bottom: 2px solid #2c3e50; padding-bottom: 10px; }
  .category-label { margin-top: 16px; font-variant: small-caps; font-weight: bold; font-size: 1.05em; letter-spacing: 1px; color: #2c3e50; }
  h1 { font-size: 1.5em; border-bottom: 2px solid #333; padding-bottom: 8px; margin-top: 4px; }
  #search-box { display: flex; gap: 8px; margin: 20px 0; }
  #word { flex: 1; min-width: 0; font-size: 1.2em; padding: 10px 12px; border: 1px solid #999; border-radius: 4px; font-family: inherit; }
  button { flex-shrink: 0; font-size: 1.1em; padding: 10px 20px; border: none; border-radius: 4px; background: #2c3e50; color: white; cursor: pointer; }
  button:hover { background: #1a252f; }
  .count { color: #888; font-size: 0.85em; margin: 4px 0 14px; }
  .entry { margin-bottom: 24px; padding: 16px 20px; border-left: 4px solid #2c3e50; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
  .publisher { font-weight: bold; color: #2c3e50; font-size: 0.9em; margin-bottom: 6px; }
  .headword { font-size: 1.3em; font-weight: bold; font-style: italic; }
  .meta { color: #888; font-size: 0.85em; margin-left: 8px; }
  .syns { margin: 8px 0 6px; line-height: 1.9; }
  .syn { display: inline-block; background: #eef1f4; border: 1px solid #d5dbe2; border-radius: 12px; padding: 1px 10px; margin: 2px 3px; font-size: 0.9em; }
  .syn.match { background: #2c3e50; color: #fff; border-color: #2c3e50; }
  .definition { margin-top: 6px; line-height: 1.55; text-align: justify; }
  .not-found { color: #a33; }
  .suggestions a { margin-right: 12px; cursor: pointer; color: #2c3e50; text-decoration: underline; }
</style>
</head>
<body>
<div class="brand">
  <div class="brand-name">ROCHA POMBO</div>
  <div class="brand-tagline">DICIONÁRIO DE SINÔNIMOS</div>
</div>
<div class="category-label">Sinonímia com Distinção de Sentido</div>
<h1>Dicionário de Sinônimos da Língua Portuguesa</h1>
<div id="search-box">
  <input id="word" type="text" placeholder="Digite uma palavra..." autofocus>
  <button onclick="doLookup()">Buscar</button>
</div>
<div id="results"></div>

<script>
function norm(s){ return s.toLowerCase().replace(/[.\-]/g,'').normalize('NFD').replace(/\p{Mn}/gu,''); }

async function doLookup() {
  const word = document.getElementById('word').value.trim();
  const rd = document.getElementById('results');
  if (!word) { rd.innerHTML = ''; return; }
  rd.innerHTML = '<p>Buscando...</p>';
  const res = await fetch('/api/lookup?word=' + encodeURIComponent(word));
  const data = await res.json();

  if (!data.found) {
    let html = `<p class="not-found">Nenhum verbete encontrado para "<b>${escapeHtml(data.query)}</b>".</p>`;
    if (data.suggestions && data.suggestions.length) {
      html += '<p class="suggestions">Você quis dizer: ' +
        data.suggestions.map(s => `<a onclick="setWordAndSearch('${escapeHtml(s)}')">${escapeHtml(s)}</a>`).join('') +
        '</p>';
    }
    rd.innerHTML = html;
    return;
  }

  const key = norm(word);
  const head = `<div class="count">${data.results.length} verbete(s) para "<b>${escapeHtml(data.query)}</b>"</div>`;
  rd.innerHTML = head + data.results.map(r => {
    const meta = [];
    if (r.number) meta.push('verbete ' + r.number);
    meta.push('p. ' + (r.page ?? '?'));
    const chips = (r.synonyms || []).map(s =>
      `<span class="syn${norm(s) === key ? ' match' : ''}">${escapeHtml(s)}</span>`).join('');
    return `
      <div class="entry">
        <div class="publisher">${escapeHtml(r.publisher)}</div>
        <div><span class="headword">${escapeHtml(r.headword_display)}</span>
          <span class="meta">(${meta.join(' · ')})</span></div>
        <div class="syns">${chips}</div>
        <div class="definition">${escapeHtml(r.definition)}</div>
      </div>`;
  }).join('');
}

function setWordAndSearch(w) { document.getElementById('word').value = w; doLookup(); }
function escapeHtml(s) { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
document.getElementById('word').addEventListener('keydown', e => { if (e.key === 'Enter') doLookup(); });
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
