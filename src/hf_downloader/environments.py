"""Deteccao de ambiente e resolucao do diretorio base de download.

Ambientes suportados: Local (Windows/Linux), Google Colab e Kaggle.
A deteccao usa variaveis de ambiente/modulos (robusta) e, apenas como fallback,
o sistema de arquivos.
"""
from __future__ import annotations

import os
import sys
from enum import Enum
from pathlib import Path


class Environment(str, Enum):
    """Ambientes de execucao suportados."""

    LOCAL = "local"
    COLAB = "colab"
    KAGGLE = "kaggle"

    def __str__(self) -> str:  # pragma: no cover - formatacao trivial
        return self.value


ENV_LOCAL = Environment.LOCAL
ENV_COLAB = Environment.COLAB
ENV_KAGGLE = Environment.KAGGLE

_COLAB_ENV_VARS = ("COLAB_RELEASE_TAG",)
_KAGGLE_ENV_VARS = ("KAGGLE_KERNEL_RUN_TYPE", "KAGGLE_URL_BASE")


def detect_env() -> Environment:
    """Detecta o ambiente de execucao atual."""
    if "google.colab" in sys.modules or any(map(os.environ.get, _COLAB_ENV_VARS)):
        return Environment.COLAB
    if any(map(os.environ.get, _KAGGLE_ENV_VARS)):
        return Environment.KAGGLE
    if Path("/content").is_dir():
        return Environment.COLAB
    if Path("/kaggle/working").is_dir():
        return Environment.KAGGLE
    return Environment.LOCAL


def get_base_dir(env: Environment | str | None = None) -> Path:
    """Diretorio base de download do ambiente.

    Pode ser sobrescrito em qualquer ambiente pela variavel HF_DOWNLOAD_DIR.
    """
    override = os.getenv("HF_DOWNLOAD_DIR")
    if override:
        return Path(override).expanduser()

    env = detect_env() if env is None else Environment(env)
    if env is Environment.COLAB:
        return Path("/content")
    if env is Environment.KAGGLE:
        return Path("/kaggle/working")
    return Path.cwd() / "downloads"
