"""Deduplicação e integridade referencial com quarentena."""
import pandas as pd
from src.schemas import CHAVES
from src.incremental import concatenar

def rejeitar(df, mascara, motivo):
    rejeitados = df.loc[mascara].copy()
    rejeitados["motivo_rejeicao"] = motivo
    return df.loc[~mascara].copy(), rejeitados

def deduplicar(df, nome):
    campos = [c for c in df if not c.startswith("_")]
    df = df.drop_duplicates(subset=campos).copy()
    return rejeitar(df, df.duplicated(CHAVES[nome], keep=False), "chave duplicada com dados conflitantes")

def validar_referencias(tabelas, rejeitados, historico=None):
    itens = tabelas["romaneios"]
    chaves = CHAVES["romaneios"]
    referencias_itens = itens[chaves].astype("string")
    if historico is not None:
        referencias_itens = concatenar(referencias_itens, historico[chaves].astype("string"))
    notas = set(zip(referencias_itens.filial, referencias_itens.nota_fiscal, referencias_itens.serie))
    chaves_itens = set(referencias_itens.itertuples(index=False, name=None))
    for nome, colunas, referencias in [
        ("status_notas", ["filial", "nota_fiscal", "serie"], notas),
        ("devolucoes", ["filial", "nota_origem", "serie_origem", "item_origem"], chaves_itens),
    ]:
        df = tabelas[nome]
        mascara = pd.Series([tuple(linha) not in referencias for linha in df[colunas].astype("string").itertuples(index=False, name=None)], index=df.index, dtype=bool)
        tabelas[nome], erros = rejeitar(df, mascara, "referência de origem inexistente")
        rejeitados[nome] = concatenar(rejeitados[nome], erros)
    return tabelas, rejeitados
