"""Nucleo do download de repositorios do Hugging Face."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path

from .auth import get_token
from .console import configure_stdout
from .environments import Environment, detect_env, get_base_dir
from .errors import DownloadError, TokenNotFoundError
from .paths import build_destination


def _maybe_enable_hf_transfer() -> None:
    """Ativa o transfer acelerado apenas se hf_transfer estiver instalado."""
    if os.getenv("HF_HUB_ENABLE_HF_TRANSFER") is None and (
        importlib.util.find_spec("hf_transfer") is not None
    ):
        os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"


def _snapshot_download(**kwargs: object) -> str:
    """Importa huggingface_hub sob demanda, mantendo o pacote leve.

    Raises:
        DownloadError: se a dependencia 'huggingface-hub' nao estiver instalada.
    """
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise DownloadError(
            "Dependencia 'huggingface-hub' ausente. "
            "Execute: pip install -r requirements.txt"
        ) from exc
    return snapshot_download(**kwargs)  # type: ignore[arg-type]


def download(
    repo_id: str,
    repo_type: str = "model",
    subfolder: str | None = None,
    allow_patterns: str | list[str] | None = None,
) -> Path:
    """Baixa um repositorio do Hugging Face para o diretorio do ambiente.

    Args:
        repo_id: Identificador do repositorio (ex.: "usuario/modelo").
        repo_type: "model", "dataset", "space" ou "kernel".
        subfolder: Subpasta opcional de destino (relativa ao diretorio base).
        allow_patterns: Filtro opcional de arquivos (globs), ex.:
            "*Q4_K_M.gguf". Sem ele, o repositorio inteiro e baixado.

    Returns:
        O caminho local onde o conteudo foi salvo.

    Raises:
        InvalidSubpathError: se a subpasta for invalida.
        DownloadError: se o download falhar.
    """
    configure_stdout()
    env: Environment = detect_env()
    try:
        token: str | None = get_token(env)
    except TokenNotFoundError:
        # Repositorios publicos nao exigem token; segue anonimamente.
        token = None
        print("HF_TOKEN nao encontrado; tentando acesso anonimo (somente repos publicos).")
    base = get_base_dir(env)
    dest = build_destination(base, repo_id, subfolder)
    dest.mkdir(parents=True, exist_ok=True)
    _maybe_enable_hf_transfer()

    print(f"Ambiente detectado: {env}")
    print(f"Destino: {dest}")
    print(f"Baixando '{repo_id}' (repo_type={repo_type})...")

    try:
        _snapshot_download(
            repo_id=repo_id,
            repo_type=repo_type,
            local_dir=dest,
            token=token,
            allow_patterns=allow_patterns,
        )
    except KeyboardInterrupt:
        raise
    except DownloadError:
        raise
    except Exception as exc:
        # Downloads parciais permanecem em disco: o hub os retoma na proxima
        # execucao (idempotente), por isso nao removemos nada aqui.
        raise DownloadError(f"Falha ao baixar '{repo_id}': {exc}") from exc

    print(f"Concluido: {dest}")
    return dest
