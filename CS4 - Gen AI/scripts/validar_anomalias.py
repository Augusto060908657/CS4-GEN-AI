"""Reproduz as métricas da Sprint 3 usando o serviço de produção (valida a integração dos artefatos).
Saída: evidencias/metricas_anomalias.json e evidencias/faixas (calibração)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np, pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix
from forzy import anomalia, config, dados

svc = anomalia.servico()
partes = []
for mid in dados.motores().motor_id:
    s = svc.serie(mid)[["motor_id", "timestamp", "score", "alerta"]].copy()
    rot = dados.rotulos_ocultos(mid)
    s = s.merge(rot, on="timestamp")
    s["pos"] = np.arange(len(s)); s["n"] = len(s)
    partes.append(s)
d = pd.concat(partes, ignore_index=True)
teste = d[d.pos >= d.n * (1 - config.FRAC_TESTE)]
treino = d[d.pos < d.n * (1 - config.FRAC_TESTE)]
y, p, sc = teste.anomalia_real, teste.alerta, teste.score
m = {"n_teste": int(len(teste)), "limiar_alerta": svc.limiar,
     "precisao": precision_score(y, p), "recall": recall_score(y, p), "f1": f1_score(y, p),
     "roc_auc": roc_auc_score(y, sc), "pr_auc": average_precision_score(y, sc),
     "matriz_confusao": confusion_matrix(y, p).tolist()}
# calibração das faixas de severidade: percentil 75 dos scores dos alertas no TREINO (sem usar rótulos)
alto = float(np.percentile(treino[treino.alerta == 1].score, 75))
(config.MODELOS_DIR / "faixas_severidade.json").write_text(json.dumps(
    {"limiar_alerta": svc.limiar, "limiar_alto": alto,
     "criterio": "limiar_alto = percentil 75 dos scores dos alertas do conjunto de treino"}, indent=1))
svc.faixa_alta = alto
# validação das faixas contra a severidade simulada (apenas avaliação)
teste = teste.copy(); teste["faixa"] = teste.score.map(svc.severidade)
m["limiar_alto"] = alto
m["severidade_real_media_por_faixa"] = teste.groupby("faixa").severidade_pct.mean().round(1).to_dict()
m["n_por_faixa"] = teste.faixa.value_counts().to_dict()
Path(config.RAIZ / "evidencias").mkdir(exist_ok=True)
(config.RAIZ / "evidencias" / "metricas_anomalias.json").write_text(json.dumps(m, indent=1, default=float))
print(json.dumps(m, indent=1, default=float))
