import pandas as pd
from openpyxl import load_workbook
from scripts.gerar_dados_sinteticos import gerar_dados
from src.pipeline import executar

def test_pipeline_local(tmp_path):
    origem, destino = tmp_path / "brutos", tmp_path / "tratados"
    esperado = gerar_dados(origem, 100)
    tabelas = executar(origem, destino)
    for nome, linhas in esperado.items():
        assert len(tabelas[nome]) == len(linhas)
        assert (destino / f"{nome}.csv").exists()
        assert pd.read_csv(tmp_path / "quarentena" / f"{nome}_rejeitados.csv").empty
    assert len(tabelas["romaneios"]) > len(tabelas["status_notas"])

def test_quarentena(tmp_path):
    origem, destino = tmp_path / "brutos", tmp_path / "tratados"
    gerar_dados(origem, 100)
    arquivo = origem / "Relatorio_status_notas_F01.xlsx"
    wb = load_workbook(arquivo)
    ws = wb.active
    coluna = [c.value for c in ws[5]].index("Valor NF") + 1
    # A primeira linha aparece duplicada no relatório; corromper ambas as cópias.
    ws.cell(6, coluna, "inválido")
    ws.cell(ws.max_row, coluna, "inválido")
    wb.save(arquivo)
    wb.close()
    tabelas = executar(origem, destino)
    erros = pd.read_csv(tmp_path / "quarentena" / "status_notas_rejeitados.csv")
    assert len(tabelas["status_notas"]) == 99
    assert len(erros) == 2
    assert erros["motivo_rejeicao"].str.contains("valor_nf").all()
    assert erros["_arquivo_origem"].eq(arquivo.name).all()
