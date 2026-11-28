"""Hierarquia de excecoes do hf_downloader.

Centralizar as excecoes permite que consumidores tratem falhas por categoria
(token, caminho, download) sem depender de mensagens de texto.
"""
from __future__ import annotations


class HFDownloaderError(Exception):
    """Erro base do hf_downloader."""


class TokenNotFoundError(HFDownloaderError):
    """HF_TOKEN nao foi encontrado para o ambiente atual."""


class InvalidSubpathError(HFDownloaderError):
    """Subpasta de destino invalida (caminho absoluto ou com traversal)."""


class DownloadError(HFDownloaderError):
    """Falha ao baixar um repositorio do Hugging Face."""
