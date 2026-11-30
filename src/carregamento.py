"""Persistência local de snapshots e registros rejeitados."""
import logging

def salvar(tabelas, rejeitados, destino, quarentena):
    destino.mkdir(parents=True, exist_ok=True)
    quarentena.mkdir(parents=True, exist_ok=True)
    for nome, df in tabelas.items():
        df.to_csv(destino / f"{nome}.csv", index=False)
        erros = rejeitados[nome]
        erros.to_csv(quarentena / f"{nome}_rejeitados.csv", index=False)
        logging.info("%s: %d válidos, %d rejeitados", nome, len(df), len(erros))
