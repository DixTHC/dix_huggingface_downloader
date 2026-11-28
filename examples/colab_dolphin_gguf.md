# Célula Colab — clone do repo + download do Dolphin 2.9.3 Mistral Nemo 12B (Q4_K_M GGUF)

Cole cada bloco em uma célula do Google Colab, na ordem.

## Célula 1 — clonar e instalar

```python
# 1) Clonar o repositorio e instalar dependencias
!git clone -q https://github.com/DixTHC/dix_huggingface_downloader.git
%cd dix_huggingface_downloader
!pip install -q -r requirements.txt
```

## Célula 2 — token (opcional)

```python
# 2) (Opcional) HF_TOKEN via Secrets do Colab.
#    Painel lateral > Secrets > adicione HF_TOKEN.
#    O modelo e publico: sem token tambem funciona (acesso anonimo).
import os

try:
    from google.colab import userdata
    os.environ.setdefault("HF_TOKEN", userdata.get("HF_TOKEN"))
    print("HF_TOKEN carregado dos Secrets do Colab.")
except Exception:
    print("Sem HF_TOKEN nos Secrets; seguindo com acesso anonimo (repo publico).")
```

## Célula 3 — baixar apenas o arquivo Q4_K_M

```python
# 3) Baixar APENAS o arquivo Q4_K_M (~6,96 GiB)
from hf_downloader import download

REPO_ID = "dphn/dolphin-2.9.3-mistral-nemo-12b-gguf"
ARQUIVO = "dolphin-2.9.3-mistral-nemo-12b.Q4_K_M.gguf"

caminho = download(REPO_ID, allow_patterns="*.Q4_K_M.gguf")

alvo = caminho / ARQUIVO
print("Arquivo:", alvo)
print(f"Tamanho: {alvo.stat().st_size / 1024**3:.2f} GiB")
```

## Célula 4 — verificação rápida (opcional)

```python
# 4) (Opcional) Conferir o cabecalho do GGUF
with open(alvo, "rb") as f:
    print("Magic:", f.read(4))  # esperado: b'GGUF'
```

> Destino no Colab: `/content/dphn_dolphin-2.9.3-mistral-nemo-12b-gguf/`.
> Espaco necessario: ~7 GiB livres. O repo inteiro tem ~130 GB — por isso
> baixamos apenas um arquivo com `allow_patterns`.