---
titulo: Glossário de Termos Técnicos
tipo_documento: guia
falha: geral
sensores: todos
simulado: true
---
# Glossário de Termos Técnicos

> Documento simulado, elaborado pela equipe.

## LOTO (bloqueio e etiquetagem)
LOTO (Lockout-Tagout) é o procedimento de bloqueio e etiquetagem de fontes de energia antes de inspecionar ou intervir em um equipamento. Garante que o motor não seja energizado ou acionado durante o trabalho. Deve ser aplicado antes de qualquer inspeção mecânica ou elétrica.

## NR-10
A NR-10 é a norma regulamentadora brasileira de segurança em instalações e serviços em eletricidade. Medições e intervenções elétricas devem ser feitas por profissional habilitado conforme essa norma.

## Z-score
Z-score é a distância de uma leitura em relação à média do baseline, medida em desvios-padrão. Um z-score de 0 indica leitura igual à média de referência. Valores de módulo alto indicam afastamento do comportamento normal do motor.

## Baseline operacional
Baseline operacional é o comportamento de referência de cada motor, estimado pela média e pelo desvio-padrão dos sensores nos três primeiros dias de operação.

## Score de anomalia
O score de anomalia é a medida contínua produzida pelo Isolation Forest. Quanto maior, mais a leitura se afasta do padrão aprendido. Acima do limiar do modelo, a leitura gera um alerta.

## Isolation Forest
O Isolation Forest é um modelo de detecção de anomalias não supervisionado. Ele isola leituras raras no espaço dos sensores. Leituras que são isoladas com poucas divisões recebem scores maiores.

## Persistência do alerta
Um alerta é persistente quando dura 30 minutos ou mais, ou seja, três ou mais leituras consecutivas em alerta. Alertas persistentes indicam desvio sustentado. Alertas de uma ou duas leituras podem ser ruído de sensor.

## Criticidade do ativo
A criticidade classifica a importância do motor para o processo: Alta, Média ou Baixa. Ela define a prioridade de resposta a alertas persistentes.

## Tipos de falha catalogados
Os quatro tipos de falha catalogados são desbalanceamento, superaquecimento, falha mecânica e vazamento de pressão. Cada um tem um procedimento de troubleshooting (POP-01 a POP-04).
