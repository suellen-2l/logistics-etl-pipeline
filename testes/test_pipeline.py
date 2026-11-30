from scripts.gerar_dados_sinteticos import gerar_dados
from src.pipeline import executar

def test_pipeline_local(tmp_path):
    origem, destino = tmp_path / "brutos", tmp_path / "tratados"
    esperado = gerar_dados(origem, 100)
    tabelas = executar(origem, destino)
    for nome, linhas in esperado.items():
        assert len(tabelas[nome]) == len(linhas)
        assert (destino / f"{nome}.csv").exists()
    assert len(tabelas["romaneios"]) > len(tabelas["status_notas"])
