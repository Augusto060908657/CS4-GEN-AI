"""Configuração central. Valores sobrescrevíveis por variáveis de ambiente (ver .env.example)."""
from __future__ import annotations
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

def _carregar_dotenv() -> None:
    """Carrega .env na raiz do projeto, se existir (sem depender de python-dotenv)."""
    arq = RAIZ / ".env"
    if not arq.exists():
        return
    for linha in arq.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))

_carregar_dotenv()

def _caminho(var: str, padrao: Path) -> Path:
    valor = os.environ.get(var)
    return Path(valor).expanduser().resolve() if valor else padrao

DB_PATH = _caminho("FORZY_DB_PATH", RAIZ / "dados" / "motor_anomalias.db")
BASELINES_PATH = _caminho("FORZY_BASELINES_PATH", RAIZ / "dados" / "baselines_por_motor.json")
MODELOS_DIR = _caminho("FORZY_MODELOS_DIR", RAIZ / "modelos")
DOCS_DIR = _caminho("FORZY_DOCS_DIR", RAIZ / "docs_tecnicos")
INDICE_DIR = _caminho("FORZY_INDICE_DIR", RAIZ / "indice_rag")

# Modo do assistente: "auto" (usa Claude se houver chave), "llm" (exige chave) ou "offline".
MODO = os.environ.get("FORZY_MODO", "auto").lower()
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
LLM_MODELO = os.environ.get("FORZY_LLM_MODELO", "claude-sonnet-5-5")
LLM_MAX_ITERACOES = int(os.environ.get("FORZY_LLM_MAX_ITERACOES", "6"))

SENSORES = ["rotacao_rpm", "vibracao_mm_s", "temperatura_c", "corrente_a", "pressao_bar"]
UNIDADES = {"rotacao_rpm": "rpm", "vibracao_mm_s": "mm/s", "temperatura_c": "°C",
            "corrente_a": "A", "pressao_bar": "bar"}
NOMES_SENSOR = {"rotacao_rpm": "rotação", "vibracao_mm_s": "vibração", "temperatura_c": "temperatura",
                "corrente_a": "corrente", "pressao_bar": "pressão"}

# Parâmetros do pipeline de anomalias (idênticos aos do notebook da Sprint 3)
JANELA_MOVEL = 6          # 6 leituras = 1 h
FRAC_TESTE = 0.25
LEITURAS_POR_DIA = 144

# Recuperação de contexto (RAG)
RAG_TOP_K = int(os.environ.get("FORZY_RAG_TOP_K", "3"))
RAG_SCORE_MINIMO = float(os.environ.get("FORZY_RAG_SCORE_MINIMO", "0.12"))
