"""Autoteste + gerador de configuracao para o servidor de dicionarios MCP.

Uso:
    python -m dicionarios_mcp.selftest      (ou o comando dicionarios-mcp-check)

Mostra quais fontes de dados estao disponiveis, faz consultas de amostra e
imprime um bloco pronto de ``claude_desktop_config.json`` com os caminhos
DESTA maquina (Python, pasta do servidor e a pasta do combined.json, se achada).
Feito para ser chamado pelo launcher ``Instalar e Testar Dicionarios.bat``.
"""
import json
import os
import sys
from pathlib import Path

from .adverbum import AdVerbum
from .analogico import Analogico
from .sinonimos import Sinonimos

_LINHA = "=" * 62


def _status(nome, backend, dica=""):
    if backend.available:
        return f"  {nome:<10}: OK        {backend.source()}"
    extra = f"  ({dica})" if dica else ""
    return f"  {nome:<10}: faltando{extra}"


def main() -> int:
    sn, an, av = Sinonimos(), Analogico(), AdVerbum()

    print(_LINHA)
    print("  Dicionarios MCP - autoteste")
    print(_LINHA)
    print(_status("sinonimos", sn))
    print(_status("analogico", an))
    print(_status("definicoes", av, "defina DICT_RAG_DATA p/ o combined.json"))
    print("-" * 62)

    try:
        r = sn.lookup("esperança")
        if r.get("found"):
            e = r["results"][0]
            print(f"  sinonimos('esperanca') -> {e['headword']}: "
                  f"{', '.join(e['synonyms'][:4])}")
    except Exception as exc:  # noqa: BLE001
        print("  [sinonimos] erro:", exc)

    try:
        g = an.grupo("858")
        if g:
            print(f"  grupo 858 -> {g['titulo']} (antagonico {g.get('antagonico')})")
    except Exception as exc:  # noqa: BLE001
        print("  [analogico] erro:", exc)

    if av.available:
        try:
            r = av.lookup("casa")
            print(f"  definicoes('casa') -> {len(r.get('results', []))} obra(s)")
        except Exception as exc:  # noqa: BLE001
            print("  [definicoes] erro:", exc)

    print(_LINHA)

    server_dir = Path(__file__).resolve().parents[1]
    entry = {
        "command": sys.executable,
        "args": ["-m", "dicionarios_mcp"],
        "cwd": str(server_dir),
    }
    src = av.source()
    if src is not None:
        entry["env"] = {"DICT_RAG_DATA": str(Path(src).parent)}

    block = {"mcpServers": {"dicionarios": entry}}

    print("  Cole o bloco abaixo no seu claude_desktop_config.json")
    print("  (Windows: %APPDATA%\\Claude\\claude_desktop_config.json ;")
    print("   macOS:  ~/Library/Application Support/Claude/claude_desktop_config.json)")
    print()
    print(json.dumps(block, ensure_ascii=False, indent=2))
    print()
    if src is None:
        print("  Obs.: 'definicoes' (Ad Verbum) fica desativado ate combined.json existir.")
        print("        Coloque-o em dicionario/data/ ou defina DICT_RAG_DATA e rode de novo.")
    print("  Depois, REINICIE o Claude Desktop.")
    print(_LINHA)
    return 0


if __name__ == "__main__":
    sys.exit(main())
