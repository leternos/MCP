"""Backend Analogico — Dicionario Analogico da Lingua Portuguesa (metodo Roget).

Reproduz o ``buscar.py`` da skill ``analogico``:

- indice normalizado (``norm_analogico``) termo -> grupos;
- busca por palavra: acerto exato -> prefixo -> fuzzy ``difflib`` (cutoff 0.72);
- consulta de grupo por numero, grupo antagonico e arvore de classificacao.

Carrega ``grupos.json`` (1029 grupos), ``indice.json`` (~80,9 mil termos) e
``classificacao.json`` em memoria na primeira consulta (lazy).
"""
import difflib
import json
from pathlib import Path
from typing import Optional

from . import datasource
from .normalize import norm_analogico as _norm

_ROTULOS = {
    "substantivos": "substantivos",
    "verbos": "verbos",
    "adjetivos": "adjetivos",
    "adverbios": "adverbios",
    "interjeicoes": "interjeicoes",
    "frases": "frases",
    "outros": "outros",
}


class Analogico:
    def __init__(self, data_dir: Optional[Path] = None):
        self._dir = Path(data_dir) if data_dir else None
        self._grupos = None    # dict: numero (str) -> grupo
        self._indice = None    # dict: chave normalizada -> lista de {t, g}
        self._keys = None      # lista de chaves na ordem de insercao
        self._classif = None

    def source(self) -> Optional[Path]:
        return self._dir or datasource.analogico_dir()

    @property
    def available(self) -> bool:
        return self.source() is not None

    def _load(self):
        if self._grupos is not None:
            return
        d = self.source()
        if d is None:
            raise FileNotFoundError(
                "Dados do analogico nao encontrados. Defina ANALOGICO_DATA ou "
                "mantenha analogico/data/ (grupos.json, indice.json, ...) no repo."
            )
        d = Path(d)
        with open(d / "grupos.json", encoding="utf-8") as f:
            grupos = json.load(f)
        self._grupos = {g["numero"]: g for g in grupos}
        with open(d / "indice.json", encoding="utf-8") as f:
            indice = json.load(f)
        idx: dict = {}
        for e in indice:
            idx.setdefault(_norm(e["t"]), []).append(e)
        self._indice = idx
        self._keys = list(idx.keys())
        try:
            with open(d / "classificacao.json", encoding="utf-8") as f:
                self._classif = json.load(f)
        except OSError:
            self._classif = None

    # ------------------------------------------------------------------ busca
    def buscar_palavra(self, palavra: str, n: int = 6, cutoff: float = 0.72) -> dict:
        self._load()
        q = _norm(palavra or "")
        if q and q in self._indice:
            return {"query": palavra, "match": q, "exatos": self._indice[q], "sugestoes": []}
        pref = [k for k in self._keys if k.startswith(q)][:n] if q else []
        if pref:
            ent = [x for k in pref for x in self._indice[k]]
            return {"query": palavra, "match": None, "exatos": ent[:n], "sugestoes": pref}
        sug = difflib.get_close_matches(q, self._keys, n=n, cutoff=cutoff) if q else []
        ent = [x for k in sug for x in self._indice[k]]
        return {"query": palavra, "match": None, "exatos": ent[:n], "sugestoes": sug}

    def grupos_de(self, palavra: str) -> list:
        """Grupos (objetos completos) em que a palavra aparece, via indice."""
        self._load()
        r = self.buscar_palavra(palavra)
        seen: set = set()
        out = []
        for e in r["exatos"]:
            for x in e["g"]:
                if x not in seen and x in self._grupos:
                    seen.add(x)
                    out.append(self._grupos[x])
        return out

    def grupo(self, numero) -> Optional[dict]:
        self._load()
        return self._grupos.get(str(numero))

    def antagonico(self, numero) -> Optional[dict]:
        g = self.grupo(numero)
        return self.grupo(g["antagonico"]) if g and g.get("antagonico") else None

    def classificacao(self) -> Optional[dict]:
        self._load()
        return self._classif


def trilha(g: dict) -> str:
    """Trilha Classe > Divisao > Subdivisao > Subsubdivisao do grupo."""
    partes = [g.get("classe"), g.get("divisao"), g.get("subdivisao"), g.get("subsubdivisao")]
    return " › ".join(x for x in partes if x)


def resumo_grupo(g: dict) -> dict:
    """Resumo compacto de um grupo (sem despejar as secoes inteiras)."""
    return {
        "numero": g["numero"],
        "titulo": g["titulo"],
        "polo": g.get("polo"),
        "antagonico": g.get("antagonico"),
        "trilha": trilha(g),
        "remissoes": g.get("remissoes", [])[:15],
    }
