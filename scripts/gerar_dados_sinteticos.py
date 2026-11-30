"""Gera relatórios Excel fictícios com granularidade e formatação realistas."""
import argparse
import random
from datetime import date, timedelta
from pathlib import Path
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

CAMPOS = {
    "romaneios": ["Filial", "Romaneio", "Pedido", "Data pedido", "Código cliente",
                  "Loja", "Cliente", "Nome fantasia", "Documento fictício", "Cidade", "UF",
                  "Representante", "Pedido cliente", "Data saída", "Nota fiscal", "Série",
                  "Data faturamento", "Data emissão NF", "Hora emissão NF", "Item",
                  "Código produto", "Descrição produto", "Quantidade pedida",
                  "Quantidade prevista", "Quantidade faturada", "Quantidade pendente",
                  "Unidade", "Valor unitário", "Valor faturado", "Valor pendente",
                  "Peso kg", "Peso cubado kg", "Operação", "Saldo estoque",
                  "Endereço fictício", "CEP fictício", "Bairro"],
    "devolucoes": ["Filial", "Data entrada", "Nota devolução", "Série devolução",
                   "Código cliente", "Loja", "Nome fantasia", "Documento fictício",
                   "Código produto", "Descrição produto", "Unidade", "Peso líquido",
                   "Peso bruto", "Peso cubado", "Quantidade", "Valor unitário",
                   "Valor total", "Código motivo", "Motivo", "Nota origem", "Série origem", "Item origem"],
    "status_notas": ["Filial", "Cliente", "Bairro", "Cidade", "Nota fiscal", "Série",
                     "Status viagem", "Status NF", "Anomalia", "Viagem", "Veículo",
                     "Data início viagem", "Hora início viagem", "Valor NF",
                     "Tempo entrega minutos", "Validação canhoto", "Ocupação percentual",
                     "Valor devolução parcial", "Valor devolução total"]
}
CIDADES = [("Campinas", "SP"), ("Curitiba", "PR"), ("Belo Horizonte", "MG")]

def moeda(centavos):
    return f"{centavos / 100:.2f}".replace(".", ",")

def gravar_excel(caminho, nome, linhas, filial):
    wb = Workbook(write_only=True)
    ws = wb.create_sheet("Relatório")
    ws.append([f"RELATÓRIO DE {nome.upper()}"])
    ws.append(["Distribuidora Exemplo — DADOS SINTÉTICOS"])
    ws.append([f"Filial: {filial}"])
    ws.append(["Período: janeiro a dezembro de 2026"])
    ws.append(CAMPOS[nome])
    for i, linha in enumerate(linhas):
        ws.append([linha.get(c) for c in CAMPOS[nome]])
        if i % 1000 == 0:
            ws.append([None])
    wb.save(caminho)

def gerar_dados(destino: Path, quantidade: int = 10000, semente: int = 42):
    if quantidade < 1:
        raise ValueError("A quantidade deve ser positiva.")
    rng = random.Random(semente)
    destino.mkdir(parents=True, exist_ok=True)
    tabelas = {nome: [] for nome in CAMPOS}
    for i in range(1, quantidade + 1):
        filial = f"F{(i-1)%3+1:02d}"
        cliente = (i-1)%500+1
        cidade, uf = CIDADES[(cliente-1)%3]
        dia = date(2026, 1, 1) + timedelta(days=(i-1)*365//quantidade)
        nf = f"{i:09d}"
        viagem = f"V{(i-1)//5+1:06d}-{filial}"
        nome_cliente = f"Cliente Fictício {cliente:04d}"
        doc = f"FICTICIO-{cliente:06d}"
        situacao = rng.choices(["Entregue", "Pendente", "Devolução parcial", "Devolução total"], [87,5,5,3])[0]
        total = devolvido = 0
        for item in range(1, rng.randint(3,5)+1):
            produto = f"P{rng.randint(1,100):04d}"
            qtd = rng.randint(2,30)
            preco = rng.randint(300,20000)
            peso = round(qtd * 0.7, 2)
            total += qtd * preco
            linha = dict(zip(CAMPOS["romaneios"], [
                filial, viagem, f"{i:08d}", dia.strftime("%d/%m/%Y"), f"{cliente:06d}",
                "01", nome_cliente, nome_cliente, doc, cidade, uf, "Representante Exemplo",
                f"PC-{i:06d}", dia.isoformat(), nf, "001", dia.isoformat(),
                dia.strftime("%d/%m/%Y"), "08:30:00", item, produto, f"Produto {produto}",
                qtd, qtd, qtd, 0, "UN", moeda(preco), moeda(qtd*preco), "0,00",
                peso, round(peso*1.2,2), "Venda", 1000, "Rua Fictícia, 0", "00000-000", "Bairro Exemplo"
            ]))
            tabelas["romaneios"].append(linha)
            qdev = qtd if situacao == "Devolução total" else qtd//2 if situacao == "Devolução parcial" and item == 1 else 0
            if qdev:
                devolvido += qdev*preco
                motivo = rng.choice(["Avaria", "Recusa", "Divergência"])
                tabelas["devolucoes"].append(dict(zip(CAMPOS["devolucoes"], [
                    filial, (dia+timedelta(days=1)).isoformat(), f"D{i:08d}", "001",
                    f"{cliente:06d}", "01", nome_cliente, doc, produto, f"Produto {produto}",
                    "UN", round(qdev*.7,2), round(qdev*.8,2), round(qdev*.84,2),
                    qdev, moeda(preco), moeda(qdev*preco), "01", motivo, nf, "001", item
                ])))
        tabelas["status_notas"].append(dict(zip(CAMPOS["status_notas"], [
            filial, nome_cliente, "Bairro Exemplo", cidade, nf, "001",
            "Em andamento" if situacao == "Pendente" else "Finalizada", situacao,
            "Devolução" if devolvido else "", viagem, f"VEI-{(i-1)%50+1:03d}",
            dia.isoformat(), "09:00:00", moeda(total), rng.randint(10,90) if situacao != "Pendente" else None,
            "Validado" if situacao == "Entregue" else "Pendente", rng.randint(50,100),
            moeda(devolvido if situacao == "Devolução parcial" else 0),
            moeda(devolvido if situacao == "Devolução total" else 0)
        ])))
    for nome, linhas in tabelas.items():
        grupos = defaultdict(list)
        for linha in linhas:
            grupos[linha["Filial"]].append(linha)
        for filial in ("F01", "F02", "F03"):
            registros = grupos[filial]
            # Duplicata exata para testar reprocessamento sem perder itens legítimos.
            if registros:
                registros = registros + [registros[0].copy()]
            gravar_excel(destino / f"Relatorio_{nome}_{filial}.xlsx", nome, registros, filial)
    return tabelas

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quantidade", type=int, default=10000)
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--destino", type=Path, default=Path(__file__).resolve().parents[1]/"dados"/"brutos")
    args = parser.parse_args()
    gerar_dados(args.destino, args.quantidade, args.semente)
