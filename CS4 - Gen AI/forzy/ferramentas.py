"""Ferramentas do assistente (usadas tanto pelo roteador por regras quanto pelo function calling do Claude).

Cada ferramenta devolve um dict com os dados e uma lista 'fontes' (rastreabilidade) e nunca inventa valores:
quando não há dados, devolve {'erro': ...} ou {'sem_dados': True}.
"""
from __future__ import annotations
import pandas as pd
from . import config, dados, rag
from .anomalia import servico
from .classificador import servico_classificador

def _fmt(ts) -> str:
    return pd.Timestamp(ts).strftime("%d/%m/%Y %H:%M")

def _periodo(inicio, fim) -> tuple[pd.Timestamp, pd.Timestamp]:
    a, b = dados.intervalo_disponivel()
    fim_ts = pd.Timestamp(fim) if fim else b
    ini_ts = pd.Timestamp(inicio) if inicio else fim_ts - pd.Timedelta(days=7) + pd.Timedelta(minutes=10)
    return max(ini_ts, a), min(fim_ts, b)

def _validar(motor_id) -> dict | None:
    try:
        mid = int(motor_id)
    except (TypeError, ValueError):
        return {"erro": "motor_invalido", "mensagem": "Identificador de motor inválido."}
    if dados.motor(mid) is None:
        return {"erro": "motor_inexistente", "mensagem": f"O motor {mid} não existe na base (motores 1 a 25)."}
    return None

def _fonte_banco(tabela: str, motor_id: int, ini, fim) -> str:
    return f"Banco motor_anomalias.db › {tabela} › motor {motor_id} › {_fmt(ini)} a {_fmt(fim)}"

def consultar_sensores(motor_id: int, inicio: str | None = None, fim: str | None = None) -> dict:
    """Estatísticas dos 5 sensores no período, comparadas ao baseline individual do motor."""
    if (e := _validar(motor_id)):
        return e
    ini, fim_ = _periodo(inicio, fim)
    df = dados.leituras(motor_id, ini, fim_)
    if df.empty:
        return {"sem_dados": True, "mensagem": "Não há leituras para esse motor no período solicitado."}
    import json
    base = json.loads(config.BASELINES_PATH.read_text(encoding="utf-8"))[str(int(motor_id))]
    sens = {}
    for s in config.SENSORES:
        col = df[s]
        sens[s] = {"nome": config.NOMES_SENSOR[s], "unidade": config.UNIDADES[s],
                   "media": round(float(col.mean()), 2), "minimo": round(float(col.min()), 2),
                   "maximo": round(float(col.max()), 2), "ultimo": round(float(col.dropna().iloc[-1]), 2),
                   "baseline_media": round(base["media"][s], 2), "baseline_desvio": round(base["desvio"][s], 2),
                   "z_medio": round((float(col.mean()) - base["media"][s]) / base["desvio"][s], 2),
                   "pct_faltantes": round(100 * float(col.isna().mean()), 2)}
    m = dados.motor(motor_id)
    return {"motor": {k: m[k] for k in ("motor_id", "fabricante", "modelo", "planta", "criticidade")},
            "periodo": {"inicio": str(df.timestamp.min()), "fim": str(df.timestamp.max())},
            "n_leituras": int(len(df)), "sensores": sens,
            "fontes": [_fonte_banco("leituras", int(motor_id), df.timestamp.min(), df.timestamp.max()),
                       "dados/baselines_por_motor.json (baseline individual)"]}

def avaliar_anomalias(motor_id: int, inicio: str | None = None, fim: str | None = None) -> dict:
    """Alertas do Isolation Forest no período: proporção, severidade, sensores responsáveis, persistência e tendência."""
    if (e := _validar(motor_id)):
        return e
    ini, fim_ = _periodo(inicio, fim)
    r = servico().resumo(motor_id, ini, fim_)
    if r["n_leituras"] == 0:
        return {"sem_dados": True, "mensagem": "Não há leituras para esse motor no período solicitado."}
    r["motor_id"] = int(motor_id)
    r["fontes"] = [_fonte_banco("leituras", int(motor_id), ini, fim_),
                   "modelos/isolation_forest_anomalias.joblib (score de anomalia)"]
    return r

def diagnosticar_falha(motor_id: int, inicio: str | None = None, fim: str | None = None) -> dict:
    """Classifica o tipo de falha mais provável nas leituras em alerta do período (só se houver alertas suficientes)."""
    if (e := _validar(motor_id)):
        return e
    ini, fim_ = _periodo(inicio, fim)
    d = servico_classificador().diagnosticar(motor_id, ini, fim_)
    d["motor_id"] = int(motor_id)
    d["fontes"] = [_fonte_banco("leituras", int(motor_id), ini, fim_),
                   "modelos/classificador_falhas.joblib (classificador de falhas)"]
    return d

def historico_manutencao(motor_id: int, inicio: str | None = None, fim: str | None = None) -> dict:
    """Eventos de manutenção preventiva registrados. Sem período, devolve todo o histórico."""
    if (e := _validar(motor_id)):
        return e
    ev = dados.eventos_manutencao(motor_id, inicio, fim)
    _, ultimo_dado = dados.intervalo_disponivel()
    todos = dados.eventos_manutencao(motor_id)
    out = {"motor_id": int(motor_id), "n_eventos": int(len(ev)),
           "eventos": [{"data": str(r.timestamp), "tipo": r.tipo_evento, "descricao": r.descricao} for r in ev.itertuples()],
           "fontes": [f"Banco motor_anomalias.db › eventos_manutencao › motor {int(motor_id)}"]}
    if len(todos):
        ult = todos.timestamp.max()
        out["ultima_manutencao"] = str(ult)
        out["dias_desde_ultima"] = int((ultimo_dado - ult).days)
        out["data_referencia"] = str(ultimo_dado)
        out["intervalo_medio_dias"] = round(float(todos.timestamp.diff().dt.days.mean()), 1) if len(todos) > 1 else None
    return out

