# Célula Colab — clone do repositório + uso básico do `hf-downloader`

> Cole cada bloco em uma célula do Google Colab, na ordem.
> Repositório: `https://github.com/DixTHC/dix_huggingface_downloader.git`

## Célula 1 — clonar e instalar

```python
# 1) Clonar o repositorio e instalar as dependencias
!git clone -q https://github.com/DixTHC/dix_huggingface_downloader.git
%cd dix_huggingface_downloader
!pip install -q -r requirements.txt
```

## Célula 2 — token (opcional)

```python
# 2) (Opcional) HF_TOKEN via Secrets do Colab.
#    Painel lateral > Secrets > adicione HF_TOKEN.
#    Repositorios publicos funcionam sem token (acesso anonimo).
import os

try:
    from google.colab import userdata
    token = userdata.get("HF_TOKEN")
    if token:
        os.environ["HF_TOKEN"] = token
        print("HF_TOKEN carregado dos Secrets.")
    else:
        print("HF_TOKEN vazio nos Secrets; seguindo com acesso anonimo.")
except Exception:
    print("Sem Secrets disponiveis; seguindo com acesso anonimo (repos publicos).")
```

## Célula 3 — uso básico (API programática)

```python
# 3) Uso basico: modelos, datasets e arquivo unico
from hf_downloader import download

# (a) Modelo inteiro — use um repo pequeno para testar rapido
caminho = download("hf-internal-testing/tiny-random-gpt2")
print("Modelo salvo em:", caminho)

# (b) Dataset
download("squad", repo_type="dataset")

# (c) Apenas UM arquivo do repo (filtro glob)
download(
    "dphn/dolphin-2.9.3-mistral-nemo-12b-gguf",
    allow_patterns="*.Q4_K_M.gguf",
)
```

## Célula 4 — escolher o destino (`HF_DOWNLOAD_DIR`)

```python
# 4) Redirecionar o diretorio base de download (qualquer ambiente)
import os

os.environ["HF_DOWNLOAD_DIR"] = "/content/models"   # no Colab, /content e o disco local

from hf_downloader import download
caminho = download("hf-internal-testing/tiny-random-gpt2")
print("Salvo em:", caminho)
```

## Célula 5 — tratar erros (API tipada)

```python
# 5) Falhas por categoria: TokenNotFoundError, InvalidSubpathError, DownloadError
from hf_downloader import download, HFDownloaderError

try:
    download("usuario/repo-inexistente")
except HFDownloaderError as exc:
    print("Falhou como esperado:", exc)
```

## Notas

- No Colab, sem `HF_DOWNLOAD_DIR`, o destino padrao e `/content/<repo_id_com_underscore>`.
- Repositorios **publicos** dispensam token; **privados/gated** exigem `HF_TOKEN`.
- Para nao baixar o repo inteiro (ex.: ~130 GB de GGUF), use `allow_patterns`.
- Aceleracao de download e nativa via `hf_xet` (`huggingface-hub>=0.32`).
- Receita pronta com um GGUF especifico: `examples/colab_dolphin_gguf.md`.