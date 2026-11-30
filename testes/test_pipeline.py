from scripts.gerar_dados_sinteticos import gerar_dados
from src.pipeline import executar

def test_pipeline_local(tmp_path):
    origem, destino = tmp_path / "brutos", tmp_path / "tratados"
    gerar_dados(origem, 25)
    tabelas = executar(origem, destino)
    assert len(tabelas["notas"]) == 25
    assert len(tabelas["romaneios"]) == 5
    assert (destino / "notas.csv").exists()
