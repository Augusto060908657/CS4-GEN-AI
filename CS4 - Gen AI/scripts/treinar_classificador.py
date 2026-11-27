"""Treina o classificador de falhas (4 classes) sobre as mesmas features do detector de anomalias.
Divisão temporal idêntica à da Sprint 3 (últimos 25% de cada motor para teste)."""
import json, sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import joblib, numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from forzy import anomalia, config, dados

SEED = 42
svc = anomalia.servico()
partes = []
for mid in dados.motores().motor_id:
    s = svc.serie(mid).merge(dados.rotulos_ocultos(mid), on="timestamp")
    s["pos"] = np.arange(len(s)); s["n"] = len(s)
    partes.append(s)
d = pd.concat(partes, ignore_index=True)
d["conjunto"] = np.where(d.pos < d.n * (1 - config.FRAC_TESTE), "treino", "teste")

# Alvo: tipo_falha_real, apenas em leituras com anomalia confirmada (severidade >= 35%).
base = d[(d.anomalia_real == 1) & d.tipo_falha_real.notna()]
tr, te = base[base.conjunto == "treino"], base[base.conjunto == "teste"]
print(f"treino={len(tr)}  teste={len(te)}")
print(te.tipo_falha_real.value_counts().to_dict())

modelos = {
    "Baseline (classe majoritária)": DummyClassifier(strategy="most_frequent"),
    "Regressão logística": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")),
    "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=3, class_weight="balanced",
                                            n_jobs=-1, random_state=SEED),
}
res = {}
for nome, m in modelos.items():
    m.fit(tr[anomalia.FEATURES], tr.tipo_falha_real)
    p = m.predict(te[anomalia.FEATURES])
    res[nome] = {"acuracia": accuracy_score(te.tipo_falha_real, p),
                 "f1_macro": f1_score(te.tipo_falha_real, p, average="macro")}
    print(nome, res[nome])

rf = modelos["Random Forest"]
pred = rf.predict(te[anomalia.FEATURES])
classes = list(rf.classes_)
rel = classification_report(te.tipo_falha_real, pred, output_dict=True, zero_division=0)
cm = confusion_matrix(te.tipo_falha_real, pred, labels=classes)
imp = dict(sorted(zip(anomalia.FEATURES, rf.feature_importances_.round(4).tolist()), key=lambda x: -x[1])[:8])

# Avaliação ponta a ponta: leituras em ALERTA do detector (teste) cuja falha real é conhecida,
# incluindo severidades baixas (< 35%), onde a assinatura ainda é fraca.
fluxo = d[(d.conjunto == "teste") & (d.alerta == 1) & d.tipo_falha_real.notna()]
acc_fluxo = accuracy_score(fluxo.tipo_falha_real, rf.predict(fluxo[anomalia.FEATURES]))

metricas = {"n_treino": int(len(tr)), "n_teste": int(len(te)), "classes": classes,
            "comparacao_modelos": res, "relatorio_rf": rel, "matriz_confusao_rf": cm.tolist(),
            "importancia_top8": imp, "acuracia_leituras_em_alerta_teste": acc_fluxo,
            "n_leituras_em_alerta_teste": int(len(fluxo))}
(config.RAIZ / "evidencias" / "metricas_classificador.json").write_text(json.dumps(metricas, indent=1, default=float, ensure_ascii=False))
joblib.dump({"modelo": rf, "features": anomalia.FEATURES, "sklearn": __import__("sklearn").__version__},
            config.MODELOS_DIR / "classificador_falhas.joblib", compress=3)
print(json.dumps(metricas, indent=1, default=float, ensure_ascii=False)[:2500])
