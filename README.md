# HF Downloader

Pacote Python **modular** para baixar modelos, datasets e spaces do Hugging
Face, **portavel para Windows, Linux, Google Colab e Kaggle**. Detecta o
ambiente em tempo de execucao, resolve o token pelo metodo nativo de cada
plataforma e escolhe automaticamente o diretorio de destino.

## Features

- Deteccao automatica de ambiente (Local / Colab / Kaggle)
- Token por ambiente: `.env` (local) ou Secrets nativos (Colab/Kaggle)
- Diretorio de destino automatico e sobrescrevivel por `HF_DOWNLOAD_DIR`
- Download via `huggingface_hub` (`snapshot_download`, com `local_dir`)
- Aceleracao nativa via `hf_xet` (Xet storage), incluida pelo `huggingface_hub` >= 0.32.0
- Selecao de arquivos por padrao (`allow_patterns`, ex.: um unico `.gguf`)
- Acesso anonimo a repositorios publicos (token opcional)
- Modelos, datasets e spaces
- Estrutura modular (src-layout), pronta para evolucao e testes

## Estrutura do projeto

```
hf-downloader/
├── hf_downloader.py            # ponto de entrada/compatibilidade (preservado)
├── pyproject.toml              # empacotamento + config (ruff, mypy, pytest)
├── requirements.txt
├── src/
│   ├── hf_downloader/          # PACOTE ATIVO (copia da versao em versions/ACTIVE)
│   │   ├── __init__.py         # API publica
│   │   ├── __main__.py         # python -m hf_downloader
│   │   ├── environments.py     # deteccao de ambiente + diretorio base
│   │   ├── auth.py             # resolucao do token por ambiente
│   │   ├── paths.py            # destino + sanitizacao de caminhos
│   │   ├── downloader.py       # nucleo do download
│   │   ├── console.py          # saida UTF-8 segura
│   │   ├── errors.py           # hierarquia de excecoes
│   │   └── cli.py              # entrada interativa
│   └── versions/               # snapshots versionados do codigo-fonte
│       ├── ACTIVE              # versao ativa (ex.: v0/v0.1)
│       ├── README.md           # regras de versionamento
│       └── v0/v0.1/hf_downloader/
└── tests/                      # pytest (nenhum teste acessa a rede)
```

### Versionamento do código-fonte

- O pacote **ativo** fica em `src/hf_downloader/` (importável como `src.hf_downloader`).
- Os **snapshots** ficam em `src/versions/<linha>/<versao>/hf_downloader/`.
- **`src/versions/ACTIVE`** aponta a versão corrente (ex.: `v0/v0.1`); o pacote ativo deve
  ser uma cópia idêntica dessa versão.
- **Regra de numeração:** a linha `v0` contém `v0.1` até `v0.9`; a partir daí, `v1`, `v2`,
  `v3` são linhas principais. Crie uma pasta de versão **apenas quando ela existir** (evita
  proliferação de diretórios).
- Crie a versão, sincronize `src/hf_downloader/`, atualize `ACTIVE` e rode os testes. O teste
  `tests/test_versions.py` valida a paridade ativo ↔ snapshot.

- `hf_downloader.py` e mantido como **camada de compatibilidade**: expoe a mesma
  API publica e o mesmo uso (`python hf_downloader.py`, `from hf_downloader import
  download`) delegando ao pacote em `src/`.
- Para evoluir/escalar, adicione modulos no pacote `src/hf_downloader/` e
  reexporte o que for publico em `src/hf_downloader/__init__.py`.

## Instalacao

~~~bash
git clone https://github.com/DixTHC/dix_huggingface_downloader.git
cd hf-downloader
pip install -r requirements.txt
cp .env.example .env
# Edite .env com seu token HF
~~~

Opcional — instalar como pacote (habilita `import hf_downloader` direto e o
comando `python -m hf_downloader`):

~~~bash
pip install -e ".[dev]"
~~~

## Token

Em qualquer ambiente, `HF_TOKEN` na variavel de ambiente tem prioridade. Se
nao existir, o script busca no metodo nativo da plataforma:

| Ambiente | Como fornecer o token |
|----------|-----------------------|
| Local (Windows/Linux) | `.env` (`HF_TOKEN=...`) ou variavel de ambiente |
| Google Colab | Secrets: **Painel lateral > Secrets > `HF_TOKEN`** |
| Kaggle | Secrets: **Add-ons > Secrets > `HF_TOKEN`** |

> Nunca passe o token por argumento de linha de comando e nunca o exponha no
> codigo. Obtenha um token em: https://huggingface.co/settings/tokens

## Uso

### Local - interativo

~~~bash
python hf_downloader.py
# ou, se instalado:
python -m hf_downloader
~~~

### Programatico (todos os ambientes, inclusive notebooks)

~~~python
from hf_downloader import download

download("meta-llama/Llama-2-7b")                       # modelo
download("squad", repo_type="dataset")                  # dataset
download("google/gemma-2b", subfolder="models/gemma")   # subpasta de destino

# Apenas um arquivo especifico (ex.: uma quantizacao GGUF):
download("dphn/dolphin-2.9.3-mistral-nemo-12b-gguf", allow_patterns="*.Q4_K_M.gguf")
~~~

### Tratamento de erros (API tipada)

~~~python
from hf_downloader import download, HFDownloaderError

try:
    download("meta-llama/Llama-2-7b")
except HFDownloaderError as exc:   # TokenNotFoundError, InvalidSubpathError, DownloadError
    print(exc)
~~~

## Comportamento por ambiente

| Ambiente | Deteccao | Diretorio base |
|----------|----------|----------------|
| Local (Windows/Linux) | padrao | `./downloads` (relativo ao cwd) |
| Google Colab | `COLAB_RELEASE_TAG` ou `/content` | `/content` |
| Kaggle | `KAGGLE_KERNEL_RUN_TYPE` ou `/kaggle/working` | `/kaggle/working` |

O diretorio base pode ser sobrescrito em qualquer ambiente:

~~~bash
# Linux/macOS
export HF_DOWNLOAD_DIR=/caminho/para/saida

# Windows (PowerShell)
$env:HF_DOWNLOAD_DIR = "D:\modelos"
~~~

### Google Colab

~~~python
!git clone https://github.com/DixTHC/dix_huggingface_downloader.git
%cd hf-downloader
!pip install -q -r requirements.txt

# Adicione HF_TOKEN em: Painel lateral > Secrets
from hf_downloader import download
download("meta-llama/Llama-2-7b")
~~~

### Kaggle

~~~python
!git clone https://github.com/DixTHC/dix_huggingface_downloader.git
%cd hf-downloader
!pip install -q -r requirements.txt

# Adicione HF_TOKEN em: Add-ons > Secrets
from kaggle_secrets import UserSecretsClient
import os
os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")

from hf_downloader import download
download("meta-llama/Llama-2-7b")
~~~

## Notas de portabilidade

- Caminhos usam `pathlib.Path` (funciona em Windows e Linux).
- A subpasta de destino e validada contra *path traversal* e caminhos absolutos.
- A saida forca UTF-8 para evitar `UnicodeEncodeError` no console do Windows.
- `local_dir` grava arquivos reais (sem depender de links simbolicos).
- A aceleracao de download usa o **hf_xet** (Xet storage), nativo do
  `huggingface_hub` >= 0.32.0. O antigo `hf_transfer` esta **deprecado** e nao e mais usado.

## Testes

~~~bash
pip install pytest
python -m pytest -q tests
~~~

## Exemplos prontos

- `examples/colab_basico.md` — células para clonar o repositório e usar a API (modelo, dataset, arquivo único, destino e erros).
- `examples/colab_dolphin_gguf.md` — receita para baixar apenas o GGUF `Q4_K_M` do Dolphin 2.9.3 Mistral Nemo 12B.

## Licenca

MIT License - veja [LICENSE](LICENSE) para detalhes.
