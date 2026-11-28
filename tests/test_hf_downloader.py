"""Testes de portabilidade e logica do pacote hf_downloader.

Nao acessam a rede nem dependem de token real: o download e o token sao
isolados com mocks/fakes.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))

from src.hf_downloader import (  # noqa: E402
    ENV_COLAB,
    ENV_KAGGLE,
    ENV_LOCAL,
    DownloadError,
    Environment,
    InvalidSubpathError,
    TokenNotFoundError,
    build_destination,
    detect_env,
    download,
    get_base_dir,
    get_token,
    safe_subdir,
)
from src.hf_downloader import auth, environments, downloader  # noqa: E402


class _FakePath(Path):
    """Path que nunca existe, forca o fallback 'local' de forma deterministica."""

    def is_dir(self) -> bool:  # type: ignore[override]
        return False


def _clear_platform_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ("COLAB_RELEASE_TAG", "KAGGLE_KERNEL_RUN_TYPE", "KAGGLE_URL_BASE"):
        monkeypatch.delenv(var, raising=False)


# --- Deteccao de ambiente -------------------------------------------------


def test_detect_env_local(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_platform_env(monkeypatch)
    monkeypatch.setattr(environments, "Path", _FakePath)
    assert detect_env() is Environment.LOCAL


def test_detect_env_kaggle(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_platform_env(monkeypatch)
    monkeypatch.setenv("KAGGLE_KERNEL_RUN_TYPE", "Interactive")
    assert detect_env() is Environment.KAGGLE


def test_detect_env_colab(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_platform_env(monkeypatch)
    monkeypatch.setenv("COLAB_RELEASE_TAG", "2026-01")
    assert detect_env() is Environment.COLAB


def test_environment_behaves_as_str() -> None:
    assert str(ENV_LOCAL) == "local"
    assert ENV_LOCAL == "local"
    assert ENV_KAGGLE == "kaggle"


# --- Diretorio base -------------------------------------------------------


def test_base_dir_override(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HF_DOWNLOAD_DIR", str(tmp_path))
    assert get_base_dir() == tmp_path


def test_base_dir_kaggle() -> None:
    assert str(get_base_dir(ENV_KAGGLE)).replace("\\", "/").endswith("kaggle/working")


def test_base_dir_colab() -> None:
    assert str(get_base_dir("colab")).replace("\\", "/").endswith("/content")


def test_base_dir_local(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HF_DOWNLOAD_DIR", raising=False)
    assert get_base_dir(ENV_LOCAL) == Path.cwd() / "downloads"


# --- Caminhos -------------------------------------------------------------


@pytest.mark.parametrize(
    "bad", ["../etc", "a/../../b", "/etc/passwd", "C:/Windows", "\\\\server\\share"]
)
def test_safe_subdir_rejects(bad: str) -> None:
    with pytest.raises(InvalidSubpathError):
        safe_subdir(bad)


def test_safe_subdir_ok() -> None:
    assert safe_subdir("models/gemma") == Path("models") / "gemma"


def test_build_destination_repo_id(tmp_path: Path) -> None:
    assert build_destination(tmp_path, "user/model") == tmp_path / "user_model"


def test_build_destination_subfolder(tmp_path: Path) -> None:
    dest = build_destination(tmp_path, "user/model", "models/gemma")
    assert dest == tmp_path / "models" / "gemma"


def test_build_destination_rejects_traversal(tmp_path: Path) -> None:
    with pytest.raises(InvalidSubpathError):
        build_destination(tmp_path, "user/model", "../escape")


# --- Token ----------------------------------------------------------------


def test_get_token_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "_load_env_file", lambda: False)
    monkeypatch.setenv("HF_TOKEN", "hf_env")
    assert get_token(ENV_LOCAL) == "hf_env"


def test_get_token_missing_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "_load_env_file", lambda: False)
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.setattr(auth, "_token_from_colab", lambda: None)
    monkeypatch.setattr(auth, "_token_from_kaggle", lambda: None)
    with pytest.raises(TokenNotFoundError):
        get_token(ENV_LOCAL)


def test_get_token_from_colab_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "_load_env_file", lambda: False)
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.setattr(auth, "_token_from_colab", lambda: "hf_colab")
    assert get_token(ENV_COLAB) == "hf_colab"


def test_get_token_from_kaggle_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth, "_load_env_file", lambda: False)
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.setattr(auth, "_token_from_kaggle", lambda: "hf_kaggle")
    assert get_token(ENV_KAGGLE) == "hf_kaggle"


# --- Download -------------------------------------------------------------


def _stub_download_deps(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(downloader, "detect_env", lambda: ENV_LOCAL)
    monkeypatch.setattr(downloader, "get_token", lambda env=None: "hf_fake")
    monkeypatch.setattr(downloader, "get_base_dir", lambda env=None: tmp_path)


def test_download_offline(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    calls: dict[str, object] = {}

    def fake_snapshot(**kwargs: object) -> str:
        calls.update(kwargs)
        return str(tmp_path)

    _stub_download_deps(monkeypatch, tmp_path)
    monkeypatch.setattr(downloader, "_snapshot_download", fake_snapshot)

    dest = download("user/model")

    assert dest == tmp_path / "user_model"
    assert calls["repo_id"] == "user/model"
    assert calls["repo_type"] == "model"
    assert calls["token"] == "hf_fake"
    assert calls["local_dir"] == dest
    assert calls["allow_patterns"] is None


def test_download_passes_allow_patterns(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    calls: dict[str, object] = {}

    def fake_snapshot(**kwargs: object) -> str:
        calls.update(kwargs)
        return str(tmp_path)

    _stub_download_deps(monkeypatch, tmp_path)
    monkeypatch.setattr(downloader, "_snapshot_download", fake_snapshot)

    download("dphn/dolphin-2.9.3-mistral-nemo-12b-gguf", allow_patterns="*.Q4_K_M.gguf")

    assert calls["allow_patterns"] == "*.Q4_K_M.gguf"


def test_download_anonymous_when_no_token(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls: dict[str, object] = {}

    def fake_snapshot(**kwargs: object) -> str:
        calls.update(kwargs)
        return str(tmp_path)

    def no_token(env: object = None) -> str:
        raise TokenNotFoundError("sem token")

    monkeypatch.setattr(downloader, "detect_env", lambda: ENV_LOCAL)
    monkeypatch.setattr(downloader, "get_token", no_token)
    monkeypatch.setattr(downloader, "get_base_dir", lambda env=None: tmp_path)
    monkeypatch.setattr(downloader, "_snapshot_download", fake_snapshot)

    download("user/model")

    assert calls["token"] is None


def test_download_wraps_errors(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def boom(**kwargs: object) -> str:
        raise RuntimeError("rede caiu")

    _stub_download_deps(monkeypatch, tmp_path)
    monkeypatch.setattr(downloader, "_snapshot_download", boom)

    with pytest.raises(DownloadError):
        download("user/model")


# --- Aceleracao de download (hf_xet, nao hf_transfer) ---------------------


def test_hf_transfer_toggle_removed() -> None:
    """A aceleracao e via hf_xet; o antigo toggle de hf_transfer foi removido."""
    assert not hasattr(downloader, "_maybe_enable_hf_transfer")


# --- Compatibilidade do ponto de entrada legado ---------------------------


def test_legacy_shim_exposes_public_api() -> None:
    import hf_downloader as shim

    assert callable(shim.download)
    assert shim.download is download
    assert callable(shim.main)
    assert shim.detect_env is detect_env
