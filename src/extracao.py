"""Identificação de cabeçalhos e rastreabilidade da origem."""
import re
import unicodedata
import pandas as pd
from src.schemas import CHAVES, obrigatorias

def normalizar(nome):
    texto = unicodedata.normalize("NFKD", str(nome).strip().lower())
    return re.sub(r"[^a-z0-9]+", "_", "".join(c for c in texto if not unicodedata.combining(c))).strip("_")

def ler_relatorio(caminho, nome):
    bruto = pd.read_excel(caminho, header=None, dtype=str)
    for indice, linha in bruto.head(100).iterrows():
        colunas = [normalizar(c) for c in linha]
        if set(CHAVES[nome]).issubset(colunas):
            dados = bruto.iloc[indice+1:].copy()
            dados.columns = colunas
            dados = dados.loc[:, [c not in ("nan", "") for c in colunas]]
            if dados.columns.duplicated().any():
                raise ValueError(f"Colunas repetidas: {caminho.name}")
            faltantes = obrigatorias(nome) - set(dados.columns)
            if faltantes:
                raise ValueError(f"{caminho.name}: colunas obrigatórias ausentes: {sorted(faltantes)}")
            dados = dados.dropna(how="all").copy()
            dados["_linha_origem"] = dados.index + 1
            dados["_arquivo_origem"] = caminho.name
            return dados.reset_index(drop=True)
    raise ValueError(f"Cabeçalho não encontrado: {caminho.name}")

def extrair(origem, nome):
    arquivos = sorted(origem.glob(f"Relatorio_{nome}_*.xlsx"))
    if not arquivos:
        raise FileNotFoundError(f"Relatórios ausentes: {nome}")
    return pd.concat([ler_relatorio(a, nome) for a in arquivos], ignore_index=True)
