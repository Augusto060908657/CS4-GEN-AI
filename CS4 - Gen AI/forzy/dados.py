"""Acesso de leitura ao banco SQLite (motores, leituras, eventos de manutenção)."""
from __future__ import annotations
import sqlite3
from contextlib import contextmanager
import pandas as pd
from . import config

@contextmanager
def conexao():
    # Abre em modo somente leitura: o assistente nunca altera o banco.
    con = sqlite3.connect(f"file:{config.DB_PATH}?mode=ro", uri=True)
    try:
        yield con
    finally:
        con.close()

def motores() -> pd.DataFrame:
    with conexao() as con:
        return pd.read_sql("SELECT * FROM motores ORDER BY motor_id", con)

def motor(motor_id: int) -> dict | None:
    with conexao() as con:
        df = pd.read_sql("SELECT * FROM motores WHERE motor_id = ?", con, params=(int(motor_id),))
    return df.iloc[0].to_dict() if len(df) else None

def intervalo_disponivel() -> tuple[pd.Timestamp, pd.Timestamp]:
    with conexao() as con:
        a, b = con.execute("SELECT MIN(timestamp), MAX(timestamp) FROM leituras").fetchone()
    return pd.Timestamp(a), pd.Timestamp(b)

def leituras(motor_id: int, inicio=None, fim=None) -> pd.DataFrame:
    sql = ("SELECT motor_id, timestamp, rotacao_rpm, vibracao_mm_s, temperatura_c, corrente_a, "
           "pressao_bar, evento_manutencao FROM leituras WHERE motor_id = ?")
    params: list = [int(motor_id)]
    if inicio is not None:
        sql += " AND timestamp >= ?"; params.append(str(pd.Timestamp(inicio)))
    if fim is not None:
        sql += " AND timestamp <= ?"; params.append(str(pd.Timestamp(fim)))
    sql += " ORDER BY timestamp"
    with conexao() as con:
        return pd.read_sql(sql, con, params=params, parse_dates=["timestamp"])

def eventos_manutencao(motor_id: int, inicio=None, fim=None) -> pd.DataFrame:
    sql = "SELECT * FROM eventos_manutencao WHERE motor_id = ?"
    params: list = [int(motor_id)]
    if inicio is not None:
        sql += " AND timestamp >= ?"; params.append(str(pd.Timestamp(inicio)))
    if fim is not None:
        sql += " AND timestamp <= ?"; params.append(str(pd.Timestamp(fim)))
    sql += " ORDER BY timestamp"
    with conexao() as con:
        return pd.read_sql(sql, con, params=params, parse_dates=["timestamp"])

def rotulos_ocultos(motor_id: int, inicio=None, fim=None) -> pd.DataFrame:
    """Gabarito simulado. Usado SOMENTE em avaliação/testes; nunca exposto ao assistente."""
    sql = ("SELECT timestamp, severidade_pct, anomalia_real, tipo_falha_real FROM leituras "
           "WHERE motor_id = ?")
    params: list = [int(motor_id)]
    if inicio is not None:
        sql += " AND timestamp >= ?"; params.append(str(pd.Timestamp(inicio)))
    if fim is not None:
        sql += " AND timestamp <= ?"; params.append(str(pd.Timestamp(fim)))
    with conexao() as con:
        return pd.read_sql(sql + " ORDER BY timestamp", con, params=params, parse_dates=["timestamp"])
