"""Classificador de falhas (supervisionado, 4 classes). Só é acionado quando há alertas de anomalia."""
from __future__ import annotations
import warnings
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd
from . import config
from .anomalia import FEATURES, servico

MIN_ALERTAS_DIAGNOSTICO = 6   # menos que 1 h de leituras em alerta: evidência insuficiente
CONFIANCA_MINIMA = 0.55       # abaixo disso o diagnóstico é apresentado como inconclusivo

class ServicoClassificador:
    def __init__(self) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pacote = joblib.load(config.MODELOS_DIR / "classificador_falhas.joblib")
        self.modelo = pacote["modelo"]
        self.classes = list(self.modelo.classes_)

    def diagnosticar(self, motor_id: int, inicio=None, fim=None) -> dict:
        df = servico().serie(motor_id)
        if inicio is not None:
            df = df[df.timestamp >= pd.Timestamp(inicio)]
        if fim is not None:
            df = df[df.timestamp <= pd.Timestamp(fim)]
        alertas = df[df.alerta == 1]
        if len(alertas) < MIN_ALERTAS_DIAGNOSTICO:
            return {"diagnostico": None, "motivo": "poucos_alertas", "n_alertas": int(len(alertas))}
        proba = self.modelo.predict_proba(alertas[FEATURES]).mean(axis=0)
        ordem = np.argsort(-proba)
        dist = {self.classes[i]: round(float(proba[i]), 3) for i in ordem}
        top, conf = self.classes[ordem[0]], float(proba[ordem[0]])
        return {"diagnostico": top if conf >= CONFIANCA_MINIMA else None,
                "falha_mais_provavel": top, "confianca": round(conf, 3),
                "conclusivo": conf >= CONFIANCA_MINIMA, "distribuicao": dist,
                "n_alertas": int(len(alertas)),
                "motivo": None if conf >= CONFIANCA_MINIMA else "confianca_baixa"}

@lru_cache(maxsize=1)
def servico_classificador() -> ServicoClassificador:
    return ServicoClassificador()
