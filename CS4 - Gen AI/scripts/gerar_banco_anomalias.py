"""
Gerador do banco motor_anomalias.db - Sprint 3
Base estendida a partir da lógica da Sprint 2 (motor.db), com maior realismo:
- ruído autocorrelacionado (AR(1)) por sensor, em vez de gaussiano independente
- deriva lenta de calibração (drift), resetada em eventos de manutenção
- sazonalidade diária (ciclo térmico) e tendência sazonal lenta
- 5º sensor: pressão de lubrificação (bar)
- janelas de degradação gradual (não apenas patamares), com 4 tipos de falha
- dados faltantes (dropout) e outliers pontuais (glitches de sensor) não relacionados a falha real
- rótulo de severidade contínuo (severidade_pct) e rótulo binário oculto (anomalia_real),
  mantidos separados dos dados de treino para permitir uso em detecção NÃO supervisionada
  (servem apenas para validação/avaliação do modelo, não como feature de entrada)

Reprodutível: numpy.random.default_rng(101)
"""

import sqlite3
import os
import numpy as np
import pandas as pd
from scipy.signal import lfilter

rng = np.random.default_rng(101)

DB_PATH = "motor_anomalias.db"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

# ---------------------------------------------------------------------------
# Configuração geral
# ---------------------------------------------------------------------------
N_MOTORES = 25
DIAS = 100
INTERVALO_MIN = 10                      # 1 leitura a cada 10 minutos
N_LEITURAS = int(DIAS * 24 * 60 / INTERVALO_MIN)   # 14400 por motor
INICIO = pd.Timestamp("2026-01-01 00:00:00")
timestamps = INICIO + pd.to_timedelta(np.arange(N_LEITURAS) * INTERVALO_MIN, unit="m")

FABRICANTES = [("WEG", ["W22", "W21"]), ("Siemens", ["1LE0", "1LA7"]),
               ("ABB", ["M3BP", "M2BAX"]), ("Toshiba", ["EQP-Global", "TIKB"])]
PLANTAS = ["Planta Norte", "Planta Sul", "Planta Leste"]
CRITICIDADES = ["Alta", "Média", "Baixa"]

TIPOS_FALHA = {
    1: "Desbalanceamento",
    2: "Superaquecimento",
    3: "Falha mecânica",
    4: "Vazamento de pressão",
}

def ar1_noise(n, sigma, phi, rng):
    """Ruído autocorrelacionado AR(1) estacionário com desvio padrão ~sigma."""
    white = rng.normal(0, 1, size=n)
    b = [sigma * np.sqrt(1 - phi**2)]
    a = [1, -phi]
    return lfilter(b, a, white)

def ramp_shape(n, rng):
    """Formato de rampa de degradação (não-linear, com leve ruído), 0 -> 1."""
    t = np.linspace(0, 1, n)
    # rampa suavizada tipo sigmoide, mais realista que linear puro
    curva = 1 / (1 + np.exp(-8 * (t - 0.55)))
    curva = (curva - curva.min()) / (curva.max() - curva.min())
    curva += rng.normal(0, 0.02, size=n)
    return np.clip(curva, 0, 1)

# ---------------------------------------------------------------------------
# Tabela motores
# ---------------------------------------------------------------------------
motores_rows = []
nominais = {}
for motor_id in range(1, N_MOTORES + 1):
    fab, modelos = FABRICANTES[rng.integers(0, len(FABRICANTES))]
    modelo = modelos[rng.integers(0, len(modelos))]
    potencia = round(rng.uniform(7.5, 22.0), 1)
    ano = int(rng.integers(2018, 2026))
    planta = PLANTAS[rng.integers(0, len(PLANTAS))]
    criticidade = CRITICIDADES[rng.integers(0, len(CRITICIDADES))]
    motores_rows.append((motor_id, fab, modelo, potencia, ano, planta, criticidade))

    nominais[motor_id] = dict(
        rot=rng.uniform(1700, 1850),
        vib=rng.uniform(1.5, 3.0),
        temp=rng.uniform(60, 75),
        corr=rng.uniform(10, 14),
        pres=rng.uniform(4.0, 6.0),
    )

motores_df = pd.DataFrame(motores_rows, columns=[
    "motor_id", "fabricante", "modelo", "potencia_kw", "ano_instalacao", "planta", "criticidade"
])

# ---------------------------------------------------------------------------
# Geração das leituras, motor a motor
# ---------------------------------------------------------------------------
leituras_frames = []
eventos_rows = []
evento_id = 1

