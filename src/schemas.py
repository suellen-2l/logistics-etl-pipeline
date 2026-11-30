"""Contratos dos relatórios e respectivas granularidades."""
CHAVES = {
    "romaneios": ["filial", "nota_fiscal", "serie", "item"],
    "devolucoes": ["filial", "nota_devolucao", "serie_devolucao", "item_origem"],
    "status_notas": ["filial", "nota_fiscal", "serie"],
}
VALORES = {
    "romaneios": ["valor_unitario", "valor_faturado", "valor_pendente"],
    "devolucoes": ["valor_unitario", "valor_total"],
    "status_notas": ["valor_nf", "valor_devolucao_parcial", "valor_devolucao_total"],
}
DATAS = {
    "romaneios": ["data_pedido", "data_saida", "data_faturamento", "data_emissao_nf"],
    "devolucoes": ["data_entrada"],
    "status_notas": ["data_inicio_viagem"],
}
HORAS = {"romaneios": ["hora_emissao_nf"], "devolucoes": [], "status_notas": ["hora_inicio_viagem"]}
QUANTIDADES = {
    "romaneios": ["quantidade_pedida", "quantidade_prevista", "quantidade_faturada", "quantidade_pendente", "saldo_estoque", "peso_kg", "peso_cubado_kg"],
    "devolucoes": ["quantidade", "peso_liquido", "peso_bruto", "peso_cubado"],
    "status_notas": ["ocupacao_percentual"],
}
REFERENCIAS = {"romaneios": [], "devolucoes": ["nota_origem", "serie_origem"], "status_notas": ["status_nf"]}
OPCIONAIS = {
    "romaneios": ["representante", "pedido_cliente", "endereco_ficticio", "cep_ficticio", "bairro"],
    "devolucoes": ["nome_fantasia", "documento_ficticio", "motivo"],
    "status_notas": ["anomalia", "tempo_entrega_minutos", "validacao_canhoto", "veiculo"],
}
def obrigatorias(nome):
    return set(CHAVES[nome] + VALORES[nome] + DATAS[nome] + HORAS[nome] + QUANTIDADES[nome] + REFERENCIAS[nome])
