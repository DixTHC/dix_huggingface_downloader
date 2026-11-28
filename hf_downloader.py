#!/usr/bin/env python3
"""hf_downloader.py - ponto de entrada de compatibilidade.

A implementacao modular deste projeto vive em ``src/hf_downloader/``. Este
arquivo e preservado para manter o uso historico:

    python hf_downloader.py
    from hf_downloader import download

Quando o pacote estiver instalado (``pip install .``), ``import hf_downloader``
passa a resolver diretamente para o pacote em ``src/``.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Garante que o pacote em src/ seja importavel sem instalacao (clone em
# Colab/Kaggle executa a partir da raiz do repositorio).
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.hf_downloader import (  # noqa: E402
    ENV_COLAB,
    ENV_KAGGLE,
    ENV_LOCAL,
    DownloadError,
    Environment,
    HFDownloaderError,
    InvalidSubpathError,
    TokenNotFoundError,
    build_destination,
    detect_env,
    download,
    get_base_dir,
    get_token,
    safe_subdir,
    token_help,
)
from src.hf_downloader.cli import main  # noqa: E402

__all__ = [
    "Environment",
    "ENV_LOCAL",
    "ENV_COLAB",
    "ENV_KAGGLE",
    "HFDownloaderError",
    "TokenNotFoundError",
    "InvalidSubpathError",
    "DownloadError",
    "detect_env",
    "get_base_dir",
    "get_token",
    "token_help",
    "safe_subdir",
    "build_destination",
    "download",
    "main",
]

if __name__ == "__main__":
    main()
