"""Gera diagramas (Graphviz) e gráficos de evidência em evidencias/figuras/."""
import json, subprocess, sys
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, precision_recall_curve, roc_auc_score, average_precision_score
from forzy import anomalia, config, dados
F = raiz / "evidencias" / "figuras"; F.mkdir(parents=True, exist_ok=True)

# ---------- diagramas
ARQ = r'''digraph G { rankdir=TB; nodesep=0.35; fontname="Helvetica"; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, fillcolor="#EEF3FA", color="#4C72B0"];
 edge [fontname="Helvetica", fontsize=9, color="#555555"];
 U [label="Usuário\n(técnico / engenheiro)", fillcolor="#FFF4DD", color="#DD8452"];
 UI [label="Interface\nStreamlit / CLI\n(filtros: ativo, período)"];
 A [label="Assistente\n(orquestrador)\nmodo offline: regras + redator\nmodo LLM: Claude + tool use", fillcolor="#E4F4E8", color="#55A868"];
 subgraph cluster_f { label="Ferramentas (forzy/ferramentas.py)"; style=dashed; color="#999999"; fontsize=10;
   T1 [label="consultar_sensores\nhistorico_manutencao\nranking_motores"]; T2 [label="avaliar_anomalias\n(Isolation Forest)"]; T3 [label="diagnosticar_falha\n(Random Forest)"]; T4 [label="buscar_documentacao\n(RAG TF-IDF)"]; }
 DB [label="SQLite\nmotor_anomalias.db\n(somente leitura)", shape=cylinder, fillcolor="#F3E8F7", color="#8172B3"];
 M [label="Artefatos\n.joblib + baselines.json", shape=folder, fillcolor="#F3E8F7", color="#8172B3"];
 IDX [label="Índice RAG\nindice_tfidf.joblib", shape=folder, fillcolor="#F3E8F7", color="#8172B3"];
 D [label="docs_tecnicos/*.md\nPOPs, guias, glossário,\nfichas dos ativos", shape=note, fillcolor="#F3E8F7", color="#8172B3"];
 U -> UI [label="pergunta"]; UI -> A; A -> T1; A -> T2; A -> T3; A -> T4;
 T1 -> DB; T2 -> DB; T2 -> M; T3 -> M; T3 -> T2 [label="alertas", style=dashed]; T4 -> IDX; D -> IDX [label="indexação\n(offline)", style=dotted];
 A -> UI [label="resposta + fontes\n+ avisos", constraint=false]; }'''
(F / "arquitetura.dot").write_text(ARQ)
RAG = r'''digraph R { rankdir=TB; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, fillcolor="#EEF3FA", color="#4C72B0"]; edge [fontname="Helvetica", fontsize=9];
 subgraph cluster_i { label="Indexação (scripts/construir_indice.py)"; style=dashed; fontsize=10;
  d [label="Documentos .md\n+ front matter"]; c [label="Divisão por seção (##)\nlimite 900 car., sobreposição 150"]; v [label="TF-IDF\n1-2 gramas, sem acentos,\nstopwords PT"]; i [label="indice_tfidf.joblib\n115 trechos + metadados", shape=folder]; d -> c -> v -> i; }
 subgraph cluster_q { label="Consulta (tempo de execução)"; style=dashed; fontsize=10;
  q [label="Consulta\n(pergunta ou falha + sensores)", fillcolor="#FFF4DD"]; g [label="Porta de relevância\ncosseno ≥ 0,12 na base inteira"]; f [label="Filtros de metadados\nfalha · ativo · tipo"]; k [label="Top-k trechos\n(k=3; k=4 se falha conhecida)"]; q -> g -> f -> k; }
 i -> g [style=dotted]; r [label="Redator / Claude\nresposta ancorada\n+ fontes citadas", fillcolor="#E4F4E8"]; k -> r; g -> s [label="abaixo do limiar"]; s [label="“Não há informação\nsuficiente”", fillcolor="#FDE8E8"]; }'''
(F / "rag.dot").write_text(RAG)
for n in ("arquitetura", "rag"):
    subprocess.run(["dot", "-Tpng", "-Gdpi=170", str(F / f"{n}.dot"), "-o", str(F / f"{n}.png")], check=True)

# ---------- dados do detector
svc = anomalia.servico()
partes = []
for mid in dados.motores().motor_id:
    s = svc.serie(mid)[["motor_id", "timestamp", "score", "alerta"]].merge(dados.rotulos_ocultos(mid), on="timestamp")
    s["pos"] = np.arange(len(s)); s["n"] = len(s); partes.append(s)
d = pd.concat(partes, ignore_index=True)
te = d[d.pos >= d.n * (1 - config.FRAC_TESTE)]
m = json.loads((raiz / "evidencias" / "metricas_anomalias.json").read_text())

fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
cm = np.array(m["matriz_confusao"])
ax[0].imshow(cm, cmap="Blues"); ax[0].set_xticks([0, 1], ["Normal", "Anômalo"]); ax[0].set_yticks([0, 1], ["Normal", "Anômalo"])
for (i, j), v in np.ndenumerate(cm): ax[0].text(j, i, f"{v:,}".replace(",", "."), ha="center", va="center", color="white" if v > cm.max() / 2 else "black")
ax[0].set_title("Matriz de confusão (teste)"); ax[0].set_xlabel("Predito"); ax[0].set_ylabel("Real")
fpr, tpr, _ = roc_curve(te.anomalia_real, te.score); ax[1].plot(fpr, tpr); ax[1].plot([0, 1], [0, 1], "k--", lw=.7)
ax[1].set_title(f"ROC (AUC = {roc_auc_score(te.anomalia_real, te.score):.3f})"); ax[1].set_xlabel("Falso positivo"); ax[1].set_ylabel("Verdadeiro positivo")
p, r, _ = precision_recall_curve(te.anomalia_real, te.score); ax[2].plot(r, p)
ax[2].set_title(f"Precisão × Recall (AP = {average_precision_score(te.anomalia_real, te.score):.3f})"); ax[2].set_xlabel("Recall"); ax[2].set_ylabel("Precisão")
plt.tight_layout(); plt.savefig(F / "anomalias_metricas.png", dpi=150); plt.close()

# classificador
c = json.loads((raiz / "evidencias" / "metricas_classificador.json").read_text())
cm = np.array(c["matriz_confusao_rf"]); nomes = [x.replace(" ", "\n") for x in c["classes"]]
fig, ax = plt.subplots(figsize=(5.6, 4.6)); ax.imshow(cm, cmap="Greens")
ax.set_xticks(range(4), nomes, fontsize=8); ax.set_yticks(range(4), nomes, fontsize=8)
for (i, j), v in np.ndenumerate(cm): ax.text(j, i, f"{v:,}".replace(",", "."), ha="center", va="center", color="white" if v > cm.max() / 2 else "black")
ax.set_title("Classificador de falhas — matriz de confusão (teste)"); ax.set_xlabel("Predito"); ax.set_ylabel("Real")
plt.tight_layout(); plt.savefig(F / "classificador_confusao.png", dpi=150); plt.close()

# série do motor 5, 30 dias
ser = svc.serie(5); ser = ser.merge(dados.rotulos_ocultos(5), on="timestamp"); ser = ser[ser.timestamp >= ser.timestamp.max() - pd.Timedelta(days=30)]
fig, ax = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
ax[0].plot(ser.timestamp, ser.vibracao_mm_s, lw=.6, label="vibração (mm/s)"); ax[0].plot(ser.timestamp, ser.rotacao_rpm / 400, lw=.6, label="rotação (rpm/400)"); ax[0].legend(fontsize=8); ax[0].set_ylabel("sensores")
ax[1].plot(ser.timestamp, ser.score, color="#55A868", lw=.7); ax[1].axhline(svc.limiar, color="r", ls="--", lw=.8, label="limiar de alerta"); ax[1].axhline(svc.faixa_alta, color="orange", ls=":", lw=.8, label="faixa alta"); ax[1].legend(fontsize=8); ax[1].set_ylabel("score")
ax[2].fill_between(ser.timestamp, 0, ser.anomalia_real, color="red", alpha=.35, step="pre", label="anomalia real (gabarito)"); ax[2].fill_between(ser.timestamp, 0, ser.alerta, color="k", alpha=.3, step="pre", label="alerta do modelo"); ax[2].legend(fontsize=8, loc="upper left")
ax[0].set_title("Motor 5 — últimos 30 dias: sensores, score e alertas"); plt.tight_layout(); plt.savefig(F / "motor5_serie.png", dpi=150); plt.close()

# RAG
rg = json.loads((raiz / "evidencias" / "metricas_rag.json").read_text())
fig, ax = plt.subplots(figsize=(5.5, 3.2)); v = [rg["hit_at_1"], rg["hit_at_3"], rg["abstencao_correta"]]
ax.bar(["hit@1", "hit@3", "abstenção\ncorreta"], v, color=["#4C72B0", "#4C72B0", "#C44E52"]); ax.set_ylim(0, 1.05)
for i, x in enumerate(v): ax.text(i, x + .02, f"{x:.0%}", ha="center")
ax.set_title("Avaliação da recuperação (RAG)"); plt.tight_layout(); plt.savefig(F / "rag_metricas.png", dpi=150); plt.close()
print(sorted(p.name for p in F.glob("*.png")))
