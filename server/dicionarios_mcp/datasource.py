"""Descoberta dos arquivos de dados dos tres dicionarios.

Os dados moram no proprio repositorio (uma unica fonte da verdade, sem
duplicacao). Este modulo resolve os caminhos a partir da raiz do repo e
permite sobrescrever cada fonte por variavel de ambiente:

- ``SINONIMOS_DATA`` -> pasta (ou arquivo) de ``sinonimos.json``
- ``ANALOGICO_DATA``  -> pasta com ``grupos.json``/``indice.json``/``classificacao.json``
- ``DICT_RAG_DATA``   -> pasta (ou arquivo) de ``combined.json`` (Ad Verbum)

O ``combined.json`` do Ad Verbum (161.946 verbetes) nao acompanha o repo por
tamanho; aponte ``DICT_RAG_DATA`` para a pasta que o contem, ou coloque-o em
``dicionario/data/combined.json``.
"""
import os
from pathlib import Path
from typing import Optional

# Este arquivo vive em <repo>/server/dicionarios_mcp/datasource.py
REPO_ROOT = Path(__file__).resolve().parents[2]


def _as_file(value: str, filename: str) -> Path:
    """Interpreta ``value`` como arquivo ou como pasta que contem ``filename``."""
    p = Path(value)
    return p if p.name == filename else p / filename


def sinonimos_json() -> Optional[Path]:
    cands = []
    env = os.environ.get("SINONIMOS_DATA")
    if env:
        cands.append(_as_file(env, "sinonimos.json"))
    cands += [
        REPO_ROOT / "sinonimos-skill" / "data" / "sinonimos.json",
        REPO_ROOT / "sinonimos-rag" / "data" / "sinonimos.json",
    ]
    return next((p for p in cands if p.exists()), None)


def analogico_dir() -> Optional[Path]:
    cands = []
    env = os.environ.get("ANALOGICO_DATA")
    if env:
        cands.append(Path(env))
    cands.append(REPO_ROOT / "analogico" / "data")
    return next((p for p in cands if (p / "grupos.json").exists()), None)


def combined_json() -> Optional[Path]:
    cands = []
    env = os.environ.get("DICT_RAG_DATA")
    if env:
        cands.append(_as_file(env, "combined.json"))
    cands += [
        REPO_ROOT / "dicionario" / "data" / "combined.json",
        REPO_ROOT / "adverbum" / "data" / "combined.json",
    ]
    return next((p for p in cands if p.exists()), None)
