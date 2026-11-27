"""Serviço de detecção de anomalias: reaplica o pipeline da Sprint 3 aos artefatos treinados.

Pipeline (idêntico ao notebook treinamento_anomalias.ipynb):
  interpolação linear por motor -> z-score contra o baseline individual (baselines_por_motor.json)
  -> média móvel de 1 h e 1ª diferença do z-score -> StandardScaler -> IsolationForest.
O score é -score_samples (maior = mais anômalo); o alerta é score > -offset_ do modelo.
"""
from __future__ import annotations
import json
import warnings
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd
from . import config, dados

SENSORES = config.SENSORES
Z_COLS = [f"{c}_z" for c in SENSORES]
ROLL_COLS = [f"{c}_roll1h" for c in Z_COLS]
DIFF_COLS = [f"{c}_diff" for c in Z_COLS]
FEATURES = Z_COLS + ROLL_COLS + DIFF_COLS

class ServicoAnomalia:
    def __init__(self) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # aviso de versão do sklearn é tratado no requirements.txt
            self.modelo = joblib.load(config.MODELOS_DIR / "isolation_forest_anomalias.joblib")
            self.scaler = joblib.load(config.MODELOS_DIR / "scaler_anomalias.joblib")
        with open(config.BASELINES_PATH, encoding="utf-8") as f:
            self.baselines = json.load(f)
        self.limiar = float(-self.modelo.offset_)
        self.faixa_alta = None  # definido por calibrar_faixas()
        self._cache: dict[int, pd.DataFrame] = {}
        self._carregar_faixas()

    # ------------------------------------------------------------------ features
    def _features_motor(self, motor_id: int) -> pd.DataFrame:
        df = dados.leituras(motor_id).sort_values("timestamp").reset_index(drop=True)
        df[SENSORES] = df[SENSORES].interpolate(method="linear", limit_direction="both")
        b = self.baselines[str(int(motor_id))]
        media = np.array([b["media"][s] for s in SENSORES])
        desvio = np.array([b["desvio"][s] for s in SENSORES])
        z = (df[SENSORES].values - media) / desvio
        for i, c in enumerate(Z_COLS):
            df[c] = z[:, i]
        for c in Z_COLS:
            df[f"{c}_roll1h"] = df[c].rolling(config.JANELA_MOVEL, min_periods=1).mean()
            df[f"{c}_diff"] = df[c].diff().fillna(0)
        return df

    def serie(self, motor_id: int) -> pd.DataFrame:
        """Série completa do motor com score e alerta (cacheada)."""
        motor_id = int(motor_id)
        if motor_id not in self._cache:
            df = self._features_motor(motor_id)
            X = self.scaler.transform(df[FEATURES])
            df["score"] = -self.modelo.score_samples(X)
            df["alerta"] = (df["score"] > self.limiar).astype(int)
            self._cache[motor_id] = df
        return self._cache[motor_id]

    # ------------------------------------------------------------------ severidade
    def _carregar_faixas(self) -> None:
        """Faixa 'alta' = percentil 75 dos scores dos alertas no treino (calibrado em scripts/calibrar_faixas.py)."""
        arq = config.MODELOS_DIR / "faixas_severidade.json"
        if arq.exists():
            self.faixa_alta = float(json.loads(arq.read_text())["limiar_alto"])

    def severidade(self, score: float) -> str:
        if score <= self.limiar:
            return "baixo"
        if self.faixa_alta is not None and score >= self.faixa_alta:
            return "alto"
        return "médio"

    # ------------------------------------------------------------------ resumo
    def resumo(self, motor_id: int, inicio=None, fim=None) -> dict:
        df = self.serie(motor_id)
        if inicio is not None:
            df = df[df.timestamp >= pd.Timestamp(inicio)]
        if fim is not None:
            df = df[df.timestamp <= pd.Timestamp(fim)]
        if df.empty:
            return {"n_leituras": 0}
        alertas = df[df.alerta == 1]
        out = {
            "n_leituras": int(len(df)),
            "n_alertas": int(len(alertas)),
            "pct_alertas": round(100 * len(alertas) / len(df), 2),
            "score_medio": round(float(df.score.mean()), 4),
            "score_maximo": round(float(df.score.max()), 4),
            "limiar_alerta": round(self.limiar, 4),
            "severidade_pico": self.severidade(float(df.score.max())),
            "inicio": str(df.timestamp.min()), "fim": str(df.timestamp.max()),
        }
        if len(alertas):
            out["primeiro_alerta"] = str(alertas.timestamp.min())
            out["ultimo_alerta"] = str(alertas.timestamp.max())
            out["pct_alertas_persistentes"] = round(100 * self._pct_persistentes(df), 1)
            out["sensores_responsaveis"] = self.sensores_responsaveis(alertas, df)
        # tendência: 2ª metade vs 1ª metade do período
        if len(df) >= 12:
            meio = len(df) // 2
            a, b = df.iloc[:meio].alerta.mean(), df.iloc[meio:].alerta.mean()
            out["tendencia"] = ("piorando" if b > a + 0.05 else "melhorando" if b < a - 0.05 else "estável")
            out["pct_alertas_1a_metade"] = round(100 * a, 1)
            out["pct_alertas_2a_metade"] = round(100 * b, 1)
        return out

    @staticmethod
    def _pct_persistentes(df: pd.DataFrame) -> float:
        s = df.alerta.reset_index(drop=True)
        grupos = (s != s.shift()).cumsum()
        tam = s.groupby(grupos).transform("size") * s
        al = tam[s == 1]
        return float((al >= 3).mean()) if len(al) else 0.0

    def sensores_responsaveis(self, alertas: pd.DataFrame, df: pd.DataFrame, k: int = 2) -> list[dict]:
        """Sensores com maior desvio médio (|z|) nas leituras em alerta, mesma lógica da seção 8 do notebook."""
        z_medio = alertas[Z_COLS].mean()
        ordem = z_medio.abs().sort_values(ascending=False).index[:k]
        res = []
        for c in ordem:
            s = c[:-2]
            res.append({"sensor": s, "nome": config.NOMES_SENSOR[s], "z_medio": round(float(z_medio[c]), 2),
                        "direcao": "acima" if z_medio[c] > 0 else "abaixo",
                        "valor_medio": round(float(alertas[s].mean()), 2), "unidade": config.UNIDADES[s]})
        return res

    # ------------------------------------------------------------------ leitura pontual (proposta da Sprint 3, seção 11)
    def avaliar_leitura(self, motor_id: int, leitura: dict) -> dict:
        """Avalia uma leitura isolada informada pelo usuário. Sem histórico recente, média móvel = z e variação = 0."""
        b = self.baselines[str(int(motor_id))]
        z = np.array([(float(leitura[s]) - b["media"][s]) / b["desvio"][s] for s in SENSORES])
        x = np.concatenate([z, z, np.zeros(len(SENSORES))]).reshape(1, -1)
        score = float(-self.modelo.score_samples(self.scaler.transform(pd.DataFrame(x, columns=FEATURES)))[0])
        ordem = np.argsort(-np.abs(z))[:2]
        return {"score": round(score, 4), "alerta": bool(score > self.limiar), "severidade": self.severidade(score),
                "sensores_responsaveis": [{"sensor": SENSORES[i], "z": round(float(z[i]), 2)} for i in ordem],
                "aviso": "Leitura isolada: sem histórico recente, a confiança é menor que na avaliação de um período."}

@lru_cache(maxsize=1)
def servico() -> ServicoAnomalia:
    return ServicoAnomalia()
