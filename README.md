# 🤗 HF Downloader

Script Python compacto para download de modelos, datasets e spaces do Hugging Face com suporte automático a múltiplos ambientes: **Local**, **Kaggle** e **Google Colab**.

## ✨ Features

- 🔍 Detecção automática de ambiente (Local / Kaggle / Colab)
- 🔐 Uso seguro de tokens via `.env`
- 📁 Criação interativa de diretórios
- 🚀 Download otimizado via `huggingface_hub`
- 🎯 Suporte a modelos, datasets e spaces
- 🎛️ Modo interativo e modo CLI com argumentos
- 📋 Listagem de arquivos do repositório
- 🎯 Filtros de download (apenas arquivos específicos)

## 📦 Instalação

~~~bash
git clone https://github.com/SEU_USUARIO/hf-downloader.git
cd hf-downloader
pip install -r requirements.txt
cp .env.example .env
# Edite .env com seu token HF
~~~

## 🔑 Configuração do Token

1. Copie o arquivo de exemplo:
   ~~~bash
   cp .env.example .env
   ~~~
2. Edite `.env` e adicione seu token:
   ~~~
   HF_TOKEN=hf_seu_token_aqui
   ~~~
   > Obtenha seu token em: https://huggingface.co/settings/tokens

## 🚀 Uso

### Modo Interativo
~~~bash
python hf_downloader.py
~~~

### Modo CLI (argumentos)
~~~bash
# Download de modelo
python hf_downloader.py --repo meta-llama/Llama-2-7b --type model

# Download em subpasta específica
python hf_downloader.py --repo google/gemma-2b --subfolder models/gemma

# Download apenas de arquivos safetensors
python hf_downloader.py --repo meta-llama/Llama-2-7b --allow "*.safetensors"

# Download de dataset
python hf_downloader.py --repo squad --type dataset

# Listar arquivos sem baixar
python hf_downloader.py --repo meta-llama/Llama-2-7b --list

# Aceitar criação de diretório automaticamente
python hf_downloader.py --repo meta-llama/Llama-2-7b -y
~~~

## 🌐 Uso em Ambientes Específicos

### Google Colab
~~~python
!git clone https://github.com/SEU_USUARIO/hf-downloader.git
%cd hf-downloader
!pip install -r requirements.txt

from google.colab import userdata
import os
os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')

!python hf_downloader.py --repo meta-llama/Llama-2-7b -y
~~~

### Kaggle
~~~python
import os
from kaggle_secrets import UserSecretsClient
secrets = UserSecretsClient()
os.environ['HF_TOKEN'] = secrets.get_secret("HF_TOKEN")

!git clone https://github.com/SEU_USUARIO/hf-downloader.git
%cd hf-downloader
!pip install -r requirements.txt
!python hf_downloader.py --repo meta-llama/Llama-2-7b -y
~~~

## 📂 Locais de Download por Ambiente

| Ambiente | Diretório Base |
|----------|----------------|
| Local    | Diretório atual |
| Kaggle   | `/kaggle/working` |
| Colab    | `/content` |

## 📄 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.
