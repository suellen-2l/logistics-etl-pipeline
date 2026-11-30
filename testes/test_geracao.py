from scripts.gerar_dados_sinteticos import gerar_dados, CAMPOS
from openpyxl import load_workbook

def test_integridade(tmp_path):
    dados = gerar_dados(tmp_path, 100)
    assert len(dados["status_notas"]) == 100
    assert 300 <= len(dados["romaneios"]) <= 500
    assert len(list(tmp_path.glob("*.xlsx"))) == 9
    itens = {(r["Filial"], r["Nota fiscal"], r["Série"], r["Item"]) for r in dados["romaneios"]}
    assert all((d["Filial"], d["Nota origem"], d["Série origem"], d["Item origem"]) in itens for d in dados["devolucoes"])
    wb = load_workbook(tmp_path / "Relatorio_romaneios_F01.xlsx", read_only=True)
    assert list(next(wb.active.iter_rows(min_row=5, max_row=5, values_only=True))) == CAMPOS["romaneios"]
    wb.close()

def test_reprodutibilidade(tmp_path):
    assert gerar_dados(tmp_path / "a", 20) == gerar_dados(tmp_path / "b", 20)
