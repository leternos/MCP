"""Backend Ad Verbum — consulta comparada de 4 dicionarios de portugues.

Reproduz o endpoint ``/api/lookup`` do app Ad Verbum e a skill ``dicionario``:
acerto exato por chave normalizada em ``combined.json`` e, na falta, sugestoes
``difflib.get_close_matches(cutoff=0.72, n=6)`` na ordem original do indice.

O indice e carregado em memoria na primeira consulta (lazy) e reusado enquanto
o servidor vive. Se ``combined.json`` nao existir, :attr:`available` e ``False``
e as consultas devolvem uma mensagem orientando onde colocar o arquivo.
"""
import difflib
import json
from pathlib import Path
from typing import Optional

from . import datasource
from .normalize import norm

OBRAS = [
    "Candido de Figueiredo — Novo Dicionario da Lingua Portuguesa (1931)",
    "Aurelio Buarque de Holanda — Dicionario Aurelio (2010)",
    "Aulete Caldas — Diccionario Contemporaneo da Lingua Portugueza",
    "Morais e Silva — Diccionario da Lingua Portugueza (1789)",
]


class AdVerbum:
    def __init__(self, path: Optional[Path] = None):
        self._path = Path(path) if path else None
        self._index = None  # dict: chave normalizada -> lista de verbetes
        self._keys = None   # lista de chaves na ordem original (desempate do app)

    def source(self) -> Optional[Path]:
        return self._path or datasource.combined_json()

    @property
    def available(self) -> bool:
        return self.source() is not None

    def _load(self):
        if self._index is not None:
            return
        path = self.source()
        if path is None:
            raise FileNotFoundError(
                "combined.json nao encontrado. Coloque-o em "
                "dicionario/data/combined.json ou defina DICT_RAG_DATA."
            )
        with open(path, encoding="utf-8") as f:
            self._index = json.load(f)
        self._keys = list(self._index.keys())

    def lookup(self, word: str) -> dict:
        word = (word or "").strip()
        if not word:
            return {"query": word, "found": False, "results": [], "suggestions": []}
        self._load()
        key = norm(word)
        results = self._index.get(key)
        if results:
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
