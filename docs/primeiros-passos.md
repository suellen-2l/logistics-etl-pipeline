# Primeira versão: relatórios sintéticos e ETL local

## Executar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.gerar_dados_sinteticos --quantidade 10000 --semente 42
python -m src.pipeline
python -m pytest -q
```

O gerador cria nove planilhas XLSX em dados/brutos, três tipos de relatório para cada uma das três filiais fictícias. Para testar rapidamente use --quantidade 100.

Os romaneios têm granularidade de item de nota fiscal; o status tem granularidade de nota; as devoluções referenciam o item original. Os identificadores são fictícios e preservados como texto. Os relatórios incluem cabeçalhos na quinta linha, linhas vazias, valores decimais brasileiros e duplicatas exatas.

O ETL local detecta cabeçalhos, normaliza nomes, remove duplicatas exatas, rejeita duplicatas conflitantes, valida referências e grava snapshots CSV em dados/tratados.

Ainda não implementados: carga incremental, BigQuery, normalização completa de datas e colunas opcionais, indicadores SQL e CI.
