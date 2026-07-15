"""Normalizacao de chaves de busca.

Duas variantes, cada uma identica a da skill original correspondente, para
garantir paridade byte a byte com o comportamento ja validado:

- :func:`norm` — usada por Ad Verbum e por Rocha Pombo (Sinonimos).
- :func:`norm_analogico` — usada pelo Dicionario Analogico (Roget).
"""
import re
import unicodedata

_STRIP_ADVERBUM = re.compile(r"[.\-]")
_NONALNUM = re.compile(r"[^a-z0-9 ]+")
_WS = re.compile(r"\s+")


def norm(word: str) -> str:
    """Chave do Ad Verbum / Sinonimos.

    minusculas, remove ``.`` e ``-`` e descarta acentos (NFD, categoria Mn).
    Ex.: ``A-BRA-CO``, ``abraco`` e ``abraco`` caem na mesma chave ``abraco``.
    """
    word = _STRIP_ADVERBUM.sub("", word.strip().lower())
    return "".join(
        c for c in unicodedata.normalize("NFD", word)
        if unicodedata.category(c) != "Mn"
    )


def norm_analogico(s: str) -> str:
    """Chave do Dicionario Analogico.

    NFKD sem combinantes, minusculas, mantem apenas ``[a-z0-9 ]`` e colapsa
    espacos. Mais agressiva que :func:`norm` (remove toda pontuacao interna).
    """
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = _NONALNUM.sub("", s)
    return _WS.sub(" ", s).strip()
