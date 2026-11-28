"""Garante que o pacote ativo e o snapshot da versao selecionada estao em sincronia.

O versionamento vive em ``src/versions``: ``ACTIVE`` aponta a versao corrente e
``src/hf_downloader`` deve ser uma copia identica do snapshot correspondente.
"""
from __future__ import annotations

from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_SRC = _ROOT / "src"
_ACTIVE_PKG = _SRC / "hf_downloader"
_VERSIONS = _SRC / "versions"
_ACTIVE_PTR = _VERSIONS / "ACTIVE"


def _relative_files(root: Path) -> list[Path]:
    """Arquivos de ``root``, ignorando cache de bytecode."""
    return sorted(
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
    )


def _selected_snapshot() -> Path:
    assert _ACTIVE_PTR.is_file(), f"Ponteiro de versao ausente: {_ACTIVE_PTR}"
    selected = _ACTIVE_PTR.read_text(encoding="utf-8").strip()
    assert selected, "ACTIVE esta vazio"
    snapshot = _VERSIONS / selected / "hf_downloader"
    assert snapshot.is_dir(), f"Snapshot da versao ativa nao encontrado: {snapshot}"
    return snapshot


def test_active_pointer_exists() -> None:
    assert _ACTIVE_PTR.is_file()


def test_active_matches_selected_version() -> None:
    snapshot = _selected_snapshot()

    active_files = _relative_files(_ACTIVE_PKG)
    snapshot_files = _relative_files(snapshot)

    assert active_files == snapshot_files, (
        "Conjunto de arquivos divergente entre o pacote ativo e o snapshot.\n"
        f"Ativo: {active_files}\nSnapshot: {snapshot_files}"
    )

    divergentes = [
        rel
        for rel in active_files
        if (_ACTIVE_PKG / rel).read_bytes() != (snapshot / rel).read_bytes()
    ]
    assert not divergentes, f"Arquivos divergentes do snapshot: {divergentes}"