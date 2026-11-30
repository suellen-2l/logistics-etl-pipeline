"""Tratamento local de relatórios logísticos sintéticos."""
import logging
import unicodedata
from pathlib import Path
import pandas as pd

CHAVES = {
    "romaneios": ["filial", "nota_fiscal", "serie", "item"],
    "devolucoes": ["filial", "nota_devolucao", "serie_devolucao", "item_origem"],
    "status_notas": ["filial", "nota_fiscal", "serie"],
}
VALORES = {
    "romaneios": ["valor_unitario", "valor_faturado", "valor_pendente"],
    "devolucoes": ["valor_unitario", "valor_total"],
    "status_notas": ["valor_nf", "valor_devolucao_parcial", "valor_devolucao_total"],
}

def normalizar(nome):
    return "".join(c for c in unicodedata.normalize("NFKD", str(nome).strip().lower())
                   if not unicodedata.combining(c)).replace(" ", "_")

def ler_relatorio(caminho):
    bruto = pd.read_excel(caminho, header=None, dtype=str)
    for indice, linha in bruto.iterrows():
        if {"filial", "codigo_cliente"}.issubset(set(map(normalizar, linha))) or {"filial", "nota_fiscal", "status_nf"}.issubset(set(map(normalizar, linha))):
            dados = bruto.iloc[indice+1:].copy()
            dados.columns = [normalizar(c) for c in linha]
            return dados.dropna(how="all").reset_index(drop=True)
    raise ValueError(f"Cabeçalho não encontrado: {caminho.name}")

def executar(origem: Path, destino: Path):
    tabelas = {}
    for nome, chaves in CHAVES.items():
        arquivos = sorted(origem.glob(f"Relatorio_{nome}_*.xlsx"))
        if not arquivos:
            raise FileNotFoundError(f"Relatórios ausentes: {nome}")
        df = pd.concat([ler_relatorio(a) for a in arquivos], ignore_index=True)
        for chave in chaves:
            df[chave] = df[chave].astype("string").str.strip()
            if df[chave].isna().any() or df[chave].eq("").any():
                raise ValueError(f"Chave ausente em {nome}: {chave}")
        df = df.drop_duplicates().copy()
        if df.duplicated(chaves).any():
            raise ValueError(f"Duplicatas conflitantes em {nome}")
        for coluna in VALORES[nome]:
            df[coluna] = pd.to_numeric(df[coluna].str.replace(",", ".", regex=False), errors="raise")
            if df[coluna].isna().any() or df[coluna].lt(0).any():
                raise ValueError(f"Valor inválido: {coluna}")
        tabelas[nome] = df
    itens = tabelas["romaneios"]
    notas = set(zip(itens.filial, itens.nota_fiscal, itens.serie))
    status = tabelas["status_notas"]
    if set(zip(status.filial, status.nota_fiscal, status.serie)) != notas:
        raise ValueError("Divergência entre notas e status")
    dev = tabelas["devolucoes"]
    if not set(zip(dev.filial, dev.nota_origem, dev.serie_origem, dev.item_origem)).issubset(set(zip(itens.filial, itens.nota_fiscal, itens.serie, itens.item))):
        raise ValueError("Devolução sem item de origem")
    destino.mkdir(parents=True, exist_ok=True)
    for nome, df in tabelas.items():
        df.to_csv(destino / f"{nome}.csv", index=False)
        logging.info("%s: %d registros tratados", nome, len(df))
    return tabelas

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    raiz = Path(__file__).resolve().parents[1] / "dados"
    executar(raiz / "brutos", raiz / "tratados")
