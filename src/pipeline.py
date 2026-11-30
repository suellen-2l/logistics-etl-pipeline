"""Orquestra a extração, transformação, validação e carga local."""
import logging
from pathlib import Path
import pandas as pd
from src.configuracao import caminhos
from src.schemas import CHAVES
from src.extracao import extrair
from src.transformacao import transformar
from src.validacao import deduplicar, validar_referencias
from src.carregamento import salvar

def executar(origem: Path, destino: Path, quarentena: Path | None = None):
    origem, destino = Path(origem), Path(destino)
    quarentena = Path(quarentena) if quarentena is not None else destino.parent / "quarentena"
    tabelas, rejeitados = {}, {}
    for nome in CHAVES:
        bruto = extrair(origem, nome)
        validos, erros = transformar(bruto, nome)
        tabelas[nome], conflitos = deduplicar(validos, nome)
        rejeitados[nome] = pd.concat([erros, conflitos], ignore_index=True)
        logging.info("%s: %d linhas extraídas", nome, len(bruto))
    tabelas, rejeitados = validar_referencias(tabelas, rejeitados)
    salvar(tabelas, rejeitados, destino, quarentena)
    return tabelas

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    executar(*caminhos())
