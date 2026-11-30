"""Gera dados fictícios reproduzíveis para uma operação logística."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

def gerar_dados(destino: Path, quantidade: int = 100, semente: int = 42):
    if quantidade < 1:
        raise ValueError("A quantidade deve ser positiva.")
    rng = random.Random(semente)
    destino.mkdir(parents=True, exist_ok=True)
    romaneios, notas, devolucoes, status = [], [], [], []
    for i in range(1, quantidade + 1):
        dia = date(2026, 1, 1) + timedelta(days=rng.randrange(90))
        romaneio = f"ROM-{(i-1)//5+1:04d}"
        nota = f"NF-{i:06d}"
        if (i-1)%5 == 0:
            romaneios.append({"id_romaneio": romaneio, "data_expedicao": dia.isoformat(),
                              "filial": rng.choice(["Unidade A", "Unidade B", "Unidade C"])})
        expedicao = romaneios[-1]["data_expedicao"]
        notas.append({"id_nota": nota, "id_romaneio": romaneio,
                      "valor": round(rng.uniform(50, 2000), 2),
                      "peso_kg": round(rng.uniform(1, 100), 2)})
        situacao = rng.choice(["entregue", "entregue", "entregue", "devolvida", "pendente"])
        status.append({"id_nota": nota, "status": situacao, "data_status": expedicao})
        if situacao == "devolvida":
            devolucoes.append({"id_nota": nota, "motivo": rng.choice(["Recusa", "Avaria", "Ausência"])})
    tabelas = {"romaneios": romaneios, "notas": notas, "status_notas": status, "devolucoes": devolucoes}
    campos = {"romaneios": ["id_romaneio","data_expedicao","filial"],
              "notas": ["id_nota","id_romaneio","valor","peso_kg"],
              "status_notas": ["id_nota","status","data_status"],
              "devolucoes": ["id_nota","motivo"]}
    for nome, linhas in tabelas.items():
        with (destino / f"{nome}.csv").open("w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos[nome])
            escritor.writeheader()
            escritor.writerows(linhas)
    return tabelas

if __name__ == "__main__":
    gerar_dados(Path(__file__).resolve().parents[1] / "dados" / "brutos")
