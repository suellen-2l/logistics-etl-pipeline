# Primeira versão: pipeline local

Projeto independente com dados totalmente sintéticos.

## Executar

```bash
python -m venv .venv
```

No PowerShell, ative com `.\.venv\Scripts\Activate.ps1`.

```bash
python -m pip install -r requirements.txt
python -m scripts.gerar_dados_sinteticos
python -m src.pipeline
python -m pytest -q
```

O gerador cria quatro CSVs em dados/brutos. O pipeline aceita CSV ou XLSX, priorizando CSV quando ambos existem, valida chaves e referências, remove duplicidades e grava snapshots tratados em dados/tratados.

## Próximas etapas

- Carga incremental e BigQuery.
- Indicadores SQL.
- Configuração de ambiente e automação de testes.
- Validações adicionais de domínio.
