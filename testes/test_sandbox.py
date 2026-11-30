from scripts.gerar_dados_sinteticos import gerar_dados
from src.pipeline import executar
from src import bigquery as modulo

def test_sandbox_envia_historico_consolidado(tmp_path, monkeypatch):
    origem = tmp_path / "brutos"
    destino = tmp_path / "tratados"
    gerar_dados(origem, 100)
    executar(origem, destino)
    # Um lote menor não deve apagar as notas antigas no destino remoto.
    gerar_dados(origem, 20)
    recebido = {}
    def carga_falsa(tabelas, modo):
        recebido.update(tabelas=tabelas, modo=modo)
    monkeypatch.setattr(modulo, "carregar_bigquery", carga_falsa)
    executar(origem, destino, bigquery=True)
    assert recebido["modo"] == "sandbox"
    assert len(recebido["tabelas"]["status_notas"]) == 100
    assert recebido["tabelas"]["status_notas"]["nota_fiscal"].str.startswith("0").all()
