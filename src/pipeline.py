"""Orquestra extração, transformação, validação e carga incremental."""
import argparse
import logging
from pathlib import Path
from src.configuracao import caminhos
from src.schemas import CHAVES
from src.extracao import extrair
from src.transformacao import transformar
from src.validacao import deduplicar, validar_referencias
from src.carregamento import salvar
from src.incremental import concatenar, ler_historico

def executar(origem: Path, destino: Path, quarentena: Path | None = None, bigquery=False, modo_bigquery="sandbox"):
    origem, destino = Path(origem), Path(destino)
    quarentena = Path(quarentena) if quarentena is not None else destino.parent / "quarentena"
    tabelas, rejeitados = {}, {}
    for nome in CHAVES:
        bruto = extrair(origem, nome)
        validos, erros = transformar(bruto, nome)
        tabelas[nome], conflitos = deduplicar(validos, nome)
        rejeitados[nome] = concatenar(erros, conflitos)
        logging.info("%s: %d linhas extraídas", nome, len(bruto))
    historico = ler_historico(destino, "romaneios")
    tabelas, rejeitados = validar_referencias(tabelas, rejeitados, historico)
    salvar(tabelas, rejeitados, destino, quarentena)
    if bigquery:
        from src.bigquery import carregar_bigquery
        carga = {nome: ler_historico(destino, nome) for nome in CHAVES} if modo_bigquery == "sandbox" else tabelas
        carregar_bigquery(carga, modo=modo_bigquery)
    return tabelas

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bigquery", action="store_true", help="Carregar também no BigQuery")
    parser.add_argument("--modo-bigquery", choices=["sandbox", "merge"], default="sandbox")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    executar(*caminhos(), bigquery=args.bigquery, modo_bigquery=args.modo_bigquery)
