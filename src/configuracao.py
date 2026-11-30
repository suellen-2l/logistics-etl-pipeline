"""Caminhos de execução, independentes do diretório corrente."""
import os
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
def caminhos():
    return tuple(Path(os.getenv(var, str(RAIZ / "dados" / pasta))) for var, pasta in (
        ("ETL_ORIGEM", "brutos"), ("ETL_DESTINO", "tratados"), ("ETL_QUARENTENA", "quarentena")))
