"""Carga incremental local: atualização por chave, sem exclusões implícitas."""
import pandas as pd
from src.schemas import CHAVES

def concatenar(*quadros):
    ativos = [q for q in quadros if not q.empty]
    if not ativos:
        return quadros[0].iloc[:0].copy()
    colunas = list(dict.fromkeys(c for q in quadros for c in q.columns))
    # Evita inferência de tipos a partir de colunas inteiramente nulas.
    partes = [q.dropna(axis=1, how="all") for q in ativos]
    return pd.concat(partes, ignore_index=True).reindex(columns=colunas)

def ler_historico(destino, nome):
    arquivo = destino / f"{nome}.csv"
    return pd.read_csv(arquivo, dtype="string", keep_default_na=False) if arquivo.exists() else None

def mesclar(anterior, lote, nome):
    chaves = CHAVES[nome]
    novo = lote.astype("string").fillna("")
    if anterior is None:
        anterior = novo.iloc[:0].copy()
    anterior = anterior.astype("string").fillna("")
    if anterior.duplicated(chaves).any() or novo.duplicated(chaves).any():
        raise ValueError(f"Chave não única em {nome}")
    antes = anterior.set_index(chaves)
    agora = novo.set_index(chaves)
    comuns = agora.index.intersection(antes.index)
    campos = sorted(set(antes.columns).union(agora.columns) - {"_arquivo_origem", "_linha_origem"})
    a = antes.reindex(index=comuns, columns=campos).fillna("")
    b = agora.reindex(index=comuns, columns=campos).fillna("")
    alterados = int(a.ne(b).any(axis=1).sum())
    metricas = {"inseridos": len(agora)-len(comuns), "atualizados": alterados,
                "inalterados": len(comuns)-alterados}
    restantes = anterior.loc[~antes.index.isin(agora.index)]
    resultado = concatenar(restantes, novo)
    return resultado, metricas
