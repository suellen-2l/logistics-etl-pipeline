-- Granularidade: mês da entrada da devolução, filial, produto e motivo.
CREATE OR REPLACE VIEW `logistics-etl-pipeline.logistica_demo.gold_devolucoes_produto` AS
SELECT DATE_TRUNC(data_entrada, MONTH) AS mes, filial, codigo_produto,
       motivo, SUM(quantidade) AS quantidade_devolvida,
       SUM(valor_total) AS valor_devolvido, COUNT(*) AS itens_devolvidos
FROM `logistics-etl-pipeline.logistica_demo.devolucoes`
GROUP BY mes, filial, codigo_produto, motivo;
