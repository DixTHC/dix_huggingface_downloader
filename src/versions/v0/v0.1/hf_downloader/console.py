"""Utilitarios de console.

O console do Windows usa, por padrao, uma codificacao (cp1252) que quebra ao
imprimir caracteres fora dela. Forcamos UTF-8 com substituicao para nunca
levantar UnicodeEncodeError.
"""
from __future__ import annotations

import sys


def configure_stdout() -> None:
    """Reconfigura stdout/stderr para UTF-8 quando a API estiver disponivel."""
    for stream in (sys.stdout, sys.stderr):
        if stream is None:
            continue
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass
