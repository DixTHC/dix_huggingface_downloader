# Armazenamento no Colab e no Kaggle — cenários, limites e uso funcional pelos notebooks

Guia prático (atualizado) para **onde** baixar/guardar arquivos grandes (modelos GGUF,
datasets) de modo que os notebooks consigam **usá-los de fato**, com integração ao
`hf-downloader` (`HF_DOWNLOAD_DIR`).

> Regra de ouro: **disco local do runtime = rápido e temporário**; **armazenamento
> remoto (Drive/DagsHub/HF/Kaggle) = persistente e mais lento**. Baixe rápido no disco
> local e copie/envie para o destino persistente ao final.

---

## 1. Limites (realidade atual)

| Ambiente | Caminho | Tamanho | Persiste? | Observações |
|---|---|---|---|---|
| **Colab** | `/content` (disco local) | ~68 GB (GPU) a ~107 GB (CPU/TPU) — **varia** | ❌ (some ao desconectar) | Mais rápido. Não publicado formalmente. |
| **Colab** | `/content/drive/MyDrive` | cota do **Google Drive** (15 GB grátis) | ✅ | Lento, com erros de `I/O` e cota; **>~10.000 itens na raiz quebra o mount**. |
| **Colab** | DagsHub Storage (mount) | cota do plano (existe free tier) | ✅ | S3-compatível, montável; recomendado pela própria FAQ do Colab para datasets grandes. |
| **Colab** | HF Hub / GCS | praticamente ilimitado (pago/cota) | ✅ | Melhor via API (não montagem). |
| **Kaggle** | `/kaggle/input` | — | ✅ (read-only) | Datasets/models/competições anexados. **Não consome cota de escrita.** |
| **Kaggle** | `/kaggle/working` | ~20 GB | ✅ só via **Save Version** | Sessão reiniciada = pasta limpa; Save Version guarda o output. |
| **Kaggle** | `/kaggle/temp` | ~scratch (limite total do disco) | ❌ | Bom para checkpoints/temporários grandes que não precisam persistir. |
| **Kaggle** | Datasets / Models | ~20 GB por dataset (pode variar) | ✅ | Forma persistente "oficial"; outra conta pode anexar e usar. |

Sessões: Colab até **12 h** (24 h no Pro+), com idle timeout; Kaggle até **12 h** (CPU/GPU)
e **9 h** (TPU), ~30 GB RAM. No Kaggle é preciso **verificar o telefone** para GPU + internet.

---

## 2. Colab — cenários funcionais

### Cenário A — Disco local efêmero (mais rápido; trabalho de 1 sessão)

```python
# Instala e baixa no disco rapido do runtime (/content)
!git clone -q https://github.com/DixTHC/dix_huggingface_downloader.git
%cd dix_huggingface_downloader
!pip install -q -r requirements.txt

from hf_downloader import download
caminho = download("dphn/dolphin-2.9.3-mistral-nemo-12b-gguf",
                   allow_patterns="*.Q4_K_M.gguf")
print("Salvo em:", caminho)
```

Use quando não precisa sobreviver a um restart (ex.: inferência pontual).

### Cenário B — Google Drive (persistência simples)

```python
# 1) Montar o Drive
from google.colab import drive
drive.mount("/content/drive")

# 2) Baixar direto para o Drive (persistente) apontando o downloader
import os
os.environ["HF_DOWNLOAD_DIR"] = "/content/drive/MyDrive/hf_models"

from hf_downloader import download
download("dphn/dolphin-2.9.3-mistral-nemo-12b-gguf", allow_patterns="*.Q4_K_M.gguf")
```

> Recomendado em vez disso (evita lentidão/cota do Drive durante o download):
> baixe no **disco local** e copie **uma vez** no final:
>
> ```python
> import shutil, os
> os.makedirs("/content/drive/MyDrive/hf_models", exist_ok=True)
> shutil.copytree(caminho, "/content/drive/MyDrive/hf_models/" + caminho.name,
>                 dirs_exist_ok=True)
> ```
> Cuide do limite de ~10.000 itens por pasta (quebre em subpastas).

### Cenário C — DagsHub Storage (alternativa "ML-first" ao Drive)

```python
!pip install -q dagshub
import dagshub
# credenciais: defina DAGSHUB_USER_TOKEN nos Secrets do Colab
mount_path = dagshub.storage.mount("<user>/<repo>")          # ponto de montagem
# ou sincronize a pasta baixada para o bucket:
# dagshub.storage.sync("<user>/<repo>", caminho, "models/gguf")
```

Útil para datasets/modelos grandes; a própria FAQ do Colab cita o DagsHub como
alternativa mais escalável e confiável que o Drive.

### Cenário D — O próprio Hugging Face Hub como armazenamento (ótimo p/ GGUF)

Baixa rápido no disco local e **publica** num repo HF (público = espaço amplo grátis;
privado acima do free tier é cobrado):

```python
!pip install -q -U "huggingface_hub"                 # traz o hf_xet (Xet storage)
from huggingface_hub import HfApi
api = HfApi(token="hf_xxx")  # se precisar de repo privado
api.create_repo("seu-user/dolphin-gguf", repo_type="model", exist_ok=True)
api.upload_folder(repo_id="seu-user/dolphin-gguf",
                  folder_path=str(caminho), repo_type="model")
```

Depois, em qualquer máquina/notebook: `snapshot_download(..., allow_patterns=...)`.

### Cenário E — Usar um Dataset do Kaggle a partir do Colab

```python
# requer kaggle.json (API token) nos Secrets
!pip install -q kaggle
!mkdir -p ~/.kaggle && cp /content/kaggle.json ~/.kaggle/ && chmod 600 ~/.kaggle/kaggle.json
!kaggle datasets download -d <owner>/<dataset> -p /content/kdata --unzip
```

### Cenário F — Google Cloud Storage (grande escala, pago)

```python
from google.colab import auth
auth.authenticate_user()
!gcloud config set project <PROJETO>
# baixar/enviar direto do bucket
!gsutil -m cp -r gs://<bucket>/model.gguf /content/
```

Montagem via `gcsfuse` também é possível, mas para arquivos únicos a cópia é mais confiável.

---

## 3. Kaggle — cenários funcionais

### Cenário A — Ler de `/kaggle/input` (não consome cota de escrita)

Anexe um *dataset* ou *model* ao notebook (painel **Add Input**) e use o caminho read-only:

```python
import os
for root, _, files in os.walk("/kaggle/input"):
    print(root, files[:5])
```

### Cenário B — `/kaggle/working` (persistente via Save Version)

```python
# Baixar para o working (aparece no output do Save Version)
import os
os.environ["HF_DOWNLOAD_DIR"] = "/kaggle/working/models"
!pip install -q -r /kaggle/working/dix_huggingface_downloader/requirements.txt
from hf_downloader import download
download("dphn/dolphin-2.9.3-mistral-nemo-12b-gguf", allow_patterns="*.Q4_K_M.gguf")
```

Depois use **"Save Version" → Save & Run All** para persistir; o output vira fonte
de download / pode ser anexado a outro notebook como *dataset*.

### Cenário C — `/kaggle/temp` para checkpoints grandes (não persistente)

```python
ckpt_dir = "/kaggle/temp/checkpoints"   # mais espaço que o working, mas some ao fim
os.makedirs(ckpt_dir, exist_ok=True)
```

Use para pesos intermediários/pesados; no fim, copie só o essencial para
`/kaggle/working` (≤ ~20 GB).

### Cenário D — Persistir de verdade (escolha um destino)

```python
# HF Hub (recomendado p/ modelos)
# dagshub / GCS / upload manual do output do Save Version
```

---

## 4. Árvore de decisão

- Precisa **persistir** e é **modelo/dataset**? → **HF Hub** (ou DagsHub).
- É **pequeno/médio** e você quer "arrastar e soltar"? → **Google Drive** (≤ 10k itens/pasta).
- É **grande** e vai treinar várias vezes? → **DagsHub Storage** (mount) ou **GCS**.
- Está no **Kaggle** e quer reaproveitar entre notebooks? → `/kaggle/input` (dataset/model) + **Save Version**.
- É **temporário/pesado**? → disco local do Colab ou `/kaggle/temp` (não persiste).

---

## 5. Boas práticas

- Baixe **uma vez** no disco rápido e copie/envie ao armazenamento persistente no fim.
- Nunca escreva milhares de arquivos na raiz do "My Drive".
- No Kaggle, sempre mande o essencial para `/kaggle/working` antes do **Save Version**.
- Para GGUF/modelos enormes, prefira o **HF Hub** como "storage de verdade".
- Nunca comite tokens; use **Secrets** (Colab) ou variáveis de ambiente.

### Fontes
- Colab FAQ (limites, Drive, DagsHub): https://research.google.com/colaboratory/faq.html
- DagsHub × Colab (Storage Buckets): https://dagshub.com/docs/integration_guide/google_colab/
- Kaggle CLI (datasets/models/kernels): https://github.com/Kaggle/kaggle-api
- HF Hub storage limits: https://huggingface.co/docs/hub/storage-limits
