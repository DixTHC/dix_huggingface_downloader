"""Configuracao compartilhada dos testes.

Garante que a raiz do repositorio esteja no `sys.path`, permitindo importar o
pacote ativo (``src.hf_downloader``) sem depender de instalacao. Centraliza o
ajuste que antes era repetido em cada arquivo de teste.

Obs.: mantemos o prefixo ``src.`` nos imports de teste porque o shim legado
``hf_downloader.py`` (raiz do repo) ocupa o nome ``hf_downloader``; usar
``src.hf_downloader`` evita ambiguidade entre o pacote e o shim.
"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
