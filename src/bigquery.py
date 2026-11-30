"""Carga opcional no BigQuery com staging temporário e MERGE por chave."""
import os
import logging
import re
import uuid
from src.schemas import CHAVES, VALORES, QUANTIDADES, DATAS, HORAS

def identificador(valor, padrao):
    if not re.fullmatch(padrao, valor or ""):
        raise ValueError("Identificador BigQuery inválido")
    return valor

def carregar_bigquery(tabelas, modo="sandbox"):
    if modo not in ("sandbox", "merge"):
        raise ValueError("Modo BigQuery inválido")
    from google.cloud import bigquery
    import pandas as pd
    projeto = identificador(os.getenv("BQ_PROJETO"), r"[a-z][a-z0-9-]{4,61}[a-z0-9]")
    dataset = identificador(os.getenv("BQ_DATASET"), r"[A-Za-z_][A-Za-z0-9_]{0,1023}")
    cliente = bigquery.Client(project=projeto)
    # Dataset deve existir e as permissões devem ser concedidas previamente.
    cliente.get_dataset(f"{projeto}.{dataset}")
    for nome, df in tabelas.items():
        if df.empty and modo == "merge":
            continue
        destino = f"{projeto}.{dataset}.{nome}"
        staging = f"{projeto}.{dataset}._stg_{nome}_{uuid.uuid4().hex}"
        dados = df.replace("", None).copy()
        esquema = []
        for c in dados.columns:
            identificador(c, r"[A-Za-z_][A-Za-z0-9_]*")
            if c in VALORES[nome]:
                from decimal import Decimal
                dados[c] = dados[c].map(lambda x: Decimal(str(x)) if pd.notna(x) and str(x) != "" else None)
                tipo = "NUMERIC"
            elif c in QUANTIDADES[nome] or c == "tempo_entrega_minutos":
                dados[c] = pd.to_numeric(dados[c], errors="raise").astype("Float64")
                tipo = "FLOAT"
            elif c in DATAS[nome]:
                dados[c] = pd.to_datetime(dados[c], errors="raise").dt.date
                tipo = "DATE"
            elif c in HORAS[nome]:
                dados[c] = pd.to_datetime(dados[c], format="%H:%M:%S", errors="raise").dt.time
                tipo = "TIME"
            else:
                dados[c] = dados[c].astype("string")
                tipo = "STRING"
            esquema.append(bigquery.SchemaField(c, tipo))
        if modo == "sandbox":
            config = bigquery.LoadJobConfig(schema=esquema, write_disposition="WRITE_TRUNCATE")
            cliente.load_table_from_dataframe(dados, destino, job_config=config).result()
            logging.info("BigQuery sandbox: %s, %d registros", destino, len(dados))
            continue
        cliente.create_table(bigquery.Table(destino, schema=esquema), exists_ok=True)
        try:
            config = bigquery.LoadJobConfig(schema=esquema, write_disposition="WRITE_TRUNCATE")
            cliente.load_table_from_dataframe(dados, staging, job_config=config).result()
            chaves = CHAVES[nome]
            cols = list(dados.columns)
            condicao = " AND ".join(f"T.`{c}` = S.`{c}`" for c in chaves)
            update = ", ".join(f"T.`{c}` = S.`{c}`" for c in cols if c not in chaves)
            diferenca = " OR ".join(f"T.`{c}` IS DISTINCT FROM S.`{c}`" for c in cols if c not in chaves and not c.startswith("_"))
            campos = ", ".join(f"`{c}`" for c in cols)
            valores = ", ".join(f"S.`{c}`" for c in cols)
            sql = f"""MERGE `{destino}` T USING `{staging}` S ON {condicao}
            WHEN MATCHED AND ({diferenca}) THEN UPDATE SET {update}
            WHEN NOT MATCHED THEN INSERT ({campos}) VALUES ({valores})"""
            cliente.query(sql).result()
        finally:
            cliente.delete_table(staging, not_found_ok=True)
