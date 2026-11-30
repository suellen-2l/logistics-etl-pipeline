"""Persistência local incremental e auditoria por execução."""
import logging
import json
from datetime import datetime, timezone
from src.incremental import ler_historico, mesclar

def salvar(tabelas, rejeitados, destino, quarentena):
    destino.mkdir(parents=True, exist_ok=True)
    quarentena.mkdir(parents=True, exist_ok=True)
    auditoria = {"executado_em": datetime.now(timezone.utc).isoformat(), "tabelas": {}}
    for nome, df in tabelas.items():
        resultado, metricas = mesclar(ler_historico(destino, nome), df, nome)
        arquivo = destino / f"{nome}.csv"
        temporario = arquivo.with_suffix(".tmp")
        resultado.to_csv(temporario, index=False)
        temporario.replace(arquivo)
        erros = rejeitados[nome]
        erros.to_csv(quarentena / f"{nome}_rejeitados.csv", index=False)
        metricas.update(rejeitados=len(erros), total=len(resultado))
        auditoria["tabelas"][nome] = metricas
        logging.info("%s: %s", nome, metricas)
    with (destino / "auditoria.jsonl").open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(auditoria, ensure_ascii=False) + "\n")
    return auditoria
