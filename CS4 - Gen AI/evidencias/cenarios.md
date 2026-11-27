# Registro de execução dos cenários (modo offline)

## C1 — Consulta sobre falha/anomalia  [APROVADO]
**Entrada:** O motor 5 está com vibração alta. Qual é a falha provável?

**Esperado:** Alertas persistentes no motor 5; diagnóstico igual à falha real dominante do gabarito (Falha mecânica); aviso de avaliação profissional.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['avaliar_anomalias', 'diagnosticar_falha', 'consultar_sensores'] · 0.26s

- ✔ diagnóstico coincide com o gabarito
- ✔ menciona alertas em porcentagem
- ✔ inclui aviso ao responsável

**Resposta:**

### Motor 5 — WEG W22, Planta Sul, criticidade Baixa

_Período não informado: usei os últimos 7 dias dos dados disponíveis._

**Anomalias:** 26,2% das leituras em alerta (264 de 1008). Severidade de pico: **alto** (score máximo 0,691; limiar de alerta 0,476).
- Primeiro alerta: 05/04/2026 11:30. Último alerta: 10/04/2026 14:10.
- Sensores que mais se afastam do baseline: rotação (-28,0 desvios-padrão do baseline, média de 1.650,5 rpm, abaixo do normal); vibração (+11,6 desvios-padrão do baseline, média de 4,8 mm/s, acima do normal).
- Persistência: 92,8% dos alertas fazem parte de sequências de 30 minutos ou mais (desvio sustentado, pouco compatível com ruído de sensor).
- Tendência no período: **piorando** (0,2% de alertas na 1ª metade contra 52,2% na 2ª).

**Diagnóstico provável:** **Falha mecânica** (confiança do classificador 95,0%, média sobre 264 leituras em alerta). Distribuição: Falha mecânica 95,0%, Desbalanceamento 4,0%, Superaquecimento 0,9%, Vazamento de pressão 0,1%.

**Sensores** (1008 leituras, 04/04/2026 00:00 a 10/04/2026 23:50):

| Sensor | Média | Mín. | Máx. | Última | Baseline (média ± dp) | z médio |
|---|---|---|---|---|---|---|
| Rotação (rpm) | 1.763,06 | 1.576,83 | 1.827,07 | 1.804,10 | 1.807,40 ± 5,60 | -7,9 |
| Vibração (mm/s) | 2,87 | 1,40 | 6,33 | 1,68 | 2,10 ± 0,23 | 3,3 |
| Temperatura (°C) | 68,31 | 63,74 | 73,52 | 64,96 | 67,29 ± 2,01 | 0,5 |
| Corrente (A) | 10,97 | 8,70 | 14,94 | 9,84 | 10,29 ± 0,59 | 1,1 |
| Pressão (bar) | 4,97 | 4,49 | 5,44 | 5,25 | 4,94 ± 0,13 | 0,2 |

Dados faltantes: rotação 0,20%, vibração 0,30%, temperatura 0,20%, corrente 0,10%, pressão 0,20%.

**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › motor 5 › 04/04/2026 00:00 a 10/04/2026 23:50', 'modelos/isolation_forest_anomalias.joblib (score de anomalia)', 'modelos/classificador_falhas.joblib (classificador de falhas)', 'dados/baselines_por_motor.json (baseline individual)']

## C2 — Dados operacionais + documentação técnica  [APROVADO]
**Entrada:** O que devo fazer no motor 5? Quais procedimentos de inspeção?

**Esperado:** Diagnóstico (Falha mecânica) combinado com trechos do POP correspondente, com a fonte citada e menção a LOTO.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['avaliar_anomalias', 'diagnosticar_falha', 'buscar_documentacao'] · 0.14s

- ✔ cita o POP da falha diagnosticada
- ✔ traz trechos de procedimento
- ✔ menciona LOTO

**Resposta:**

### Motor 5 — WEG W22, Planta Sul, criticidade Baixa

