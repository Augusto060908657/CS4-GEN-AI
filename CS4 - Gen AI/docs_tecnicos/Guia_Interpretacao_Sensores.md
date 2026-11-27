---
titulo: Guia de Interpretação dos Sensores e do Baseline
tipo_documento: guia
falha: geral
sensores: rotacao_rpm, vibracao_mm_s, temperatura_c, corrente_a, pressao_bar
simulado: true
---
# Guia de Interpretação dos Sensores e do Baseline

> Documento simulado, elaborado pela equipe para a base sintética da Sprint 3.

## Sensores, unidades e faixas nominais
- Rotação (rotacao_rpm, rpm): 1.700 a 1.850 em regime normal.
- Vibração (vibracao_mm_s, mm/s): velocidade RMS no mancal. O valor nominal varia por motor, por isso é avaliado contra o baseline individual.
- Temperatura (temperatura_c, °C): temperatura da carcaça, de 60 a 75 °C nominal, com ciclo térmico diário.
- Corrente (corrente_a, A): corrente de linha, de 10 a 14 A nominal.
- Pressão (pressao_bar, bar): pressão de lubrificação, de 4 a 6 bar nominal.

## Baseline operacional
Cada motor tem um baseline próprio: média e desvio-padrão de cada sensor nos 3 primeiros dias de operação (432 leituras). Cada leitura é convertida em z-score contra esse baseline. Um z-score de módulo alto indica distância do comportamento de referência do próprio motor, em unidades de desvio-padrão.

## Score de anomalia
O Isolation Forest combina o z-score, a média móvel de 1 hora e a variação entre leituras dos cinco sensores e produz um score contínuo. Quanto maior o score, mais anômala a leitura. O alerta é emitido quando o score supera o limiar aprendido no treinamento. Um alerta indica desvio do padrão e não confirma, por si só, uma falha.

## Limitações de interpretação
- Anomalia não é sinônimo de falha: mudanças de regime de carga também geram desvio.
- Picos isolados de uma ou duas leituras podem ser ruído de sensor. Alertas persistentes (30 minutos ou mais) merecem mais atenção.
- Dados faltantes são interpolados, o que pode suavizar eventos curtos.
