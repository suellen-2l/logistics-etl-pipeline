-- Granularidade: uma linha por filial, nota e série.
-- Agregar itens e devoluções antes de juntar evita multiplicação de valores.
CREATE OR REPLACE VIEW `logistics-etl-pipeline.logistica_demo.gold_fato_notas` AS
WITH faturamento AS (
 SELECT filial, nota_fiscal, serie, MIN(data_faturamento) AS data_faturamento,
        SUM(valor_faturado) AS faturamento_bruto, SUM(peso_kg) AS peso_kg,
        COUNT(*) AS total_itens
 FROM `logistics-etl-pipeline.logistica_demo.romaneios`
 GROUP BY filial, nota_fiscal, serie
), devolucoes AS (
 SELECT filial, nota_origem AS nota_fiscal, serie_origem AS serie,
        SUM(valor_total) AS valor_devolvido
 FROM `logistics-etl-pipeline.logistica_demo.devolucoes`
 GROUP BY filial, nota_fiscal, serie
)
SELECT f.*, COALESCE(d.valor_devolvido, 0) AS valor_devolvido,
       f.faturamento_bruto - COALESCE(d.valor_devolvido, 0) AS faturamento_liquido,
       s.status_nf, s.viagem, s.veiculo, s.tempo_entrega_minutos,
       s.ocupacao_percentual, s.valor_nf AS valor_nf_status,
       COALESCE(s.valor_devolucao_parcial,0)+COALESCE(s.valor_devolucao_total,0) AS devolucao_status
FROM faturamento f
LEFT JOIN devolucoes d USING (filial, nota_fiscal, serie)
LEFT JOIN `logistics-etl-pipeline.logistica_demo.status_notas` s USING (filial, nota_fiscal, serie);
