"""Ponto de entrada interativo (uso local).

Mantido intencionalmente sem argparse/flags: em notebooks, use a API
programatica ``hf_downloader.download``.
"""
from __future__ import annotations

from .console import configure_stdout
from .downloader import download
from .errors import HFDownloaderError

_PROMPT = "Repo ID do Hugging Face (ex: meta-llama/Llama-2-7b): "


def main() -> None:
    """Fluxo interativo minimo: pede o repositorio e baixa."""
    configure_stdout()

    try:
        repo_id = input(_PROMPT).strip()
    except (EOFError, OSError):
        raise SystemExit(
            "Ambiente sem entrada interativa.\n"
            "Uso programatico:\n"
            "    from hf_downloader import download\n"
            "    download('usuario/modelo')"
        )

    if not repo_id:
        raise SystemExit("Repo ID vazio. Encerrando.")

    try:
        download(repo_id)
    except KeyboardInterrupt:
        raise SystemExit("Download interrompido pelo usuario.")
    except HFDownloaderError as exc:
        raise SystemExit(f"[ERRO] {exc}")


if __name__ == "__main__":  # pragma: no cover
    main()