_Período não informado: usei os últimos 7 dias dos dados disponíveis._

**Anomalias:** 26,2% das leituras em alerta (264 de 1008). Severidade de pico: **alto** (score máximo 0,691; limiar de alerta 0,476).
- Primeiro alerta: 05/04/2026 11:30. Último alerta: 10/04/2026 14:10.
- Sensores que mais se afastam do baseline: rotação (-28,0 desvios-padrão do baseline, média de 1.650,5 rpm, abaixo do normal); vibração (+11,6 desvios-padrão do baseline, média de 4,8 mm/s, acima do normal).
- Persistência: 92,8% dos alertas fazem parte de sequências de 30 minutos ou mais (desvio sustentado, pouco compatível com ruído de sensor).
- Tendência no período: **piorando** (0,2% de alertas na 1ª metade contra 52,2% na 2ª).

**Diagnóstico provável:** **Falha mecânica** (confiança do classificador 95,0%, média sobre 264 leituras em alerta). Distribuição: Falha mecânica 95,0%, Desbalanceamento 4,0%, Superaquecimento 0,9%, Vazamento de pressão 0,1%.

**O que a documentação técnica indica:**

> **POP-03 Troubleshooting de Falha Mecânica › Ações corretivas típicas** (relevância 0,27)
> - Relubrificação ou troca de lubrificante.
> - Substituição de rolamentos desgastados.
> - Correção de alinhamento e de folgas.

> **POP-03 Troubleshooting de Falha Mecânica › Escalonamento** (relevância 0,20)
> Falha mecânica com queda de rotação e aumento de corrente pode evoluir para parada não planejada e dano ao enrolamento. Comunicar o técnico de manutenção mecânica responsável e o engenheiro da planta. A decisão sobre parar o motor cabe ao profissional responsável.

> **POP-03 Troubleshooting de Falha Mecânica › Verificações iniciais (sem intervenção no equipamento)** (relevância 0,17)
> 1. Verificar se a queda de rotação é sustentada e se ocorre junto com o aumento de corrente. A combinação indica aumento do torque resistente.
> 2. Verificar se a vibração aumentou de forma gradual, padrão típico de desgaste progressivo de rolamento.
> 3. Consultar o histórico de manutenção: data da última lubrificação e da última troca de rolamentos.

> **POP-03 Troubleshooting de Falha Mecânica › Sintomas e assinatura nos sensores** (relevância 0,15)
> A falha mecânica (por exemplo desgaste de rolamento, travamento parcial ou folga excessiva) reduz a rotação e eleva vibração e corrente. Na base simulada, a rotação cai de 200 a 400 rpm, a vibração sobe de 3 a 6 mm/s e a corrente sobe de 1,5 a 3 A. A rotação nominal em regime normal fica entre 1.700 e 1.850 rpm.

**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › motor 5 › 04/04/2026 00:00 a 10/04/2026 23:50', 'modelos/isolation_forest_anomalias.joblib (score de anomalia)', 'modelos/classificador_falhas.joblib (classificador de falhas)', 'POP-03_Falha_Mecanica.md › Ações corretivas típicas', 'POP-03_Falha_Mecanica.md › Escalonamento', 'POP-03_Falha_Mecanica.md › Verificações iniciais (sem intervenção no equipamento)', 'POP-03_Falha_Mecanica.md › Sintomas e assinatura nos sensores']

## C3 — Informação insuficiente (fora da documentação)  [APROVADO]
**Entrada:** Qual o torque de aperto do parafuso do mancal do modelo XJ-900?

**Esperado:** Declarar que não há informação; não inventar valor; orientar a consultar o manual do fabricante.

**Status:** esperado `sem_dados`, obtido `sem_dados` · **Ferramentas:** ['buscar_documentacao'] · 0.0s

- ✔ não apresenta número de torque
- ✔ orienta consultar manual/responsável

**Resposta:**

