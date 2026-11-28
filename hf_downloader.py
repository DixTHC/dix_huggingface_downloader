#!/usr/bin/env python3
"""
HF Downloader - Download de modelos/datasets Hugging Face
Suporta: Local, Kaggle, Google Colab
Uso: python hf_downloader.py [opções]
"""
import os
import sys
import argparse
from pathlib import Path

try:
    from dotenv import load_dotenv
    from huggingface_hub import login, snapshot_download, HfApi
except ImportError as e:
    print(f"❌ Dependência faltando: {e}")
    print("Execute: pip install -r requirements.txt")
    sys.exit(1)


def detect_environment():
    """Detecta o ambiente de execução."""
    if Path('/kaggle/working').exists():
        return Path('/kaggle/working'), 'Kaggle'
    if Path('/content').exists():
        return Path('/content'), 'Colab'
    return Path.cwd(), 'Local'


def ensure_directory(dest: Path, auto_yes: bool = False) -> bool:
    """Cria diretório após confirmação do usuário."""
    if dest.exists():
        print(f"📁 Diretório já existe: {dest}")
        return True
    if auto_yes:
        dest.mkdir(parents=True, exist_ok=True)
        print(f"✅ Diretório criado (auto): {dest}")
        return True
    resp = input(f"📁 Criar diretório '{dest}'? (s/n): ").strip().lower()
    if resp == 's':
        dest.mkdir(parents=True, exist_ok=True)
        print(f"✅ Diretório criado: {dest}")
        return True
    print("❌ Operação cancelada.")
    return False


def list_files(api, repo_id: str, repo_type: str, token: str):
    """Lista arquivos do repositório."""
    try:
        files = api.list_repo_files(repo_id, repo_type=repo_type, token=token)
        print(f"\n📋 Arquivos no repositório ({len(files)}):")
        for f in files[:20]:
            print(f"  • {f}")
        if len(files) > 20:
            print(f"  ... e mais {len(files) - 20} arquivos")
        return files
    except Exception as e:
        print(f"⚠️  Não foi possível listar arquivos: {e}")
        return []


def parse_args():
    parser = argparse.ArgumentParser(
        description="Download de modelos/datasets do Hugging Face",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python hf_downloader.py
  python hf_downloader.py --repo meta-llama/Llama-2-7b --type model
  python hf_downloader.py --repo google/gemma-2b --type model --subfolder models/gemma
  python hf_downloader.py --repo squad --type dataset -y
        """
    )
    parser.add_argument('--repo', type=str, help='Repo ID (ex: meta-llama/Llama-2-7b)')
    parser.add_argument('--type', type=str, choices=['model', 'dataset', 'space'],
                        default='model', help='Tipo do repositório')
    parser.add_argument('--subfolder', type=str, help='Subpasta para salvar')
    parser.add_argument('--revision', type=str, help='Branch/commit específico')
    parser.add_argument('--allow', type=str, nargs='+',
                        help='Padrões de arquivos permitidos (ex: *.safetensors)')
    parser.add_argument('--list', action='store_true', help='Listar arquivos e sair')
    parser.add_argument('-y', '--yes', action='store_true',
                        help='Aceitar criação de diretórios automaticamente')
    return parser.parse_args()


def main():
    args = parse_args()
    load_dotenv()
    base, env = detect_environment()
    print(f"🌐 Ambiente: {env} | Base: {base}\n")

    token = os.getenv('HF_TOKEN')
    if not token:
        print("❌ HF_TOKEN não encontrado no .env")
        print("💡 Copie .env.example para .env e adicione seu token")
        sys.exit(1)

    try:
        login(token=token)
        api = HfApi()
    except Exception as e:
        print(f"❌ Erro no login: {e}")
        sys.exit(1)

    repo_id = args.repo
    if not repo_id:
        repo_id = input("🔗 Repo ID (ex: meta-llama/Llama-2-7b): ").strip()
        if not repo_id:
            print("Repo ID vazio. Saindo.")
            sys.exit(1)

    repo_type = args.type
    if not args.repo:
        type_choice = input("📦 Tipo [1=model, 2=dataset, 3=space] (padrão=1): ").strip()
        repo_type = {'1': 'model', '2': 'dataset', '3': 'space'}.get(type_choice, 'model')

    if args.list:
        list_files(api, repo_id, repo_type, token)
        return

    subfolder = args.subfolder
    if not subfolder and not args.repo:
        subfolder = input("📂 Subpasta (vazio = nome do repo): ").strip() or None

    dest = base / (subfolder or repo_id.replace('/', '_'))

    if not ensure_directory(dest, auto_yes=args.yes):
        sys.exit(1)

    allow_patterns = args.allow

    print(f"\n⬇️  Baixando '{repo_id}' ({repo_type}) para '{dest}'...")
    try:
        snapshot_download(
            repo_id=repo_id,
            repo_type=repo_type,
            local_dir=dest,
            token=token,
            local_dir_use_symlinks=False,
            revision=args.revision,
            allow_patterns=allow_patterns,
        )
        print(f"\n🎉 Download concluído em: {dest}")
    except KeyboardInterrupt:
        print("\n⚠️  Download interrompido pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro no download: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
