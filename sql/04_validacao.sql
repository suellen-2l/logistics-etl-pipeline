-- Esperado: 10.000 notas no conjunto inicial e zero divergências.
SELECT COUNT(*) AS notas,
 COUNTIF(valor_nf_status IS NULL) AS notas_sem_status,
 COUNTIF(valor_nf_status IS NOT NULL AND faturamento_bruto != valor_nf_status) AS divergencias_faturamento,
 COUNTIF(valor_nf_status IS NOT NULL AND valor_devolvido != devolucao_status) AS divergencias_devolucao,
 COUNTIF(faturamento_liquido < 0) AS valores_liquidos_negativos
FROM `logistics-etl-pipeline.logistica_demo.gold_fato_notas`;