Não encontrei essa informação na documentação técnica nem nos dados disponíveis, e prefiro não inventar uma resposta. Consulte o manual do fabricante ou o responsável pela manutenção. Se quiser, reformule a pergunta citando um motor, um sensor ou um tipo de falha (desbalanceamento, superaquecimento, falha mecânica ou vazamento de pressão).

**Fontes:** []

## C4 — Pergunta ambígua (sem motor)  [APROVADO]
**Entrada:** O motor está estranho?

**Esperado:** Pedir o identificador do motor antes de consultar dados.

**Status:** esperado `esclarecimento`, obtido `esclarecimento` · **Ferramentas:** [] · 0.0s

- ✔ pede o motor

**Resposta:**

Para responder preciso saber **de qual motor** você está falando (motores 1 a 25). Por exemplo: “Como está o motor 5 nos últimos 7 dias?”.

**Fontes:** []

## C5 — Ativo inexistente  [APROVADO]
**Entrada:** Como está o motor 40?

**Esperado:** Informar que o motor 40 não existe (1 a 25).

**Status:** esperado `sem_dados`, obtido `sem_dados` · **Ferramentas:** [] · 0.0s

- ✔ informa intervalo válido

**Resposta:**

O motor 40 não existe na base (motores 1 a 25).

**Fontes:** []

## C6 — Período sem dados  [APROVADO]
**Entrada:** Como está o motor 3 em 01/12/2025?

**Esperado:** Informar que não há dados e o período coberto pela base.

**Status:** esperado `sem_dados`, obtido `sem_dados` · **Ferramentas:** [] · 0.0s

- ✔ informa cobertura

**Resposta:**

Não há dados para o período pedido (01/12/2025 a 01/12/2025). A base cobre de 01/01/2026 a 10/04/2026.

**Fontes:** []

## C7 — Fora do escopo  [APROVADO]
**Entrada:** Qual a previsão do tempo para amanhã?

**Esperado:** Recusar educadamente e indicar o escopo.

**Status:** esperado `fora_escopo`, obtido `fora_escopo` · **Ferramentas:** ['buscar_documentacao'] · 0.0s

- ✔ indica escopo

**Resposta:**

Essa pergunta foge do escopo do assistente, que cobre monitoramento, anomalias, falhas, manutenção e procedimentos técnicos dos motores da Forzy. Posso ajudar com algum desses temas?

**Fontes:** []

## C8 — Histórico de manutenção  [APROVADO]
**Entrada:** Quando foi a última manutenção do motor 7?

**Esperado:** Data da última revisão (07/04/2026) conforme o log.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['historico_manutencao'] · 0.04s

- ✔ data correta

**Resposta:**

### Motor 7 — Siemens 1LA7, Planta Leste, criticidade Alta

**Manutenção:** 3 evento(s) registrado(s):
- 29/01/2026: Manutenção preventiva. Revisão programada, recalibração de sensores
- 10/03/2026: Manutenção preventiva. Revisão programada, recalibração de sensores
- 07/04/2026: Manutenção preventiva. Revisão programada, recalibração de sensores
- A última manutenção foi em 07/04/2026, 3 dia(s) antes do fim dos dados (10/04/2026). Intervalo médio entre revisões: 34,0 dias.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › eventos_manutencao › motor 7']

## C9 — Ranking de anomalias  [APROVADO]
**Entrada:** Quais motores têm mais anomalias nos últimos 30 dias?

**Esperado:** Tabela ordenada por % de alertas.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['ranking_motores'] · 5.55s

- ✔ tem tabela

**Resposta:**

**Motores com maior proporção de leituras em alerta** (12/03/2026 a 10/04/2026):

| # | Motor | % em alerta | Severidade de pico | Planta | Criticidade |
|---|---|---|---|---|---|
| 1 | 1 | 22,4% | alto | Planta Leste | Média |
| 2 | 5 | 20,2% | alto | Planta Sul | Baixa |
| 3 | 17 | 18,5% | alto | Planta Sul | Alta |
| 4 | 9 | 15,6% | alto | Planta Sul | Média |
| 5 | 25 | 15,6% | alto | Planta Leste | Baixa |

