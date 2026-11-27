"""Tipos compartilhados e utilitários de formatação."""
from __future__ import annotations
from dataclasses import dataclass, field
import pandas as pd

AVISO_PROFISSIONAL = ("**Importante:** este resultado apoia a investigação e a priorização. A avaliação do equipamento, "
                      "a decisão de intervir ou desligar e a execução de qualquer procedimento cabem ao técnico ou engenheiro "
                      "responsável, com bloqueio e etiquetagem (LOTO) e profissional habilitado.")
AVISO_SIMULADO = "_Base de dados e documentação técnica simuladas (demonstração acadêmica)._"

@dataclass
class Contexto:
    """Estado da conversa e filtros definidos na interface (ativo e período)."""
    motor_id: int | None = None
    inicio: pd.Timestamp | None = None
    fim: pd.Timestamp | None = None

@dataclass
class Resposta:
    texto: str
    status: str                       # ok | esclarecimento | sem_dados | fora_escopo | erro
    fontes: list[str] = field(default_factory=list)
    ferramentas: list[dict] = field(default_factory=list)   # trilha: nome, entrada, resumo
    modo: str = "offline"
    contexto: Contexto | None = None

def br(x, casas: int = 1) -> str:
    """Número no formato pt-BR."""
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def dh(ts) -> str:
    return pd.Timestamp(ts).strftime("%d/%m/%Y %H:%M")

def d(ts) -> str:
    return pd.Timestamp(ts).strftime("%d/%m/%Y")
