"""Pipeline local de tratamento de dados logísticos."""
import logging
from pathlib import Path
import pandas as pd

CHAVES = {"romaneios": "id_romaneio", "notas": "id_nota",
          "status_notas": "id_nota", "devolucoes": "id_nota"}

def executar(origem: Path, destino: Path):
    tabelas = {}
    for nome, chave in CHAVES.items():
        csv = origem / f"{nome}.csv"
        caminho = csv if csv.exists() else origem / f"{nome}.xlsx"
        df = pd.read_csv(caminho, dtype={chave: "string"}) if caminho.suffix == ".csv" else pd.read_excel(caminho, dtype={chave: "string"})
        df.columns = df.columns.str.strip().str.lower()
        df[chave] = df[chave].astype("string").str.strip()
        if df[chave].isna().any() or df[chave].eq("").any():
            raise ValueError(f"Chave ausente em {nome}")
        tabelas[nome] = df.drop_duplicates(subset=[chave], keep="last")
    notas = tabelas["notas"]
    if not notas["id_romaneio"].isin(tabelas["romaneios"]["id_romaneio"]).all():
        raise ValueError("Nota sem romaneio correspondente")
    for nome in ("status_notas", "devolucoes"):
        if not tabelas[nome]["id_nota"].isin(notas["id_nota"]).all():
            raise ValueError(f"Nota inexistente em {nome}")
    for coluna in ("valor", "peso_kg"):
        notas[coluna] = pd.to_numeric(notas[coluna], errors="raise")
        if notas[coluna].isna().any() or notas[coluna].le(0).any():
            raise ValueError(f"Valor inválido em {coluna}")
    destino.mkdir(parents=True, exist_ok=True)
    for nome, df in tabelas.items():
        df.to_csv(destino / f"{nome}.csv", index=False)
        logging.info("%s: %d registros tratados", nome, len(df))
    return tabelas

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    raiz = Path(__file__).resolve().parents[1] / "dados"
    executar(raiz / "brutos", raiz / "tratados")
