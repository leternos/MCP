"""Servidor MCP unificado dos tres dicionarios de portugues.

Expoe, num unico servidor (stdio), as ferramentas:

- ``definicoes``      — Ad Verbum, definicoes comparadas de 4 obras
- ``sinonimos``       — Rocha Pombo, grupos de sinonimos com distincao de sentido
- ``analogico``       — Roget, grupos tematicos onde a palavra aparece
- ``grupo``           — verbete analogico completo por numero (+ antagonico)
- ``classificacao``   — arvore Classe > Divisao do dicionario analogico
- ``buscar_tudo``     — consulta as tres obras de uma vez

Execucao: ``python -m dicionarios_mcp`` (ou o entry point ``dicionarios-mcp``).
"""
from typing import Optional

from mcp.server.fastmcp import FastMCP

from . import analogico as _ana
from .adverbum import OBRAS, AdVerbum
from .analogico import Analogico, resumo_grupo
from .sinonimos import Sinonimos

mcp = FastMCP("dicionarios")

# Backends carregam os dados sob demanda (lazy) e mantem tudo em memoria.
_adverbum = AdVerbum()
_sinonimos = Sinonimos()
_analogico = Analogico()


def _indisponivel(nome: str, dica: str) -> dict:
    return {
        "available": False,
        "message": f"Fonte de dados de '{nome}' nao encontrada. {dica}",
    }


@mcp.tool()
def definicoes(palavra: str) -> dict:
    """Definicoes comparadas de uma palavra em portugues (projeto Ad Verbum).

    Consulta lado a lado ate quatro obras: Candido de Figueiredo (1931),
    Aurelio (2010), Aulete Caldas e Morais e Silva (1789). Use para saber o
    que uma palavra significa, comparar como cada obra a define ou buscar
    acepcoes historicas. Se nao houver acerto exato, devolve sugestoes fuzzy.

    Retorna: {found, normalized, results:[{publisher, headword_display,
    definition, sense, marked, page}], suggestions?}.
    Obs.: verbetes de Morais e Silva (1789) tem "s longo" no OCR — leia "f"
    como "s" onde a palavra parecer estranha.
    """
    if not _adverbum.available:
        return _indisponivel(
            "definicoes (Ad Verbum)",
            "Coloque combined.json em dicionario/data/ ou defina DICT_RAG_DATA.",
        )
    return _adverbum.lookup(palavra)


@mcp.tool()
def sinonimos(palavra: str) -> dict:
    """Sinonimos de uma palavra, com a distincao de sentido entre termos proximos.

    Fonte: Dicionario de Sinonimos da Lingua Portuguesa de Rocha Pombo (ABL).
    Use para achar o termo mais preciso para uma ideia ou entender a diferenca
    entre palavras parecidas (ex.: "diferenca entre esperanca e confianca").
    Um mesmo termo pode aparecer em varios grupos (polissemia); todos sao
    retornados. Sem acerto exato, devolve sugestoes fuzzy.

    Retorna: {found, normalized, results:[{headword, synonyms, definition,
    page, number, matched}], suggestions?}.
    """
    if not _sinonimos.available:
        return _indisponivel(
            "sinonimos (Rocha Pombo)",
            "Mantenha sinonimos-skill/data/sinonimos.json ou defina SINONIMOS_DATA.",
        )
    return _sinonimos.lookup(palavra)


@mcp.tool()
def analogico(palavra: str) -> dict:
    """Grupos tematicos (conceitos) em que uma palavra aparece — metodo Roget.

    Fonte: Dicionario Analogico da Lingua Portuguesa (F. F. dos Santos
    Azevedo). Use para explorar campos semanticos, ideias associadas e a
    palavra certa para um conceito. Retorna um RESUMO de cada grupo; para o
    verbete completo (substantivos, verbos, adjetivos, frases...), chame a
    ferramenta ``grupo`` com o numero.

    Retorna: {match, exatos:[{t, g}], sugestoes, grupos:[{numero, titulo,
    polo, antagonico, trilha, remissoes}]}.
    """
    if not _analogico.available:
        return _indisponivel(
            "analogico (Roget)",
            "Mantenha analogico/data/ ou defina ANALOGICO_DATA.",
        )
    r = _analogico.buscar_palavra(palavra)
    grupos = [resumo_grupo(g) for g in _analogico.grupos_de(palavra)]
    return {
        "query": palavra,
        "match": r["match"],
        "exatos": r["exatos"],
        "sugestoes": r["sugestoes"],
        "grupos": grupos,
    }


