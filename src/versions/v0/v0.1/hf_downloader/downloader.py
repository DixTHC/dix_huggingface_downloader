"""Nucleo do download de repositorios do Hugging Face."""
from __future__ import annotations

from pathlib import Path

from .auth import get_token
from .console import configure_stdout
from .environments import Environment, detect_env, get_base_dir
from .errors import DownloadError, TokenNotFoundError
from .paths import build_destination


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

    # A aceleracao de download e nativa via hf_xet (Xet storage), incluido
    # automaticamente pelo huggingface_hub >= 0.32.0. O antigo hf_transfer
    # esta deprecado e nao e mais utilizado.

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
