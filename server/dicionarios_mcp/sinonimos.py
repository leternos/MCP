"""Backend Sinonimos — Dicionario de Sinonimos de Rocha Pombo (ABL).

Fonte unica, centrada em sinonimia com distincao de sentido. Mesma logica da
skill ``sinonimos``: acerto exato por chave normalizada em ``sinonimos.json``
(um termo pode pertencer a varios grupos) e, na falta, sugestoes
``difflib.get_close_matches(cutoff=0.72, n=6)``.

Estrutura do ``sinonimos.json``: ``{"source", "groups": [...], "index": {...}}``
onde ``index`` mapeia chave normalizada -> lista de indices (0-based) em
``groups``, e cada grupo tem ``n``, ``headword``, ``members`` e ``definition``.
"""
import difflib
import json
from pathlib import Path
from typing import Optional

from . import datasource
from .normalize import norm

PUBLISHER = "Rocha Pombo — Dicionario de Sinonimos da Lingua Portuguesa"


def _entry_from_group(g: dict, matched_key: str) -> dict:
    members = g.get("members", [])
    return {
        "publisher": PUBLISHER,
        "headword": g.get("headword", members[0] if members else ""),
        "synonyms": members,
        "definition": g.get("definition", ""),
        "page": g.get("page"),
        "number": g.get("n"),
        "matched": matched_key,
    }


class Sinonimos:
    def __init__(self, path: Optional[Path] = None):
        self._path = Path(path) if path else None
        self._groups = None
        self._index = None
        self._keys = None

    def source(self) -> Optional[Path]:
        return self._path or datasource.sinonimos_json()

    @property
    def available(self) -> bool:
        return self.source() is not None

    def _load(self):
        if self._index is not None:
            return
        path = self.source()
        if path is None:
            raise FileNotFoundError(
                "sinonimos.json nao encontrado. Defina SINONIMOS_DATA ou "
                "mantenha sinonimos-skill/data/sinonimos.json no repo."
            )
        with open(path, encoding="utf-8") as f:
            blob = json.load(f)
        self._groups = blob["groups"]
        self._index = blob["index"]
        self._keys = list(self._index.keys())

    def lookup(self, word: str) -> dict:
        word = (word or "").strip()
        if not word:
            return {"query": word, "found": False, "results": [], "suggestions": []}
        self._load()
        key = norm(word)
        gids = self._index.get(key)
        if gids:
            results = [_entry_from_group(self._groups[g], key) for g in gids]
            return {
                "query": word,
                "normalized": key,
                "found": True,
                "results": results,
            }
        sug = difflib.get_close_matches(key, self._keys, n=6, cutoff=0.72)
        return {
            "query": word,
            "normalized": key,
            "found": False,
            "results": [],
            "suggestions": sug,
        }
