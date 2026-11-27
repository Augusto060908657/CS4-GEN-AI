# Forzy — Assistente de Manutenção Preditiva (Sprint 4 · Generative AI & Advanced Net)

Solução que combina **dados de sensores**, **histórico operacional** e **documentação técnica** de motores industriais
para apoiar a detecção de anomalias, o diagnóstico de falhas e a recomendação de ações de troubleshooting por meio de
um assistente conversacional com RAG.

> **Dados simulados.** A base histórica real da Forzy não pôde ser extraída. Os dados de sensores (`motor_anomalias.db`)
> e os documentos técnicos (`docs_tecnicos/`) são **sintéticos**, produzidos pela equipe. Isso está sinalizado na interface
> e nas respostas do assistente.

Autor: Octavio Augusto Ramalho Brandão Pires — RM 555696.
Documentação completa: `documentacao/Documentacao_Final_Sprint4.pdf`.

## O que existe na solução

| Componente | Local | Tecnologia |
|---|---|---|
| Base de dados (25 motores, 360 mil leituras, 100 dias) | `dados/motor_anomalias.db` | SQLite |
| Detector de anomalias (Sprint 3) | `modelos/isolation_forest_anomalias.joblib`, `scaler_anomalias.joblib`, `dados/baselines_por_motor.json` | scikit-learn (Isolation Forest) |
| Classificador de falhas (4 classes) | `modelos/classificador_falhas.joblib` | scikit-learn (Random Forest) |
| RAG: corpus, índice e recuperador | `docs_tecnicos/`, `indice_rag/`, `forzy/rag.py` | TF-IDF + filtros de metadados |
| Ferramentas do assistente | `forzy/ferramentas.py` | Python (function calling) |
| Assistente (modo offline e modo Claude) | `forzy/assistente.py`, `forzy/llm.py` | regras + redator determinístico / API Anthropic |
| Interface | `app/streamlit_app.py`, `forzy/cli.py` | Streamlit / CLI |
| Testes e avaliações | `tests/`, `scripts/`, `evidencias/` | pytest |

## Estrutura do repositório

```
dados/            banco SQLite e baselines por motor
modelos/          artefatos .joblib (anomalias, scaler, classificador) e faixas de severidade
docs_tecnicos/    corpus do RAG (POPs, guias, glossário) e fichas_ativos/ (geradas do banco)
indice_rag/       índice TF-IDF gerado por scripts/construir_indice.py
forzy/            pacote Python (dados, anomalia, classificador, rag, ferramentas, interpretador, redator, assistente, llm, cli)
app/              interface Streamlit
scripts/          geração do banco, treino, índice, avaliações, figuras, telas e PDF
tests/            cenários de teste e testes de componentes (pytest)
notebooks/        análise exploratória e treinamento do detector (Sprint 3)
evidencias/       métricas (.json), registro dos cenários, figuras e telas
documentacao/     PDF final da Sprint 4 e material da Sprint 3
```

## Instalação

Pré-requisitos: Python 3.11 ou superior. (Opcional: chave da API da Anthropic para o modo `llm`.)

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                  # Windows: copy .env.example .env
```

O arquivo `.env` é opcional. Sem `ANTHROPIC_API_KEY`, o assistente funciona no **modo offline**
(regras + redator determinístico, sem chamadas externas). Com a chave definida, o modo `auto` passa a usar o Claude
com function calling. Nunca versione o `.env`.

## Preparação dos dados e do índice

Os artefatos já vêm no repositório. Para regenerá-los:

```bash
# (opcional) recriar o banco sintético, determinístico (seed 101); o script grava no diretório atual
cd dados && python ../scripts/gerar_banco_anomalias.py && cd ..

python scripts/construir_indice.py      # gera as fichas dos ativos e o índice RAG
python scripts/validar_anomalias.py     # reproduz as métricas da Sprint 3 e calibra as faixas de severidade
python scripts/treinar_classificador.py # treina o classificador de falhas
python scripts/avaliar_rag.py           # avalia a recuperação
python scripts/gerar_figuras.py        # (dev) diagramas e gráficos
python scripts/gerar_pdf.py            # (dev) PDF final
```

## Execução

```bash
streamlit run app/streamlit_app.py                       # interface web em http://localhost:8501
python -m forzy.cli "Como está o motor 5 nos últimos 7 dias?"   # uma pergunta
python -m forzy.cli --modo offline                      # conversa interativa
```

Variáveis de ambiente (ver `.env.example`): `FORZY_MODO`, `ANTHROPIC_API_KEY`, `FORZY_LLM_MODELO`,
`FORZY_DB_PATH`, `FORZY_RAG_TOP_K`, `FORZY_RAG_SCORE_MINIMO`.

## Testes

```bash
python -m pytest tests -q                 # 23 testes (13 cenários + componentes)
python scripts/executar_cenarios.py       # registra entrada, esperado e obtido em evidencias/cenarios.md
```

## Notebook de apoio (Google Colab)

`notebooks/Comprovacao_Sprint4_Colab.ipynb` (entregue com as saídas da execução) reexecuta o projeto e verifica as afirmações do PDF (dados, métricas, RAG,
cenários), sem chave de API. Inclui a comparação entre TF-IDF, embeddings multilíngues e busca híbrida. No Colab, execute
as células em ordem e envie `CS4 - Gen AI.zip` quando solicitado.

## Exemplos de perguntas

- "Como está o motor 5 nos últimos 7 dias?"
- "O motor 5 está com vibração alta. Qual é a falha provável?"
- "O que devo fazer no motor 5? Quais procedimentos de inspeção?"
- "Quando foi a última manutenção do motor 7?"
- "Quais motores têm mais anomalias nos últimos 30 dias?"
- "O que é LOTO?"

Períodos relativos ("últimos 7 dias", "hoje") são calculados a partir do **fim dos dados** (10/04/2026), não da data atual.

## Limitações principais

Dados e documentos sintéticos; classificador avaliado em dados do mesmo gerador (métricas otimistas); recuperação
lexical (TF-IDF) sem busca semântica; modo Claude implementado mas validado apenas com cliente simulado neste
ambiente. Detalhes e plano de evolução na seção 9 do PDF.
