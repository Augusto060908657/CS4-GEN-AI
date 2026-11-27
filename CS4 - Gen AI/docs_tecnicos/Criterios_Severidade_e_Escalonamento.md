---
titulo: Critérios de Severidade e Escalonamento
tipo_documento: politica
falha: geral
sensores: todos
simulado: true
---
# Critérios de Severidade e Escalonamento

> Documento simulado, elaborado pela equipe. As faixas devem ser calibradas com dados reais da Forzy antes de uso operacional.

## Faixas de severidade do score de anomalia
- Baixo: score abaixo do limiar de alerta do modelo. Nenhuma ação além do monitoramento rotineiro.
- Médio: alerta do modelo, com score entre o limiar e a faixa alta. Recomenda-se acompanhar a evolução e programar inspeção.
- Alto: score na faixa mais elevada observada entre os alertas. Recomenda-se inspeção prioritária por técnico responsável.

## Prioridade conforme a criticidade do ativo
- Criticidade Alta: qualquer alerta persistente deve ser comunicado ao engenheiro de manutenção da planta.
- Criticidade Média: alertas persistentes entram na programação de inspeção da semana.
- Criticidade Baixa: alertas persistentes são acompanhados e inspecionados na próxima janela de manutenção.

## Limites do assistente
O assistente apoia a investigação e a priorização. Ele não substitui a avaliação de técnicos e engenheiros responsáveis. Decisões de desligar equipamento, intervir eletricamente ou liberar o ativo para operação são sempre do profissional responsável. Toda intervenção física exige bloqueio e etiquetagem (LOTO) e profissional habilitado.
