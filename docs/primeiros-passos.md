# Relatórios sintéticos e ETL incremental

## Execução local (Git Bash no Windows)

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m scripts.gerar_dados_sinteticos --quantidade 10000 --semente 42
python -m src.pipeline
python -m pytest -v
```

Use --quantidade 100 para testar rapidamente. O gerador produz nove XLSX fictícios, três tipos de relatório por filial.

## Processamento e carga

Extração identifica cabeçalhos e preserva arquivo e linha de origem. Transformação padroniza colunas, datas ISO e brasileiras, horários e números. Validação descarta duplicatas exatas e coloca conflitos e referências inexistentes em quarentena. Colunas opcionais ausentes recebem nulo.

A carga incremental local usa as chaves compostas de cada tabela para inserir e atualizar registros. Registros ausentes no lote são preservados. O histórico local de romaneios também participa da validação referencial. A auditoria JSONL registra métricas por execução. Os CSVs de quarentena são sobrescritos a cada execução. A carga pressupõe execução sequencial e não é uma transação entre tabelas. A ordem de chegada dos lotes determina a versão dos registros; não há controle de atualização por data do evento.

Os caminhos podem ser configurados pelas variáveis ETL_ORIGEM, ETL_DESTINO e ETL_QUARENTENA. O arquivo .env.example serve de referência: não é carregado automaticamente.

## BigQuery opcional

Crie um projeto Google Cloud e um dataset exclusivo para demonstração, habilite a API BigQuery e conceda permissões de execução de jobs e edição dos dados somente nesse dataset. Consultas e armazenamento podem gerar custos.

Instale o Google Cloud CLI e autentique-se com ADC:

```bash
python -m pip install -r requirements-bigquery.txt
gcloud auth application-default login
export BQ_PROJETO="seu-projeto-gcp"
export BQ_DATASET="logistica_demo"
python -m src.pipeline --bigquery
```

Por padrão, --bigquery usa o modo sandbox: envia os snapshots locais consolidados às tabelas de destino com WRITE_TRUNCATE. Use apenas dataset exclusivo de demonstração, pois o conteúdo anterior de cada tabela é substituído. Não utiliza MERGE. Para projetos com faturamento habilitado, use --bigquery --modo-bigquery merge: carrega o lote válido em staging temporária e executa MERGE por chave. A staging é removida ao final. A carga local ocorre antes da carga remota; não há transação distribuída entre os destinos. Use apenas dados sintéticos e não publique credenciais.

A integração remota ainda precisa de validação em um projeto GCP. Pendências: indicadores SQL, CI, reconciliação financeira, controle de versões por evento e evolução de schemas.
