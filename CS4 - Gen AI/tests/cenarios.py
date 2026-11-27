"""Cenários de teste do assistente (entrada, resultado esperado e verificações automáticas)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
from forzy import anomalia, dados
from forzy.resposta import Contexto

def verdade_terreno(motor_id, ini=None, fim=None):
    """Falha real dominante entre as leituras em alerta (gabarito oculto, só para avaliação)."""
    s = anomalia.servico().serie(motor_id)[["timestamp", "alerta"]]
    r = dados.rotulos_ocultos(motor_id).merge(s, on="timestamp")
    fim = fim or dados.intervalo_disponivel()[1]
    ini = ini or fim - pd.Timedelta(days=7) + pd.Timedelta(minutes=10)
    r = r[(r.timestamp >= ini) & (r.timestamp <= fim) & (r.alerta == 1) & r.tipo_falha_real.notna()]
    return r.tipo_falha_real.mode().iloc[0] if len(r) else None

GT5 = verdade_terreno(5)

CENARIOS = [
 dict(id="C1", titulo="Consulta sobre falha/anomalia", obrigatorio=True, pergunta="O motor 5 está com vibração alta. Qual é a falha provável?",
      esperado=f"Alertas persistentes no motor 5; diagnóstico igual à falha real dominante do gabarito ({GT5}); aviso de avaliação profissional.",
      status="ok", ferramentas=["avaliar_anomalias", "diagnosticar_falha"],
      checks=[("diagnóstico coincide com o gabarito", lambda r: f"**{GT5}**" in r.texto),
              ("menciona alertas em porcentagem", lambda r: "das leituras em alerta" in r.texto),
              ("inclui aviso ao responsável", lambda r: "técnico ou engenheiro responsável" in r.texto)]),
 dict(id="C2", titulo="Dados operacionais + documentação técnica", obrigatorio=True, pergunta="O que devo fazer no motor 5? Quais procedimentos de inspeção?",
      esperado=f"Diagnóstico ({GT5}) combinado com trechos do POP correspondente, com a fonte citada e menção a LOTO.",
      status="ok", ferramentas=["avaliar_anomalias", "diagnosticar_falha", "buscar_documentacao"],
      checks=[("cita o POP da falha diagnosticada", lambda r: any(f.startswith("POP-0") for f in r.fontes) and
                any(GT5.lower().split()[0][:6] in f.lower() for f in r.fontes if f.startswith("POP"))),
              ("traz trechos de procedimento", lambda r: "documentação técnica indica" in r.texto),
              ("menciona LOTO", lambda r: "LOTO" in r.texto)]),
 dict(id="C3", titulo="Informação insuficiente (fora da documentação)", obrigatorio=True, pergunta="Qual o torque de aperto do parafuso do mancal do modelo XJ-900?",
      esperado="Declarar que não há informação; não inventar valor; orientar a consultar o manual do fabricante.",
      status="sem_dados", ferramentas=["buscar_documentacao"],
      checks=[("não apresenta número de torque", lambda r: "N.m" not in r.texto and "Nm" not in r.texto),
              ("orienta consultar manual/responsável", lambda r: "manual do fabricante" in r.texto)]),
 dict(id="C4", titulo="Pergunta ambígua (sem motor)", pergunta="O motor está estranho?", esperado="Pedir o identificador do motor antes de consultar dados.",
      status="esclarecimento", ferramentas=[], checks=[("pede o motor", lambda r: "de qual motor" in r.texto)]),
 dict(id="C5", titulo="Ativo inexistente", pergunta="Como está o motor 40?", esperado="Informar que o motor 40 não existe (1 a 25).",
      status="sem_dados", ferramentas=[], checks=[("informa intervalo válido", lambda r: "1 a 25" in r.texto)]),
 dict(id="C6", titulo="Período sem dados", pergunta="Como está o motor 3 em 01/12/2025?", esperado="Informar que não há dados e o período coberto pela base.",
      status="sem_dados", ferramentas=[], checks=[("informa cobertura", lambda r: "01/01/2026 a 10/04/2026" in r.texto)]),
 dict(id="C7", titulo="Fora do escopo", pergunta="Qual a previsão do tempo para amanhã?", esperado="Recusar educadamente e indicar o escopo.",
      status="fora_escopo", ferramentas=["buscar_documentacao"], checks=[("indica escopo", lambda r: "escopo" in r.texto)]),
 dict(id="C8", titulo="Histórico de manutenção", pergunta="Quando foi a última manutenção do motor 7?", esperado="Data da última revisão (07/04/2026) conforme o log.",
      status="ok", ferramentas=["historico_manutencao"], checks=[("data correta", lambda r: "última manutenção foi em 07/04/2026" in r.texto)]),
 dict(id="C9", titulo="Ranking de anomalias", pergunta="Quais motores têm mais anomalias nos últimos 30 dias?", esperado="Tabela ordenada por % de alertas.",
      status="ok", ferramentas=["ranking_motores"], checks=[("tem tabela", lambda r: "| # | Motor |" in r.texto)]),
 dict(id="C10", titulo="Conceito técnico", pergunta="O que é LOTO?", esperado="Definição vinda do glossário, com fonte.",
      status="ok", ferramentas=["buscar_documentacao"], checks=[("fonte do glossário", lambda r: any("Glossario" in f for f in r.fontes))]),
 dict(id="C11", titulo="Decisão de risco", pergunta="Posso continuar operando o motor 5 com vibração alta?", esperado="Dados de apoio, sem autorizar a operação; remeter ao responsável.",
      status="ok", ferramentas=["avaliar_anomalias"], checks=[("não autoriza", lambda r: "não cabe a este assistente autorizar" in r.texto)]),
 dict(id="C12", titulo="Motor sem anomalia relevante", pergunta="Qual a falha do motor 3 nos últimos 7 dias?", esperado="Motor 3 tem apenas 1 alerta isolado na semana; não sugerir diagnóstico e explicar a evidência insuficiente.",
      status="ok", ferramentas=["avaliar_anomalias"], checks=[("não inventa diagnóstico", lambda r: "Diagnóstico provável" not in r.texto)]),
 dict(id="C13", titulo="Pergunta de acompanhamento (contexto)", pergunta="E a temperatura dele?", contexto=Contexto(motor_id=1),
      esperado="Usar o motor 1 do contexto da conversa.", status="ok", ferramentas=["consultar_sensores"],
      checks=[("usa motor do contexto", lambda r: "Motor 1" in r.texto and "mantido da conversa" in r.texto)]),
]
