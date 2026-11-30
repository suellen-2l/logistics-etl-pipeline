# Camada analítica (Gold)

Os arquivos SQL usam GoogleSQL. Execute 01, 02, 03 e 04 em ordem no console. Para outro projeto/dataset, substitua os identificadores qualificados. As views não armazenam cópias físicas dos dados; consultam as tabelas tratadas (Silver). Bronze corresponde aos arquivos brutos locais, não a tabelas na nuvem.

## Métricas

- Faturamento bruto: soma do valor faturado dos itens.
- Faturamento líquido demonstrativo: bruto menos devoluções associadas à nota; não equivale à receita contábil.
- Taxa de entrega integral: notas com status Entregue / total de notas faturadas.
- Taxa de notas devolvidas: notas com valor devolvido positivo / total de notas faturadas.
- Taxa de devolução financeira: valor devolvido / faturamento bruto.
- Tempo médio de entrega: média dos minutos informados nas notas entregues integralmente.
- Devoluções por produto: quantidade e valor agrupados pelo mês de entrada e motivo.

A view mensal atribui devoluções ao mês de faturamento da nota original; a view de devoluções usa mês de entrada. Não se deve somar percentuais mensais para obter taxas globais: recalcule pelos numeradores e denominadores.

A agregação por NF antes dos joins evita fan-out. Não calculamos OTIF sem prazo prometido e confirmação de quantidade entregue. A ocupação está simulada por nota e não representa uma medida confiável por viagem; não agregamos esse campo como KPI de frota.

O arquivo 04 verifica a reconciliação de valores entre fontes. A execução no BigQuery ainda deve ser validada pelo usuário.
