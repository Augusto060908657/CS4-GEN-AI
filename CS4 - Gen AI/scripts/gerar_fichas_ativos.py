"""Gera uma ficha textual por motor (cadastro, baseline e manutenções) a partir do banco, para indexação no RAG."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from forzy import config, dados

saida = config.DOCS_DIR / "fichas_ativos"
saida.mkdir(parents=True, exist_ok=True)
baselines = json.loads(config.BASELINES_PATH.read_text(encoding="utf-8"))
for _, m in dados.motores().iterrows():
    mid = int(m.motor_id)
    b = baselines[str(mid)]
    ev = dados.eventos_manutencao(mid)
    linhas_ev = "\n".join(f"- {r.timestamp:%d/%m/%Y}: {r.tipo_evento}. {r.descricao}" for r in ev.itertuples()) or "- Nenhum evento registrado."
    linhas_b = "\n".join(f"- {config.NOMES_SENSOR[s].capitalize()}: média {b['media'][s]:.2f} {config.UNIDADES[s]}, desvio-padrão {b['desvio'][s]:.2f}" for s in config.SENSORES)
    md = f"""---
titulo: Ficha do motor {mid}
tipo_documento: ficha_ativo
motor_id: {mid}
falha: geral
simulado: true
---
# Ficha do ativo — Motor {mid}

> Ficha gerada automaticamente a partir do banco simulado motor_anomalias.db. Dados de cadastro simulados.

## Cadastro
Motor {mid}, fabricante {m.fabricante}, modelo {m.modelo}, potência nominal {m.potencia_kw} kW, instalado em {int(m.ano_instalacao)}, {m.planta}, criticidade {m.criticidade}.

## Baseline operacional
Média e desvio-padrão dos 3 primeiros dias de operação deste motor, usados para o z-score.
{linhas_b}

## Histórico de manutenção preventiva
{linhas_ev}
"""
    (saida / f"motor_{mid:02d}.md").write_text(md, encoding="utf-8")
print("fichas geradas:", len(list(saida.glob("*.md"))))
