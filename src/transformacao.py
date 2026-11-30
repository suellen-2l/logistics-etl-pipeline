"""Conversões de tipos e padronização dos relatórios."""
import pandas as pd
from src.schemas import CHAVES, VALORES, DATAS, HORAS, QUANTIDADES, REFERENCIAS, OPCIONAIS

def converter_numero(serie):
    texto = serie.astype("string").str.strip()
    texto = texto.where(~texto.str.contains(",", na=False), texto.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(texto, errors="coerce")

def transformar(bruto, nome):
    df = bruto.copy()
    motivos = pd.Series("", index=df.index, dtype="string")
    def marcar(mascara, motivo):
        mascara = mascara.fillna(True)
        motivos.loc[mascara] += motivo + "; "
    for coluna in CHAVES[nome] + REFERENCIAS[nome]:
        df[coluna] = df[coluna].astype("string").str.strip()
        marcar(df[coluna].isna() | df[coluna].eq(""), f"campo obrigatório vazio: {coluna}")
    for coluna in VALORES[nome] + QUANTIDADES[nome]:
        df[coluna] = converter_numero(df[coluna])
        marcar(df[coluna].isna() | df[coluna].lt(0) | df[coluna].isin([float("inf"), float("-inf")]), f"número inválido: {coluna}")
    for coluna in DATAS[nome]:
        texto = df[coluna].astype("string").str.strip()
        iso = pd.to_datetime(texto, format="%Y-%m-%d", errors="coerce")
        br = pd.to_datetime(texto, format="%d/%m/%Y", errors="coerce")
        data = iso.fillna(br)
        marcar(data.isna(), f"data inválida: {coluna}")
        df[coluna] = data.dt.strftime("%Y-%m-%d")
    for coluna in HORAS[nome]:
        hora = pd.to_datetime(df[coluna], format="%H:%M:%S", errors="coerce")
        marcar(hora.isna(), f"hora inválida: {coluna}")
        df[coluna] = hora.dt.strftime("%H:%M:%S")
    for coluna in OPCIONAIS[nome]:
        if coluna not in df:
            df[coluna] = pd.NA
    if nome == "status_notas":
        marcar(~df["status_nf"].isin(["Entregue", "Pendente", "Devolução parcial", "Devolução total"]), "status desconhecido")
        marcar(df["ocupacao_percentual"].gt(100), "ocupação superior a 100%")
    if nome == "romaneios":
        marcar(df["quantidade_faturada"].gt(df["quantidade_pedida"]), "quantidade faturada superior à pedida")
    rejeitados = bruto.loc[motivos.ne("")].copy()
    rejeitados["motivo_rejeicao"] = motivos.loc[rejeitados.index].str.rstrip("; ")
    return df.loc[motivos.eq("")].copy(), rejeitados