for motor_id in range(1, N_MOTORES + 1):
    nom = nominais[motor_id]
    n = N_LEITURAS

    # --- ruído autocorrelacionado por sensor ---
    rot_noise = ar1_noise(n, sigma=6.0, phi=0.85, rng=rng)
    vib_noise = ar1_noise(n, sigma=0.25, phi=0.80, rng=rng)
    temp_noise = ar1_noise(n, sigma=1.0, phi=0.90, rng=rng)
    corr_noise = ar1_noise(n, sigma=0.4, phi=0.85, rng=rng)
    pres_noise = ar1_noise(n, sigma=0.15, phi=0.85, rng=rng)

    # --- sazonalidade diária (temperatura) e tendência sazonal lenta ---
    minutos = np.arange(n) * INTERVALO_MIN
    ciclo_diario = 2.5 * np.sin(2 * np.pi * minutos / (24 * 60) - np.pi / 2)
    ciclo_lento = 1.5 * np.sin(2 * np.pi * minutos / (30 * 24 * 60))  # ~mensal, carga da planta
    corr_sazonal = 0.6 * np.sin(2 * np.pi * minutos / (24 * 60) - np.pi / 3)

    # --- eventos de manutenção (a cada 25-42 dias, resetam deriva) ---
    manutencao_flag = np.zeros(n, dtype=int)
    t = int(rng.integers(20, 35) * 24 * 60 / INTERVALO_MIN)
    manut_idx = []
    while t < n:
        manut_idx.append(t)
        manutencao_flag[t] = 1
        eventos_rows.append((evento_id, motor_id, str(timestamps[t]), "Manutenção preventiva",
                              "Revisão programada, recalibração de sensores"))
        evento_id += 1
        t += int(rng.integers(25, 42) * 24 * 60 / INTERVALO_MIN)

    # --- deriva lenta de calibração (drift), resetada nas manutenções ---
    def drift_com_reset(n, passo_std, manut_idx, rng):
        passos = rng.normal(0, passo_std, size=n)
        drift = np.cumsum(passos)
        offset = 0.0
        drift_ajustado = drift.copy()
        idx_ordenado = sorted(manut_idx)
        for idx in idx_ordenado:
            offset = drift[idx]
            drift_ajustado[idx:] -= offset
            drift = drift_ajustado.copy()
        return drift_ajustado

    rot_drift = drift_com_reset(n, 0.03, manut_idx, rng)
    vib_drift = drift_com_reset(n, 0.001, manut_idx, rng)
    temp_drift = drift_com_reset(n, 0.004, manut_idx, rng)

    # --- janelas de degradação (falha gradual) ---
    severidade = np.zeros(n)
    tipo_falha_real = np.full(n, None, dtype=object)
    n_janelas = int(rng.integers(4, 10))

    pontos_ocupados = np.zeros(n, dtype=bool)
    tentativas = 0
    janelas_geradas = 0
    while janelas_geradas < n_janelas and tentativas < 60:
        tentativas += 1
        dur_horas = rng.uniform(6, 120)  # 6h a 5 dias
        dur = int(dur_horas * 60 / INTERVALO_MIN)
        inicio_idx = int(rng.integers(0, max(1, n - dur - 1)))
        fim_idx = inicio_idx + dur
        if fim_idx >= n:
            continue
        # evita sobreposição direta com outra janela
        if pontos_ocupados[inicio_idx:fim_idx].any():
            continue

        tipo = int(rng.integers(1, 5))
        curva = ramp_shape(dur, rng)

        # se cair uma manutenção durante a janela, a falha é corrigida (curva cai a 0 após o reparo)
        manut_na_janela = [m for m in manut_idx if inicio_idx < m < fim_idx]
        if manut_na_janela:
            corte = min(manut_na_janela) - inicio_idx
            curva[corte:] = 0.0

        severidade[inicio_idx:fim_idx] = np.maximum(severidade[inicio_idx:fim_idx], curva)
        for i in range(inicio_idx, fim_idx):
            if curva[i - inicio_idx] > 0.05:
                tipo_falha_real[i] = TIPOS_FALHA[tipo]

        # aplica efeito característico do tipo de falha, proporcional à severidade
        if tipo == 1:  # Desbalanceamento
            amp_vib = rng.uniform(4, 8)
            vib_noise[inicio_idx:fim_idx] += curva * amp_vib
            rot_noise[inicio_idx:fim_idx] *= (1 + curva * 1.5)
        elif tipo == 2:  # Superaquecimento
            amp_temp = rng.uniform(15, 30)
            amp_corr = rng.uniform(2, 4)
            temp_noise[inicio_idx:fim_idx] += curva * amp_temp
            corr_noise[inicio_idx:fim_idx] += curva * amp_corr
        elif tipo == 3:  # Falha mecânica
            amp_rot = rng.uniform(200, 400)
            amp_vib = rng.uniform(3, 6)
            amp_corr = rng.uniform(1.5, 3)
            rot_noise[inicio_idx:fim_idx] -= curva * amp_rot
            vib_noise[inicio_idx:fim_idx] += curva * amp_vib
            corr_noise[inicio_idx:fim_idx] += curva * amp_corr
        elif tipo == 4:  # Vazamento de pressão
            amp_pres = rng.uniform(1.5, 3.5)
            amp_vib = rng.uniform(1, 2)
            amp_corr = rng.uniform(0.5, 1)
            pres_noise[inicio_idx:fim_idx] -= curva * amp_pres
            vib_noise[inicio_idx:fim_idx] += curva * amp_vib
            corr_noise[inicio_idx:fim_idx] += curva * amp_corr

        pontos_ocupados[inicio_idx:fim_idx] = True
        janelas_geradas += 1

    # --- composição final dos sensores ---
    rotacao = nom["rot"] + rot_noise + rot_drift
    vibracao = np.clip(nom["vib"] + vib_noise + vib_drift, 0, None)
    temperatura = nom["temp"] + temp_noise + temp_drift + ciclo_diario + ciclo_lento
    corrente = np.clip(nom["corr"] + corr_noise + corr_sazonal, 0, None)
    pressao = np.clip(nom["pres"] + pres_noise, 0, None)

    # --- outliers pontuais (glitches de sensor, não são falha real) ---
    for arr, escala in [(rotacao, 60), (vibracao, 2.5), (temperatura, 8), (corrente, 3), (pressao, 1.2)]:
        n_glitch = int(n * 0.0006)
        idx_glitch = rng.choice(n, size=n_glitch, replace=False)
        sinais = rng.choice([-1, 1], size=n_glitch)
        arr[idx_glitch] += sinais * rng.uniform(5, 12, size=n_glitch) * (escala / 10)

    vibracao = np.clip(vibracao, 0.05, None)
    pressao = np.clip(pressao, 0.1, None)
    corrente = np.clip(corrente, 0.5, None)

    df = pd.DataFrame({
        "motor_id": motor_id,
        "timestamp": timestamps,
        "rotacao_rpm": np.round(rotacao, 2),
        "vibracao_mm_s": np.round(vibracao, 3),
        "temperatura_c": np.round(temperatura, 2),
        "corrente_a": np.round(corrente, 3),
        "pressao_bar": np.round(pressao, 3),
        "severidade_pct": np.round(severidade * 100, 2),
        "anomalia_real": (severidade >= 0.35).astype(int),
        "tipo_falha_real": tipo_falha_real,
        "evento_manutencao": manutencao_flag,
    })

    # --- dados faltantes (dropout aleatório em cada sensor) ---
    for col in ["rotacao_rpm", "vibracao_mm_s", "temperatura_c", "corrente_a", "pressao_bar"]:
        idx_nan = rng.choice(n, size=int(n * 0.0025), replace=False)
        df.loc[idx_nan, col] = np.nan

    # --- uma falha de comunicação prolongada em 2 motores aleatórios ---
    if motor_id in (rng.choice(np.arange(1, N_MOTORES + 1), size=2, replace=False)):
        gap_dur = int(rng.integers(6, 14) * 60 / INTERVALO_MIN)  # 6-14h
        gap_start = int(rng.integers(0, n - gap_dur))
        df.loc[gap_start:gap_start + gap_dur,
               ["rotacao_rpm", "vibracao_mm_s", "temperatura_c", "corrente_a", "pressao_bar"]] = np.nan

    leituras_frames.append(df)