def ranking_motores(inicio: str | None = None, fim: str | None = None, top: int = 5) -> dict:
    """Motores com maior proporção de leituras em alerta no período."""
    a, b = dados.intervalo_disponivel()
    fim_ = pd.Timestamp(fim) if fim else b
    ini = pd.Timestamp(inicio) if inicio else fim_ - pd.Timedelta(days=30)
    linhas = []
    mot = dados.motores().set_index("motor_id")
    for mid in mot.index:
        r = servico().resumo(mid, ini, fim_)
        if r["n_leituras"]:
            linhas.append({"motor_id": int(mid), "pct_alertas": r["pct_alertas"], "severidade_pico": r["severidade_pico"],
                           "planta": mot.loc[mid, "planta"], "criticidade": mot.loc[mid, "criticidade"]})
    linhas.sort(key=lambda x: -x["pct_alertas"])
    return {"periodo": {"inicio": str(max(ini, a)), "fim": str(min(fim_, b))}, "ranking": linhas[: int(top)],
            "fontes": [f"Banco motor_anomalias.db › leituras › todos os motores › {_fmt(max(ini, a))} a {_fmt(min(fim_, b))}",
                       "modelos/isolation_forest_anomalias.joblib (score de anomalia)"]}

def buscar_documentacao(consulta: str, falha: str | None = None, motor_id: int | None = None) -> dict:
    """Recupera trechos da documentação técnica (POPs, guias, fichas dos ativos) mais relevantes à consulta."""
    rec = rag.recuperador()
    # Porta de relevância: sem nenhum trecho minimamente similar na base inteira, a resposta é "não há informação".
    if not rec.buscar(consulta, k=1, motor_id=motor_id):
        achados = []
    elif falha:   # falha conhecida: restringe ao POP daquela falha e aceita seções de menor similaridade lexical
        achados = rec.buscar(consulta, k=4, falha=falha, motor_id=motor_id, score_minimo=0.0, estrito=True)
    else:
        achados = rec.buscar(consulta, motor_id=motor_id)
    if not achados:
        return {"sem_dados": True, "mensagem": "Nenhum trecho relevante encontrado na documentação indexada.", "trechos": []}
    return {"trechos": achados, "fontes": [f"{t['fonte']} › {t['secao']}" for t in achados]}

def avaliar_leitura_pontual(motor_id: int, rotacao_rpm: float, vibracao_mm_s: float, temperatura_c: float,
                            corrente_a: float, pressao_bar: float) -> dict:
    """Avalia uma leitura isolada informada pelo usuário contra o baseline do motor (menor confiança que séries)."""
    if (e := _validar(motor_id)):
        return e
    r = servico().avaliar_leitura(motor_id, dict(rotacao_rpm=rotacao_rpm, vibracao_mm_s=vibracao_mm_s,
                                                 temperatura_c=temperatura_c, corrente_a=corrente_a, pressao_bar=pressao_bar))
    r["fontes"] = ["dados/baselines_por_motor.json", "modelos/isolation_forest_anomalias.joblib"]
    return r

FUNCOES = {f.__name__: f for f in (consultar_sensores, avaliar_anomalias, diagnosticar_falha, historico_manutencao,
                                   ranking_motores, buscar_documentacao, avaliar_leitura_pontual)}

_PERIODO = {"inicio": {"type": "string", "description": "Data/hora inicial ISO (AAAA-MM-DD). Omitir para usar os últimos 7 dias dos dados."},
            "fim": {"type": "string", "description": "Data/hora final ISO. Omitir para usar o fim dos dados."}}
_MOTOR = {"motor_id": {"type": "integer", "description": "Identificador do motor, de 1 a 25."}}

def esquemas_anthropic() -> list[dict]:
    """Definições de ferramentas no formato da API da Anthropic (tool use)."""
    def d(nome, desc, props, req):
        return {"name": nome, "description": desc, "input_schema": {"type": "object", "properties": props, "required": req}}
    return [
        d("consultar_sensores", consultar_sensores.__doc__, {**_MOTOR, **_PERIODO}, ["motor_id"]),
        d("avaliar_anomalias", avaliar_anomalias.__doc__, {**_MOTOR, **_PERIODO}, ["motor_id"]),
        d("diagnosticar_falha", diagnosticar_falha.__doc__, {**_MOTOR, **_PERIODO}, ["motor_id"]),
        d("historico_manutencao", historico_manutencao.__doc__, {**_MOTOR, **_PERIODO}, ["motor_id"]),
        d("ranking_motores", ranking_motores.__doc__, {**_PERIODO, "top": {"type": "integer"}}, []),
        d("buscar_documentacao", buscar_documentacao.__doc__,
          {"consulta": {"type": "string"}, "falha": {"type": "string", "enum": ["Desbalanceamento", "Superaquecimento", "Falha mecânica", "Vazamento de pressão"]},
           **_MOTOR}, ["consulta"]),
        d("avaliar_leitura_pontual", avaliar_leitura_pontual.__doc__,
          {**_MOTOR, **{s: {"type": "number"} for s in config.SENSORES}}, ["motor_id", *config.SENSORES]),
    ]
