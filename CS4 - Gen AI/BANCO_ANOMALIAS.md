# Banco de Dados: motor_anomalias.db

Banco SQLite com dados sintéticos de sensores de motores industriais, estendido a partir da lógica do
`motor.db` da Sprint 2 para dar suporte à detecção de anomalias (Sprint 3). A extração da base histórica da
Forzy não pôde ser concluída a tempo desta entrega; esta base foi construída para viabilizar a sprint e
aproximar o cenário de um parque industrial real. O script completo de geração está em
`gerar_banco_anomalias.py`.

**Arquivo:** `motor_anomalias.db` (SQLite 3)
**Volume:** 25 motores · 14.400 leituras cada (1 a cada 10 min, 100 dias) · 360.000 linhas no total
**Proporção anômala (rótulo oculto, uso restrito à avaliação):** = 9,2%

## Tabelas

### `motores` — cadastro de equipamentos

| Coluna | Tipo | Descrição |
|---|---|---|
| motor_id | INTEGER PK | Identificador único do motor (1 a 25) |
| fabricante | TEXT | WEG, Siemens, ABB ou Toshiba |
| modelo | TEXT | Linha do produto |
| potencia_kw | REAL | Potência nominal em kW (7,5 a 22) |
| ano_instalacao | INTEGER | Ano de comissionamento (2018 a 2025) |
| planta | TEXT | Unidade fabril (Norte, Sul, Leste) |
| criticidade | TEXT | Alta, Média ou Baixa |

### `leituras` — séries temporais dos sensores

| Coluna | Tipo | Unidade | Descrição |
|---|---|---|---|
| motor_id | INTEGER | n/a | FK para `motores.motor_id` |
| timestamp | TIMESTAMP | n/a | Data/hora da amostra (1 leitura a cada 10 min) |
| rotacao_rpm | REAL | RPM | Rotação do eixo (1.700 a 1.850 em regime normal) |
| vibracao_mm_s | REAL | mm/s | Velocidade RMS de vibração no mancal |
| temperatura_c | REAL | °C | Temperatura da carcaça (~60 a 75 °C nominal, com ciclo diário) |
| corrente_a | REAL | A | Corrente de linha (10 a 14 A nominal) |
| pressao_bar | REAL | bar | Pressão de lubrificação (4 a 6 bar nominal) — **novo em relação à Sprint 2** |
| severidade_pct | REAL | % | Severidade contínua da degradação simulada (0 a 100). **Uso restrito à avaliação do modelo — não é feature de treino.** |
| anomalia_real | INTEGER | n/a | 1 se `severidade_pct >= 35`, senão 0. **Uso restrito à avaliação — não é feature de treino.** |
| tipo_falha_real | TEXT | n/a | Tipo de falha simulada quando aplicável (NULL fora de janelas de falha). **Uso restrito à avaliação.** |
| evento_manutencao | INTEGER | n/a | 1 na leitura em que ocorreu manutenção preventiva naquele motor |

Índice: `idx_leituras_motor (motor_id, timestamp)`.

### `eventos_manutencao` — log de manutenções

| Coluna | Tipo | Descrição |
|---|---|---|
| evento_id | INTEGER PK | Identificador do evento |
| motor_id | INTEGER | FK para `motores.motor_id` |
| timestamp | TIMESTAMP | Data/hora do evento |
| tipo_evento | TEXT | Ex.: "Manutenção preventiva" |
| descricao | TEXT | Descrição textual do evento |

Índice: `idx_eventos_motor (motor_id, timestamp)`.

## Como os dados foram simulados

Cada motor tem valores nominais próprios por sensor. Sobre esses valores nominais são somados:

- **Ruído autocorrelacionado AR(1)** por sensor (mais realista que ruído gaussiano independente);
- **Deriva lenta de calibração**, resetada a cada manutenção preventiva (a cada 25-42 dias por motor);
- **Sazonalidade diária** na temperatura (ciclo térmico) e leve sazonalidade na corrente;
- **Janelas de degradação gradual** (4 a 9 por motor), cada uma com uma rampa não-linear de severidade
  (0 a 100%), afetando os sensores de forma característica ao tipo de falha:
  - **Desbalanceamento**: vibração sobe 4-8 mm/s; rotação ganha ruído extra;
  - **Superaquecimento**: temperatura sobe 15-30 °C; corrente sobe 2-4 A;
  - **Falha mecânica**: rotação cai 200-400 RPM; vibração sobe 3-6 mm/s; corrente sobe 1,5-3 A;
  - **Vazamento de pressão** *(novo)*: pressão cai 1,5-3,5 bar; vibração e corrente sobem levemente;
  - Se uma manutenção ocorre durante a janela, a falha é corrigida (severidade volta a 0);
- **Dados faltantes**: dropout aleatório (0,25% por sensor) + uma falha de comunicação prolongada (6-14h)
  em 2 motores sorteados, simulando perda de conectividade;
- **Outliers pontuais**: glitches de sensor (picos isolados, 0,06% das leituras) que não representam falha
  real — usados para testar a robustez do modelo a ruído de medição.

O rótulo `anomalia_real` é atribuído apenas quando a severidade já passou de 35%, então leituras logo antes
do rótulo já mostram o padrão de degradação emergindo útil para avaliar detecção antecipada.

## Diferenças em relação ao `motor.db` (Sprint 2)

| | Sprint 2 (`motor.db`) | Sprint 3 (`motor_anomalias.db`) |
|---|---|---|
| Motores / leituras | 20 motores · 1.500 leituras cada · 30.000 linhas | 25 motores · 14.400 leituras cada · 360.000 linhas |
| Sensores | 4 (rotação, vibração, temperatura, corrente) | 5 (+ pressão de lubrificação) |
| Ruído | Gaussiano independente por leitura | Autocorrelacionado (AR(1)) + deriva de calibração |
| Sazonalidade | Não | Ciclo diário de temperatura e corrente |
| Falhas | Rótulo discreto de classe, patamar de intensidade | Rampa contínua de severidade (0-100%), 4 tipos |
| Manutenção | Não modelada | Log de eventos que reseta deriva e corrige falhas em andamento |
| Dados faltantes | Não | Dropout aleatório + falha de comunicação prolongada |
| Outliers não-falha | Não | Glitches pontuais de sensor |
| Uso do rótulo de falha | Feature de treino (classificação supervisionada) | Oculto — usado apenas na avaliação (detecção não supervisionada) |

## Exemplos de consulta

```sql
-- Leituras por motor no conjunto de teste temporal (últimos 25% de cada série)
SELECT motor_id, COUNT(*) AS n
FROM leituras
GROUP BY motor_id;

-- Severidade média por tipo de falha real
SELECT tipo_falha_real, AVG(severidade_pct) AS severidade_media, COUNT(*) AS n
FROM leituras
WHERE tipo_falha_real IS NOT NULL
GROUP BY tipo_falha_real;

-- Eventos de manutenção de um motor específico
SELECT * FROM eventos_manutencao WHERE motor_id = 3 ORDER BY timestamp;
```

## Reprodutibilidade

O script `gerar_banco_anomalias.py` usa `numpy.random.default_rng(101)`, então rodar
`python gerar_banco_anomalias.py` regenera o mesmo banco bit-a-bit. O arquivo `motor_anomalias.db` é apagado
antes da recriação para evitar inconsistências de schema.