leituras_df = pd.concat(leituras_frames, ignore_index=True)
eventos_df = pd.DataFrame(eventos_rows, columns=["evento_id", "motor_id", "timestamp", "tipo_evento", "descricao"])

# ---------------------------------------------------------------------------
# Persistência no SQLite
# ---------------------------------------------------------------------------
conn = sqlite3.connect(DB_PATH)

motores_df.to_sql("motores", conn, index=False, if_exists="replace")
eventos_df.to_sql("eventos_manutencao", conn, index=False, if_exists="replace")
leituras_df.to_sql("leituras", conn, index=False, if_exists="replace")

cur = conn.cursor()
cur.execute("CREATE INDEX idx_leituras_motor ON leituras (motor_id, timestamp);")
cur.execute("CREATE INDEX idx_eventos_motor ON eventos_manutencao (motor_id, timestamp);")
conn.commit()

# ---------------------------------------------------------------------------
# Resumo para conferência
# ---------------------------------------------------------------------------
print("Linhas em 'leituras':", len(leituras_df))
print("Motores:", leituras_df.motor_id.nunique())
print("Eventos de manutenção:", len(eventos_df))
print("Proporção anomalia_real=1: {:.2%}".format(leituras_df.anomalia_real.mean()))
print(leituras_df.tipo_falha_real.value_counts(dropna=True))
print("NaNs por coluna:\n", leituras_df.isna().sum())

conn.close()
print("\nBanco gerado em:", os.path.abspath(DB_PATH))
