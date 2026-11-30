from scripts.gerar_dados_sinteticos import gerar_dados

def test_integridade(tmp_path):
    dados = gerar_dados(tmp_path, 100)
    romaneios = {r["id_romaneio"] for r in dados["romaneios"]}
    notas = {n["id_nota"] for n in dados["notas"]}
    assert len(notas) == 100
    assert all(n["id_romaneio"] in romaneios for n in dados["notas"])
    assert {s["id_nota"] for s in dados["status_notas"]} == notas
    assert {d["id_nota"] for d in dados["devolucoes"]} == {
        s["id_nota"] for s in dados["status_notas"] if s["status"] == "devolvida"
    }

def test_reprodutibilidade(tmp_path):
    assert gerar_dados(tmp_path / "a") == gerar_dados(tmp_path / "b")