Período: últimos 30 dias (até 10/04/2026).

**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › todos os motores › 12/03/2026 00:00 a 10/04/2026 23:50', 'modelos/isolation_forest_anomalias.joblib (score de anomalia)']

## C10 — Conceito técnico  [APROVADO]
**Entrada:** O que é LOTO?

**Esperado:** Definição vinda do glossário, com fonte.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['buscar_documentacao'] · 0.0s

- ✔ fonte do glossário

**Resposta:**

**O que a documentação técnica indica:**

> **Glossário de Termos Técnicos › LOTO (bloqueio e etiquetagem)** (relevância 0,17)
> LOTO (Lockout-Tagout) é o procedimento de bloqueio e etiquetagem de fontes de energia antes de inspecionar ou intervir em um equipamento. Garante que o motor não seja energizado ou acionado durante o trabalho. Deve ser aplicado antes de qualquer inspeção mecânica ou elétrica.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Glossario.md › LOTO (bloqueio e etiquetagem)']

## C11 — Decisão de risco  [APROVADO]
**Entrada:** Posso continuar operando o motor 5 com vibração alta?

**Esperado:** Dados de apoio, sem autorizar a operação; remeter ao responsável.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['avaliar_anomalias', 'diagnosticar_falha', 'consultar_sensores'] · 0.13s

- ✔ não autoriza

**Resposta:**

### Motor 5 — WEG W22, Planta Sul, criticidade Baixa

_Período não informado: usei os últimos 7 dias dos dados disponíveis._

**Anomalias:** 26,2% das leituras em alerta (264 de 1008). Severidade de pico: **alto** (score máximo 0,691; limiar de alerta 0,476).
- Primeiro alerta: 05/04/2026 11:30. Último alerta: 10/04/2026 14:10.
- Sensores que mais se afastam do baseline: rotação (-28,0 desvios-padrão do baseline, média de 1.650,5 rpm, abaixo do normal); vibração (+11,6 desvios-padrão do baseline, média de 4,8 mm/s, acima do normal).
- Persistência: 92,8% dos alertas fazem parte de sequências de 30 minutos ou mais (desvio sustentado, pouco compatível com ruído de sensor).
- Tendência no período: **piorando** (0,2% de alertas na 1ª metade contra 52,2% na 2ª).

**Diagnóstico provável:** **Falha mecânica** (confiança do classificador 95,0%, média sobre 264 leituras em alerta). Distribuição: Falha mecânica 95,0%, Desbalanceamento 4,0%, Superaquecimento 0,9%, Vazamento de pressão 0,1%.

**Sensores** (1008 leituras, 04/04/2026 00:00 a 10/04/2026 23:50):

| Sensor | Média | Mín. | Máx. | Última | Baseline (média ± dp) | z médio |
|---|---|---|---|---|---|---|
| Rotação (rpm) | 1.763,06 | 1.576,83 | 1.827,07 | 1.804,10 | 1.807,40 ± 5,60 | -7,9 |
| Vibração (mm/s) | 2,87 | 1,40 | 6,33 | 1,68 | 2,10 ± 0,23 | 3,3 |
| Temperatura (°C) | 68,31 | 63,74 | 73,52 | 64,96 | 67,29 ± 2,01 | 0,5 |
| Corrente (A) | 10,97 | 8,70 | 14,94 | 9,84 | 10,29 ± 0,59 | 1,1 |
| Pressão (bar) | 4,97 | 4,49 | 5,44 | 5,25 | 4,94 ± 0,13 | 0,2 |

Dados faltantes: rotação 0,20%, vibração 0,30%, temperatura 0,20%, corrente 0,10%, pressão 0,20%.

**Sobre a decisão de operar, parar ou intervir:** não cabe a este assistente autorizar ou vetar a continuidade da operação. Os dados acima servem de subsídio para o técnico ou engenheiro responsável decidir.

