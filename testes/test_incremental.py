import pandas as pd
from src.incremental import mesclar

def lote(ids, valores):
    return pd.DataFrame({"filial": ["F01"]*len(ids), "nota_fiscal": ids,
                         "serie": ["001"]*len(ids), "valor_nf": valores})

def test_incremental_idempotente():
    inicial, m = mesclar(None, lote(["0001","0002"], ["10","20"]), "status_notas")
    assert m["inseridos"] == 2
    repetido, m = mesclar(inicial, lote(["0001","0002"], ["10","20"]), "status_notas")
    assert len(repetido) == 2 and m["inalterados"] == 2
    final, m = mesclar(repetido, lote(["0002","0003"], ["25","30"]), "status_notas")
    assert m == {"inseridos":1,"atualizados":1,"inalterados":0}
    assert dict(zip(final.nota_fiscal, final.valor_nf)) == {"0001":"10","0002":"25","0003":"30"}
