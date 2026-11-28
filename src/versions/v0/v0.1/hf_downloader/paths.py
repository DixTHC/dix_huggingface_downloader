"""Resolucao e validacao de caminhos de destino."""
from __future__ import annotations

from pathlib import Path

from .errors import InvalidSubpathError


def safe_subdir(name: str) -> Path:
    """Valida uma subpasta relativa de destino contra path traversal.

    Usa Path.anchor (cobre raiz e drive em Windows e Linux), pois apenas
    Path.is_absolute() deixa passar "/etc" no Windows e permitiria escapar
    do diretorio base.

    Raises:
        InvalidSubpathError: se o caminho for absoluto/ancorado ou tiver "..".
    """
    path = Path(name)
    if path.anchor or path.drive or ".." in path.parts:
        raise InvalidSubpathError(f"Subpasta invalida (caminho nao permitido): {name!r}")
    return path


def build_destination(base: Path, repo_id: str, subfolder: str | None = None) -> Path:
    """Monta o caminho de destino a partir do repo_id e de uma subpasta opcional."""
    if subfolder:
        return base / safe_subdir(subfolder)
    safe_name = repo_id.replace("/", "_").replace("\\", "_").strip()
    return base / safe_name