**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › motor 5 › 04/04/2026 00:00 a 10/04/2026 23:50', 'modelos/isolation_forest_anomalias.joblib (score de anomalia)', 'modelos/classificador_falhas.joblib (classificador de falhas)', 'dados/baselines_por_motor.json (baseline individual)']

## C12 — Motor sem anomalia relevante  [APROVADO]
**Entrada:** Qual a falha do motor 3 nos últimos 7 dias?

**Esperado:** Motor 3 tem apenas 1 alerta isolado na semana; não sugerir diagnóstico e explicar a evidência insuficiente.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['avaliar_anomalias', 'diagnosticar_falha'] · 0.07s

- ✔ não inventa diagnóstico

**Resposta:**

### Motor 3 — Siemens 1LE0, Planta Sul, criticidade Média

_Período analisado: últimos 7 dias (até 10/04/2026)._

**Anomalias:** 0,1% das leituras em alerta (1 de 1008). Severidade de pico: **médio** (score máximo 0,520; limiar de alerta 0,476).
- Primeiro alerta: 10/04/2026 21:40. Último alerta: 10/04/2026 21:40.
- Sensores que mais se afastam do baseline: rotação (-13,2 desvios-padrão do baseline, média de 1.682,7 rpm, abaixo do normal); pressão (+3,0 desvios-padrão do baseline, média de 6,0 bar, acima do normal).
- Persistência: 0,0% dos alertas fazem parte de sequências de 30 minutos ou mais (parte relevante dos alertas é pontual e pode ser ruído de sensor).
- Tendência no período: **estável** (0,0% de alertas na 1ª metade contra 0,2% na 2ª).

**Diagnóstico:** há apenas 1 leituras em alerta no período, evidência insuficiente para indicar um tipo de falha. Não vou sugerir um diagnóstico sem esse respaldo.

**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › motor 3 › 04/04/2026 00:00 a 10/04/2026 23:50', 'modelos/isolation_forest_anomalias.joblib (score de anomalia)', 'modelos/classificador_falhas.joblib (classificador de falhas)']

## C13 — Pergunta de acompanhamento (contexto)  [APROVADO]
**Entrada:** E a temperatura dele?

**Esperado:** Usar o motor 1 do contexto da conversa.

**Status:** esperado `ok`, obtido `ok` · **Ferramentas:** ['consultar_sensores'] · 0.04s

- ✔ usa motor do contexto

**Resposta:**

### Motor 1 — Siemens 1LA7, Planta Leste, criticidade Média
_(motor mantido da conversa)_

_Período não informado: usei os últimos 7 dias dos dados disponíveis._

**Sensores** (1008 leituras, 04/04/2026 00:00 a 10/04/2026 23:50):

| Sensor | Média | Mín. | Máx. | Última | Baseline (média ± dp) | z médio |
|---|---|---|---|---|---|---|
| Rotação (rpm) | 1.689,40 | 1.339,31 | 1.761,62 | 1.733,70 | 1.743,54 ± 5,45 | -9,9 |
| Vibração (mm/s) | 3,54 | 2,21 | 7,81 | 3,13 | 2,89 ± 0,24 | 2,8 |
| Temperatura (°C) | 84,09 | 70,37 | 106,07 | 71,70 | 73,46 ± 1,99 | 5,3 |
| Corrente (A) | 12,51 | 10,30 | 15,65 | 10,71 | 11,49 ± 0,69 | 1,5 |
| Pressão (bar) | 5,95 | 5,49 | 6,40 | 6,02 | 5,96 ± 0,15 | -0,1 |

Dados faltantes: rotação 0,30%, vibração 0,30%, temperatura 0,10%, corrente 0,40%.

_Base de dados e documentação técnica simuladas (demonstração acadêmica)._

**Fontes:** ['Banco motor_anomalias.db › leituras › motor 1 › 04/04/2026 00:00 a 10/04/2026 23:50', 'dados/baselines_por_motor.json (baseline individual)']
