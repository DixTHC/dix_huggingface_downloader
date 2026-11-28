"""Resolucao do token de acesso ao Hugging Face.

Ordem: variavel de ambiente HF_TOKEN -> arquivo .env (local) -> Secrets
nativos (Colab: userdata; Kaggle: UserSecretsClient).
O token nunca e aceito por argumento de linha de comando.
"""
from __future__ import annotations

import os

from .environments import Environment, detect_env
from .errors import TokenNotFoundError

_TOKEN_VAR = "HF_TOKEN"


def _load_env_file() -> bool:
    """Carrega .env, se python-dotenv estiver instalado. Nunca falha."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return False
    return bool(load_dotenv())


def _token_from_colab() -> str | None:
    """Le HF_TOKEN dos Secrets do Google Colab, se disponivel."""
    try:
        from google.colab import userdata
    except ImportError:
        return None
    try:
        return userdata.get(_TOKEN_VAR)
    except Exception:
        return None


def _token_from_kaggle() -> str | None:
    """Le HF_TOKEN dos Secrets do Kaggle, se disponivel."""
    try:
        from kaggle_secrets import UserSecretsClient
    except ImportError:
        return None
    try:
        return UserSecretsClient().get_secret(_TOKEN_VAR)
    except Exception:
        return None


def token_help(env: Environment) -> str:
    """Mensagem de ajuda especifica do ambiente para obter o token."""
    common = "Obtenha um token em: https://huggingface.co/settings/tokens\n"
    if env is Environment.COLAB:
        return (
            "[ERRO] HF_TOKEN nao encontrado.\n"
            "No Colab, adicione em: Painel lateral > Secrets > HF_TOKEN.\n" + common
        )
    if env is Environment.KAGGLE:
        return (
            "[ERRO] HF_TOKEN nao encontrado.\n"
            "No Kaggle, adicione em: Add-ons > Secrets > HF_TOKEN.\n" + common
        )
    return (
        "[ERRO] HF_TOKEN nao encontrado.\n"
        "Copie .env.example para .env e adicione seu token.\n" + common
    )


def get_token(env: Environment | str | None = None) -> str:
    """Resolve o token do Hugging Face para o ambiente atual.

    Raises:
        TokenNotFoundError: se nenhuma fonte fornecer o token.
    """
    env = detect_env() if env is None else Environment(env)
    _load_env_file()

    token = os.getenv(_TOKEN_VAR)
    if token:
        return token

    if env is Environment.COLAB:
        token = _token_from_colab()
    elif env is Environment.KAGGLE:
        token = _token_from_kaggle()
    if token:
        return token

    raise TokenNotFoundError(token_help(env))
