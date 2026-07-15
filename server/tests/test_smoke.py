"""Testes de fumaca dos backends (usam os dados reais versionados no repo).

Rodam sem subir o servidor MCP — exercitam a mesma logica de busca das tools.
Ad Verbum e opcional: se ``combined.json`` nao estiver presente, seu teste e
pulado (a fonte grande nao acompanha o repo).

Uso:
    pytest server/tests            # com pytest
    python server/tests/test_smoke.py   # standalone (sem pytest)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dicionarios_mcp.adverbum import AdVerbum
from dicionarios_mcp.analogico import Analogico, resumo_grupo
from dicionarios_mcp.normalize import norm, norm_analogico
from dicionarios_mcp.sinonimos import Sinonimos


def test_norm_paridade():
    assert norm("A-BRA-ÇO") == "abraco"
    assert norm("adventício") == norm("ADVENTÍCIO") == "adventicio"
    assert norm_analogico("1º de Abril!") == "1o de abril"


def test_sinonimos_exato_e_fuzzy():
    sn = Sinonimos()
    assert sn.available, "sinonimos.json deveria estar no repo"
    r = sn.lookup("esperança")
    assert r["found"] and r["results"]
    assert "confiança" in r["results"][0]["synonyms"]
    # inexistente -> nunca estoura, retorna estrutura consistente
    r2 = sn.lookup("zzzqqq")
    assert r2["found"] is False and "suggestions" in r2


def test_analogico_grupos_e_antagonico():
    an = Analogico()
    assert an.available, "analogico/data deveria estar no repo"
    grupos = an.grupos_de("esperança")
    numeros = {g["numero"] for g in grupos}
    assert "858" in numeros
    g = an.grupo("858")
    assert g and g["titulo"] == "Esperança"
    ant = an.antagonico("858")
    assert ant and ant["numero"] == g["antagonico"]
    # resumo nao despeja as secoes inteiras
    res = resumo_grupo(g)
    assert set(res) == {"numero", "titulo", "polo", "antagonico", "trilha", "remissoes"}


def test_classificacao():
    an = Analogico()
    c = an.classificacao()
    assert c and c.get("classes")
    assert any(cl.get("classe") == "I" for cl in c["classes"])


def test_adverbum_opcional():
    av = AdVerbum()
    if not av.available:
        print("[skip] combined.json ausente — Ad Verbum nao testado")
        return
    r = av.lookup("casa")
    assert "found" in r


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"\n{len(fns)} testes passaram.")
