"""HF Downloader - pacote modular para download do Hugging Face.

Portavel para Windows, Linux, Google Colab e Kaggle. A API publica abaixo e
estavel e e a mesma exposta pelo ponto de entrada legado ``hf_downloader.py``.

Uso programatico:
    from hf_downloader import download
    download("meta-llama/Llama-2-7b")
    download("squad", repo_type="dataset")
"""
from __future__ import annotations

from .auth import get_token, token_help
from .downloader import download
from .environments import (
    ENV_COLAB,
    ENV_KAGGLE,
    ENV_LOCAL,
    Environment,
    detect_env,
    get_base_dir,
)
from .errors import (
    DownloadError,
    HFDownloaderError,
    InvalidSubpathError,
    TokenNotFoundError,
)
from .paths import build_destination, safe_subdir

__version__ = "0.4.0"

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
    "__version__",
]
