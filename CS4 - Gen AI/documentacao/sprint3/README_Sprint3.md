# Sprint 3 — Baseline Operacional e Detecção de Anomalias

Este pacote evolui o sistema de manutenção preditiva da Sprint 2 com um modelo de detecção de anomalias
não supervisionado. Consulte `Documentacao_Sprint3.docx` para a descrição completa do problema, dos dados,
do baseline operacional, da comparação com a Sprint 2 e da proposta de integração com o agente conversacional.

## Estrutura do pacote

| Arquivo | Conteúdo |
|---|---|
| `analise_exploratoria_anomalias.ipynb` | Item 3 — análise exploratória dos dados |
| `treinamento_anomalias.ipynb` | Itens 4-11 baseline, preparação, treino, avaliação, casos anômalos, comparação com a Sprint 2, visualização e proposta de integração |
| `Documentacao_Sprint3.docx` | Itens 1, 2, 4, 9 e 11 em texto corrido, para leitura direta |
| `BANCO_ANOMALIAS.md` | Documentação do esquema do banco de dados |
| `motor_anomalias.db` | Base de dados utilizada (SQLite) |
| `gerar_banco_anomalias.py` | Script que gera `motor_anomalias.db` (reprodutível, seed fixa) |
| `isolation_forest_anomalias.joblib` | Modelo de detecção de anomalias treinado |
| `scaler_anomalias.joblib` | Normalizador (StandardScaler) usado antes do modelo |
| `baselines_por_motor.json` | Média/desvio de referência de cada motor, usados para calcular o z-score |

## Pré-requisitos

Python 3.10+ e as bibliotecas: `pandas`, `numpy`, `scipy`, `scikit-learn`, `matplotlib`, `seaborn`, `joblib`,
`jupyter`/`notebook` (ou VS Code com extensão Jupyter).

```bash
pip install pandas numpy scipy scikit-learn matplotlib seaborn joblib notebook
```

## Como reproduzir

### 1. (Opcional) Regerar a base de dados
`motor_anomalias.db` já está incluído neste pacote. Só é necessário rodar o script abaixo se quiser
regenerar a base do zero (o resultado é idêntico, pois a seed é fixa):

```bash
python gerar_banco_anomalias.py
```

### 2. Análise exploratória
Abra `analise_exploratoria_anomalias.ipynb` no Jupyter ou VS Code. Certifique-se de que
`motor_anomalias.db` está no mesmo diretório do notebook. Execute as células sequencialmente.

### 3. Baseline, treinamento e avaliação do modelo de anomalias
Abra `treinamento_anomalias.ipynb` e execute as células sequencialmente. O notebook:

1. carrega e prepara os dados (tratamento de nulos, normalização por motor, features de janela móvel);
2. treina um Isolation Forest (modelo principal) e um Local Outlier Factor (comparação);
3. avalia os dois modelos usando o rótulo oculto de validação (`anomalia_real`);
4. analisa os casos sinalizados como anômalos (ranking de motores, sensores mais responsáveis);
5. compara a abordagem com o classificador da Sprint 2;
6. gera as visualizações finais;
7. salva os artefatos do modelo (`isolation_forest_anomalias.joblib`, `scaler_anomalias.joblib`,
   `baselines_por_motor.json`).

Tempo de execução aproximado: menos de 2 minutos em uma máquina comum.

### 4. Reutilizando o modelo treinado
Os artefatos salvos podem ser recarregados sem precisar retreinar:

```python
import joblib
modelo = joblib.load("isolation_forest_anomalias.joblib")
scaler = joblib.load("scaler_anomalias.joblib")
```

Essa é a base para a integração futura com o agente conversacional, proposta na seção 11 do notebook de
treinamento e na `Documentacao_Sprint3.docx`.

### 5. Links

[Colab Analise](https://colab.research.google.com/drive/1kjTXcX4IasWX9tH3wQAASxDFoLDQK9BQ?usp=sharing)

[Colab Treinamento](https://colab.research.google.com/drive/14ATuYeMgbNY356EtIgOAjWuD7qJsvmY_?usp=sharing)
