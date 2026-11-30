# Relatórios sintéticos e ETL local

## Executar (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.gerar_dados_sinteticos --quantidade 10000 --semente 42
python -m src.pipeline
python -m pytest -q
```

Use --quantidade 100 para uma execução rápida. São nove XLSX fictícios, três tipos de relatório por filial.

## Fluxo

Extração detecta cabeçalhos e preserva arquivo e linha de origem. Transformação padroniza colunas, datas ISO e brasileiras, horários e números. Validação remove duplicatas exatas, coloca conflitos e referências inexistentes em quarentena. Carga grava snapshots CSV em dados/tratados e dados/quarentena. Colunas opcionais ausentes são preenchidas com nulo; arquivos sem campos obrigatórios interrompem a execução para evitar perda silenciosa.

Os caminhos podem ser configurados pelas variáveis ETL_ORIGEM, ETL_DESTINO e ETL_QUARENTENA do ambiente. Não há conexão externa nesta etapa.

A quarentena contém motivo_rejeicao, _arquivo_origem e _linha_origem. Duplicatas exatas válidas são descartadas sem quarentena. A ausência de status para uma nota válida ainda não é rejeitada, pois a atualização de status pode chegar depois.

Pendências: carga incremental, BigQuery, indicadores SQL, CI e validações de reconciliação financeira.
