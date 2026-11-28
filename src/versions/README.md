# Versionamento do código-fonte (`src/versions`)

Este diretório guarda os **snapshots versionados** do pacote `hf_downloader`.
O pacote **ativo** continua em `src/hf_downloader/` (importável como `src.hf_downloader`),
evitando quebrar imports e testes.

## Estrutura

```
src/
├── hf_downloader/              # PACOTE ATIVO (cópia da versão em ACTIVE)
└── versions/
    ├── ACTIVE                  # texto: versão ativa, ex. "v0/v0.1"
    ├── README.md               # este arquivo
    ├── v0/                     # linha principal 0
    │   └── v0.1/               # snapshot da versão 0.1
    │       └── hf_downloader/  # código da versão
    ├── v1/                     # linha principal 1 (reservada)
    ├── v2/                     # linha principal 2 (reservada)
    └── v3/                     # linha principal 3 (reservada)
```

## Regras de nomenclatura

- **Linha principal (major):** `v0`, `v1`, `v2`, `v3`, ...
- **Versões da v0:** `v0.1` até `v0.9`, **dentro** de `v0/`.
- **A partir da v1:** a própria pasta é a versão (`v1/`, `v2/`, `v3/`); minors
  (ex.: `v1.1/`) só são criados **quando necessário**.
- **Evite proliferação:** crie um diretório de versão **apenas quando a versão existir**.
  Não pré-crie `v0.2`…`v0.9` vazios.

## Como funciona o "ativo"

1. `src/versions/ACTIVE` contém a versão selecionada (ex.: `v0/v0.1`).
2. `src/hf_downloader/` é uma **cópia** dessa versão (mantida em sincronia).
3. O teste `tests/test_versions.py` garante que o pacote ativo é **idêntico** ao snapshot
   selecionado (fora `__pycache__`/`.pyc`).

## Criar uma nova versão

1. Copie `src/hf_downloader/` para `src/versions/<linha>/<versao>/hf_downloader/`.
2. Aplique as mudanças na cópia ativa `src/hf_downloader/`.
3. Atualize `src/versions/ACTIVE` para a nova versão.
4. Rode os testes (`python -m pytest`); o teste de paridade valida a sincronia.

> Para **focar uma versão** em uma tarefa, leia `src/versions/ACTIVE` (ou o pedido do
> usuário) e trabalhe sobre o snapshot correspondente, promovendo-o a ativo ao final.