@mcp.tool()
def grupo(numero: str) -> dict:
    """Verbete completo do Dicionario Analogico por numero de grupo.

    Traz todas as secoes (substantivos, verbos, adjetivos, adverbios,
    interjeicoes, frases), a trilha de classificacao, remissoes e um resumo do
    grupo antagonico (a antitese do conceito), permitindo navegar tese/antitese.

    Ex.: grupo "858" (Esperanca) tem antagonico "859" (Desanimo).
    Retorna: {encontrado, grupo:{...verbete completo...}, antagonico:{resumo}}.
    """
    if not _analogico.available:
        return _indisponivel(
            "analogico (Roget)",
            "Mantenha analogico/data/ ou defina ANALOGICO_DATA.",
        )
    g = _analogico.grupo(numero)
    if not g:
        return {"encontrado": False, "numero": str(numero)}
    ant = _analogico.antagonico(numero)
    return {
        "encontrado": True,
        "grupo": g,
        "antagonico": resumo_grupo(ant) if ant else None,
    }


@mcp.tool()
def classificacao(classe: Optional[str] = None) -> dict:
    """Arvore de classificacao (Classe > Divisao) do Dicionario Analogico.

    Sem argumento: panorama de todas as Classes e suas Divisoes. Passando
    ``classe`` (ex.: "I"), detalha as subdivisoes daquela classe e os grupos
    (numero + titulo) de cada uma. Util para navegar o dicionario por conceito
    em vez de por palavra.
    """
    if not _analogico.available:
        return _indisponivel(
            "analogico (Roget)",
            "Mantenha analogico/data/ ou defina ANALOGICO_DATA.",
        )
    data = _analogico.classificacao()
    if not data:
        return {"available": False, "message": "classificacao.json ausente."}

    meta = {k: data.get(k) for k in ("obra", "autor", "metodo")}
    classes = data.get("classes", [])

    if classe:
        alvo = next((c for c in classes if str(c.get("classe")) == str(classe)), None)
        if not alvo:
            return {**meta, "erro": f"Classe '{classe}' nao encontrada."}
        return {**meta, "classe": alvo}

    panorama = [
        {
            "classe": c.get("classe"),
            "nome": c.get("nome"),
            "faixa": c.get("faixa"),
            "divisoes": [
                {"divisao": d.get("divisao"), "nome": d.get("nome")}
                for d in c.get("divisoes", [])
            ],
        }
        for c in classes
    ]
    return {**meta, "classes": panorama}


@mcp.tool()
def buscar_tudo(palavra: str) -> dict:
    """Consulta as tres obras de uma vez: definicoes + sinonimos + analogico.

    Visao unificada de uma palavra: o que ela significa (Ad Verbum), seus
    sinonimos com distincao de sentido (Rocha Pombo) e os campos conceituais a
    que pertence (analogico/Roget). Cada secao segue o formato da ferramenta
    correspondente; fontes indisponiveis vem marcadas com ``available:false``.
    """
    return {
        "query": palavra,
        "definicoes": definicoes(palavra),
        "sinonimos": sinonimos(palavra),
        "analogico": analogico(palavra),
    }


@mcp.tool()
def status() -> dict:
    """Diagnostico: quais fontes de dados estao disponiveis para o servidor."""
    return {
        "definicoes": {
            "available": _adverbum.available,
            "source": str(_adverbum.source()) if _adverbum.available else None,
            "obras": OBRAS,
        },
        "sinonimos": {
            "available": _sinonimos.available,
            "source": str(_sinonimos.source()) if _sinonimos.available else None,
        },
        "analogico": {
            "available": _analogico.available,
            "source": str(_analogico.source()) if _analogico.available else None,
        },
    }


def main() -> None:
    """Entry point: roda o servidor MCP sobre stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
