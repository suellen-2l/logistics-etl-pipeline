-- Granularidade: mês de faturamento e filial; devoluções atribuídas à NF original.
CREATE OR REPLACE VIEW `logistics-etl-pipeline.logistica_demo.gold_indicadores_mensais` AS
SELECT DATE_TRUNC(data_faturamento, MONTH) AS mes, filial,
       COUNT(*) AS notas_faturadas, SUM(total_itens) AS itens_faturados,
       SUM(faturamento_bruto) AS faturamento_bruto,
       SUM(valor_devolvido) AS valor_devolvido,
       SUM(faturamento_liquido) AS faturamento_liquido,
       SUM(peso_kg) AS peso_kg,
       COUNTIF(status_nf = 'Entregue') AS notas_entregues,
       COUNTIF(status_nf = 'Pendente') AS notas_pendentes,
       COUNTIF(status_nf IS NULL) AS notas_sem_status,
       COUNTIF(valor_devolvido > 0) AS notas_com_devolucao,
       ROUND(100 * SAFE_DIVIDE(COUNTIF(status_nf = 'Entregue'), COUNT(*)), 2) AS taxa_entrega_integral_pct,
       ROUND(100 * SAFE_DIVIDE(COUNTIF(valor_devolvido > 0), COUNT(*)), 2) AS taxa_notas_devolvidas_pct,
       ROUND(100 * SAFE_DIVIDE(SUM(valor_devolvido), SUM(faturamento_bruto)), 2) AS taxa_devolucao_financeira_pct,
       AVG(IF(status_nf = 'Entregue', tempo_entrega_minutos, NULL)) AS tempo_medio_entrega_min
FROM `logistics-etl-pipeline.logistica_demo.gold_fato_notas`
GROUP BY mes, filial;
