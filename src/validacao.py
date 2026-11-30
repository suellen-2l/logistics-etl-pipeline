"""Deduplicação e integridade referencial com quarentena."""
import pandas as pd
from src.schemas import CHAVES

def rejeitar(df, mascara, motivo):
    rejeitados = df.loc[mascara].copy()
    rejeitados["motivo_rejeicao"] = motivo
    return df.loc[~mascara].copy(), rejeitados

def deduplicar(df, nome):
    campos = [c for c in df if not c.startswith("_")]
    df = df.drop_duplicates(subset=campos).copy()
    return rejeitar(df, df.duplicated(CHAVES[nome], keep=False), "chave duplicada com dados conflitantes")

def validar_referencias(tabelas, rejeitados):
    itens = tabelas["romaneios"]
    notas = set(zip(itens.filial, itens.nota_fiscal, itens.serie))
    chaves_itens = set(zip(itens.filial, itens.nota_fiscal, itens.serie, itens.item))
    for nome, colunas, referencias in [
        ("status_notas", ["filial", "nota_fiscal", "serie"], notas),
        ("devolucoes", ["filial", "nota_origem", "serie_origem", "item_origem"], chaves_itens),
    ]:
        df = tabelas[nome]
        mascara = pd.Series([tuple(linha) not in referencias for linha in df[colunas].itertuples(index=False, name=None)], index=df.index, dtype=bool)
        tabelas[nome], erros = rejeitar(df, mascara, "referência de origem inexistente")
        rejeitados[nome] = pd.concat([rejeitados[nome], erros], ignore_index=True)
    return tabelas, rejeitados
