"""Interpretador de perguntas (modo offline): extrai motor, período, sensores, falha e intenções por regras.
Também é usado no modo LLM apenas para detectar pedidos de ação de risco (aviso de segurança)."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
import pandas as pd
from .rag import sem_acentos

MESES = {"janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6, "julho": 7, "agosto": 8,
         "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}
SENSOR_KW = {"rotacao_rpm": ["rotacao", "rpm", "velocidade do eixo"], "vibracao_mm_s": ["vibracao", "vibrando", "vibra"],
             "temperatura_c": ["temperatura", "aquecimento", "aquecendo", "esquentando", "quente"],
             "corrente_a": ["corrente", "amperagem"], "pressao_bar": ["pressao", "oleo", "lubrificacao"]}
FALHA_KW = {"Desbalanceamento": ["desbalanceamento", "desbalanceado", "balanceamento"],
            "Superaquecimento": ["superaquecimento", "superaquecendo", "sobreaquecimento"],
            "Falha mecânica": ["falha mecanica", "rolamento", "mancal", "travamento"],
            "Vazamento de pressão": ["vazamento", "vazando", "perda de pressao", "queda de pressao", "pressao baixa"]}
INTENCOES = {
    "ranking": ["ranking", "quais motores", "quais os motores", "piores motores", "mais anomalias", "mais alertas",
                "maior numero de", "motores com mais", "motor com mais", "mais problemas", "motores mais criticos"],
    "manutencao": ["manutencao", "revisao", "preventiva", "reparo", "calibracao"],
    "anomalia": ["anomalia", "anomalo", "anormal", "alerta", "fora do padrao", "desvio", "estranho", "comportamento",
                 "score", "fora do normal", "piorando", "tendencia"],
    "falha": ["falha", "diagnostico", "defeito", "problema", "causa", "o que esta acontecendo", "o que ha de errado", "diagnosticar"],
    "sensores": ["sensor", "leitura", "leituras", "valores", "media", "maxima", "minima"],
    "procedimento": ["como fazer", "como resolver", "como corrigir", "como tratar", "como proceder", "como investigar",
                     "como inspecionar", "como verificar", "procedimento", "o que fazer", "acao", "acoes", "solucao", "troubleshooting", "inspecao",
                     "inspecionar", "verificar", "resolver", "corrigir", "recomend", "passo a passo", "pop"],
    "conceito": ["o que e", "o que significa", "para que serve", "explique", "defina", "escalonamento", "loto", "severidade",
                 "periodicidade", "intervalo", "frequencia", "faixa nominal", "faixas nominais", "o que inclui", "z-score", "isolation forest"],
}
ACAO_RISCO = ["desligar", "parar o motor", "parar motor", "religar", "abrir o motor", "desmontar", "trocar", "substituir",
              "consertar", "reparar", "liberar", "ignorar o alerta", "manter ligado", "continuar operando", "pode operar",
              "posso operar", "posso continuar"]
ADJ_DESVIO = ["alta", "alto", "altas", "altos", "baixa", "baixo", "elevad", "subindo", "caindo", "anormal", "estranh", "excessiv",
              "acima", "abaixo", "oscil", "instavel", "problema"]
DOMINIO = ["motor", "sensor", "manutencao", "falha", "anomalia", "vibracao", "temperatura", "corrente", "pressao",
           "rotacao", "mancal", "rolamento", "lubrificacao", "baseline", "equipamento", "ativo", "planta", "alerta"]

@dataclass
class Interpretacao:
    texto: str
    motores: list[int] = field(default_factory=list)
    inicio: pd.Timestamp | None = None
    fim: pd.Timestamp | None = None
    periodo_explicito: bool = False
    descricao_periodo: str = ""
    erro_periodo: str | None = None
    sensores: list[str] = field(default_factory=list)
    falha: str | None = None
    intencoes: list[str] = field(default_factory=list)
    acao_risco: bool = False
    em_dominio: bool = False
    referencia_anaforica: bool = False   # "dele", "esse motor"...
    descreve_desvio: bool = False        # "vibração alta", "temperatura subindo"...

def _tem(n: str, kws: list[str]) -> bool:
    """Palavra-chave no início de palavra (evita 'revisao' casar dentro de 'previsao')."""
    return any(re.search(r"\b" + re.escape(k.strip()), n) for k in kws)

def _norm(t: str) -> str:
    return sem_acentos(t.lower())

def _extrair_motores(n: str) -> list[int]:
    ids = []
    for m in re.finditer(r"\bmotor(?:es)?\s*(?:n[o\.]*\s*)?#?\s*(\d{1,3})(?:\s*(?:,|e|ou)\s*(?:o\s*)?(?:motor\s*)?#?(\d{1,3}))?", n):
        for g in m.groups():
            if g and int(g) not in ids:
                ids.append(int(g))
    for m in re.finditer(r"\bm#?(\d{1,2})\b", n):
        if int(m.group(1)) not in ids:
            ids.append(int(m.group(1)))
    return ids

def _data_br(s: str, ano_padrao: int) -> pd.Timestamp | None:
    m = re.match(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?$", s)
    if m:
        d, mo, a = int(m.group(1)), int(m.group(2)), m.group(3)
        a = int(a) + (2000 if a and len(a) == 2 else 0) if a else ano_padrao
        try:
            return pd.Timestamp(year=a, month=mo, day=d)
        except ValueError:
            return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})$", s)
    if m:
        try:
            return pd.Timestamp(s)
        except ValueError:
            return None
    return None

def interpretar_periodo(n: str, ref_fim: pd.Timestamp, ano: int) -> tuple:
    """Retorna (inicio, fim, descricao, explicito, erro). Datas sem hora cobrem o dia inteiro."""
    fim_dia = lambda d: d + pd.Timedelta(hours=23, minutes=50)
    # intervalo de datas
    datas = re.findall(r"\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{4}-\d{2}-\d{2}", n)
    if datas:
        ts = [_data_br(d, ano) for d in datas]
        if any(t is None for t in ts):
            return None, None, "", True, "Não consegui interpretar a data informada."
        ini = min(ts); fim = fim_dia(max(ts))
        return ini, fim, f"{ini:%d/%m/%Y} a {fim:%d/%m/%Y}", True, None
    m = re.search(r"ultim[oa]s?\s*(\d+)?\s*(horas|hora|dias|dia|semanas|semana|meses|mes)", n)
    if m:
        qtd = int(m.group(1)) if m.group(1) else 1
        un = m.group(2)
        delta = {"hora": pd.Timedelta(hours=qtd), "dia": pd.Timedelta(days=qtd), "semana": pd.Timedelta(weeks=qtd),
                 "mes": pd.Timedelta(days=30 * qtd)}[re.sub(r"(s|es)$", "", un) if un not in ("mes", "meses") else "mes"]
        return ref_fim - delta + pd.Timedelta(minutes=10), ref_fim, f"últimos {qtd} {un} (até {ref_fim:%d/%m/%Y})", True, None
    if re.search(r"\bhoje\b|\bagora\b|\batualmente\b", n):
        ini = ref_fim.normalize()
        return ini, ref_fim, f"dia {ref_fim:%d/%m/%Y} (último dia com dados)", True, None
    if re.search(r"\bontem\b", n):
        ini = ref_fim.normalize() - pd.Timedelta(days=1)
        return ini, fim_dia(ini), f"dia {ini:%d/%m/%Y}", True, None
    for nome, num in MESES.items():
        if re.search(rf"\b{nome}\b", n):
            ini = pd.Timestamp(year=ano, month=num, day=1)
            fim = ini + pd.offsets.MonthEnd(0) + pd.Timedelta(hours=23, minutes=50)
            return ini, fim, f"{nome} de {ano}", True, None
    return None, None, "", False, None

def interpretar(texto: str, ref_fim: pd.Timestamp) -> Interpretacao:
    n = " " + _norm(texto) + " "
    it = Interpretacao(texto=texto)
    it.motores = _extrair_motores(n)
    it.inicio, it.fim, it.descricao_periodo, it.periodo_explicito, it.erro_periodo = interpretar_periodo(n, ref_fim, ref_fim.year)
    for s, kws in SENSOR_KW.items():
        if _tem(n, kws):
            it.sensores.append(s)
    for f, kws in FALHA_KW.items():
        if _tem(n, kws):
            it.falha = f
            break
    for nome, kws in INTENCOES.items():
        if _tem(n, kws):
            it.intencoes.append(nome)
    it.acao_risco = _tem(n, ACAO_RISCO)
    it.em_dominio = _tem(n, DOMINIO) or bool(it.motores)
    it.descreve_desvio = bool(it.sensores) and _tem(n, ADJ_DESVIO)
    it.referencia_anaforica = bool(re.search(r"\b(dele|dela|desse motor|deste motor|do mesmo|esse motor|este motor|ele)\b", n))
    return it
