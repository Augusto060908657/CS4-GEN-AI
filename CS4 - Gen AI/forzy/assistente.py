"""Assistente conversacional: orquestra interpretação, ferramentas, RAG e geração (offline ou Claude)."""
from __future__ import annotations
import pandas as pd
from . import config, dados, ferramentas as F, redator as R
from .interpretador import interpretar, Interpretacao
from .resposta import Contexto, Resposta, AVISO_PROFISSIONAL, AVISO_SIMULADO, br, d, dh

PEDIDO_MOTOR = ("Para responder preciso saber **de qual motor** você está falando (motores 1 a 25). "
                "Por exemplo: “Como está o motor 5 nos últimos 7 dias?”.")

def _resumo_ferramenta(nome: str, r: dict) -> str:
    if r.get("erro"):
        return f"erro: {r['erro']}"
    if r.get("sem_dados"):
        return "sem dados"
    if nome == "avaliar_anomalias":
        return f"{r['n_alertas']}/{r['n_leituras']} alertas ({r['pct_alertas']}%)"
    if nome == "diagnosticar_falha":
        return r.get("falha_mais_provavel") and f"{r['falha_mais_provavel']} ({r['confianca']})" or f"sem diagnóstico ({r.get('motivo')})"
    if nome == "buscar_documentacao":
        return f"{len(r['trechos'])} trecho(s): " + "; ".join(f"{t['fonte']}#{t['secao']}" for t in r["trechos"])
    if nome == "historico_manutencao":
        return f"{r['n_eventos']} evento(s)"
    if nome == "consultar_sensores":
        return f"{r['n_leituras']} leituras"
    if nome == "ranking_motores":
        return f"top {len(r['ranking'])}"
    return "ok"

class Assistente:
    def __init__(self, modo: str | None = None, cliente_llm=None) -> None:
        modo = (modo or config.MODO).lower()
        self.cliente_llm = cliente_llm
        chave = bool(config.ANTHROPIC_API_KEY) or cliente_llm is not None
        if modo == "llm" and not chave:
            raise RuntimeError("FORZY_MODO=llm exige ANTHROPIC_API_KEY (ver .env.example).")
        self.modo = "llm" if (modo == "llm" or (modo == "auto" and chave)) else "offline"
        self._a, self._b = dados.intervalo_disponivel()

    # ------------------------------------------------------------------ API pública
    def responder(self, pergunta: str, contexto: Contexto | None = None) -> Resposta:
        contexto = contexto or Contexto()
        pergunta = (pergunta or "").strip()
        if not pergunta:
            return Resposta("Digite uma pergunta sobre os motores, as anomalias, as falhas, a manutenção ou os procedimentos.", "esclarecimento", modo=self.modo, contexto=contexto)
        if self.modo == "llm":
            from .llm import GeradorClaude
            try:
                return GeradorClaude(self.cliente_llm).responder(pergunta, contexto, self._a, self._b)
            except Exception as exc:  # falha de rede/API: cai para o modo offline e avisa
                r = self._responder_offline(pergunta, contexto)
                r.texto = f"_Aviso: não foi possível usar o modelo de linguagem ({type(exc).__name__}); resposta gerada no modo offline._\n\n" + r.texto
                return r
        return self._responder_offline(pergunta, contexto)

    # ------------------------------------------------------------------ modo offline
    def _responder_offline(self, pergunta: str, ctx: Contexto) -> Resposta:
        it = interpretar(pergunta, self._b)
        trilha: list[dict] = []
        fontes: list[str] = []

        def chamar(nome, **kw):
            r = F.FUNCOES[nome](**kw)
            trilha.append({"ferramenta": nome, "entrada": {k: (str(v) if v is not None else None) for k, v in kw.items()}, "resumo": _resumo_ferramenta(nome, r)})
            for f in r.get("fontes", []):
                if f not in fontes:
                    fontes.append(f)
            return r

        def fim(texto, status, motor=None):
            return Resposta(texto + "\n\n" + AVISO_SIMULADO if status == "ok" else texto, status, fontes, trilha, "offline",
                            Contexto(motor if motor is not None else ctx.motor_id, ctx.inicio, ctx.fim))

        if it.erro_periodo:
            return fim(f"{it.erro_periodo} Use o formato dd/mm/aaaa (por exemplo, 05/03/2026) ou expressões como “últimos 7 dias”.", "esclarecimento")

        # período: pergunta > filtro da interface > padrão da ferramenta
        ini, fim_ = (it.inicio, it.fim) if it.periodo_explicito else (ctx.inicio, ctx.fim)
        explicito = it.periodo_explicito or ctx.inicio is not None
        if explicito and ini is not None and fim_ is not None and (fim_ < self._a or ini > self._b):
            return fim(f"Não há dados para o período pedido ({d(ini)} a {d(fim_)}). A base cobre de {d(self._a)} a {d(self._b)}.", "sem_dados")
        descr = it.descricao_periodo or (f"{d(ini)} a {d(fim_)} (filtro da interface)" if ctx.inicio is not None else "")

        ints = set(it.intencoes)
        usa_motor = bool(ints & {"manutencao", "anomalia", "falha", "sensores"}) or bool(it.sensores) or bool(it.motores)
        conceitual = bool(ints & {"conceito", "procedimento"}) and not it.motores and not (ints & {"anomalia", "falha"})
        if "ranking" in ints and not it.motores:
            r = chamar("ranking_motores", inicio=str(ini) if ini is not None else None, fim=str(fim_) if fim_ is not None else None, top=5)
            return fim(R.bloco_ranking(r) + ("\n\nPeríodo: " + descr + "." if descr else "\n\nPeríodo padrão: últimos 30 dias dos dados.") + "\n\n" + AVISO_PROFISSIONAL, "ok")

        motores = list(it.motores)
        usou_contexto = False
        if not motores and usa_motor and not conceitual and (ctx.motor_id is not None):
            motores, usou_contexto = [ctx.motor_id], True
        if not motores and usa_motor and not conceitual:
            return fim(PEDIDO_MOTOR, "esclarecimento")

        # ---- perguntas documentais sem motor
        if not motores:
            consulta = pergunta_para_consulta(it)
            r = chamar("buscar_documentacao", consulta=consulta, falha=it.falha)
            if r.get("sem_dados"):
                if it.em_dominio or ints:
                    return fim("Não encontrei essa informação na documentação técnica nem nos dados disponíveis, e prefiro não inventar uma resposta. "
                               "Consulte o manual do fabricante ou o responsável pela manutenção. Se quiser, reformule a pergunta citando um motor, "
                               "um sensor ou um tipo de falha (desbalanceamento, superaquecimento, falha mecânica ou vazamento de pressão).", "sem_dados")
                return fim("Essa pergunta foge do escopo do assistente, que cobre monitoramento, anomalias, falhas, manutenção e procedimentos técnicos "
                           "dos motores da Forzy. Posso ajudar com algum desses temas?", "fora_escopo")
            texto = R.bloco_docs(r) + ("\n\n" + AVISO_PROFISSIONAL if (it.acao_risco or "procedimento" in ints) else "")
            return fim(texto, "ok")

        # ---- perguntas sobre motores específicos
        partes, status = [], "ok"
        for mid in motores[:3]:
            m = dados.motor(mid)
            if m is None:
                partes.append(f"O motor {mid} não existe na base (motores 1 a 25).")
                status = "sem_dados" if status == "ok" and len(motores) == 1 else status
                continue
            cab = f"### Motor {mid} — {m['fabricante']} {m['modelo']}, {m['planta']}, criticidade {m['criticidade']}"
            cab += ("\n_(motor mantido da conversa)_" if usou_contexto else "")
            sem_intencao = not (ints & {"manutencao", "anomalia", "falha", "sensores", "procedimento"}) and not it.sensores
            quer_anom = bool(ints & {"anomalia", "falha", "procedimento"}) or sem_intencao or it.descreve_desvio or it.acao_risco
            quer_diag = bool(ints & {"falha", "procedimento"}) or sem_intencao or it.descreve_desvio or it.acao_risco
            quer_sens = bool(ints & {"sensores"}) or bool(it.sensores) or sem_intencao
            quer_manut = "manutencao" in ints
            quer_docs = "procedimento" in ints or ("conceito" in ints and not quer_anom)
            kw = dict(inicio=str(ini) if ini is not None else None, fim=str(fim_) if fim_ is not None else None)
            blocos, diag, anom = [], None, None
            if quer_manut:
                r = chamar("historico_manutencao", motor_id=mid, **kw)
                blocos.append(R.bloco_manutencao(r, explicito))
            if quer_anom:
                anom = chamar("avaliar_anomalias", motor_id=mid, **kw)
                if anom.get("sem_dados"):
                    blocos.append("**Anomalias:** " + anom["mensagem"]); status = "sem_dados"
                else:
                    blocos.append(R.bloco_anomalias(anom))
            if quer_diag and anom and not anom.get("sem_dados") and anom["n_alertas"] > 0:
                diag = chamar("diagnosticar_falha", motor_id=mid, **kw)
                blocos.append(R.bloco_diagnostico(diag))
            if quer_sens:
                r = chamar("consultar_sensores", motor_id=mid, **kw)
                if r.get("sem_dados"):
                    blocos.append("**Sensores:** " + r["mensagem"]); status = "sem_dados"
                else:
                    blocos.append(R.bloco_sensores(r))
            if quer_docs:
                falha_doc = it.falha or (diag.get("falha_mais_provavel") if diag and diag.get("conclusivo") else None)
                consulta = pergunta_para_consulta(it, falha_doc, anom, usar_pergunta=False)
                r = chamar("buscar_documentacao", consulta=consulta, falha=falha_doc, motor_id=mid if "manutencao" in ints else None)
                if r.get("sem_dados"):
                    blocos.append("**Documentação:** não encontrei procedimento específico para essa situação na documentação indexada.")
                else:
                    blocos.append(R.bloco_docs(r))
            periodo_txt = (f"_Período analisado: {descr}._" if descr else
                           ("_Período não informado: usei os últimos 7 dias dos dados disponíveis._" if (quer_anom or quer_sens) else ""))
            partes.append("\n\n".join(x for x in [cab, periodo_txt, *blocos] if x))
        if len(motores) > 3:
            partes.append("_Analisei apenas os 3 primeiros motores citados; peça os demais em seguida._")
        texto = "\n\n---\n\n".join(partes)
        if it.acao_risco and status == "ok":
            texto += ("\n\n**Sobre a decisão de operar, parar ou intervir:** não cabe a este assistente autorizar ou vetar a continuidade "
                      "da operação. Os dados acima servem de subsídio para o técnico ou engenheiro responsável decidir.")
        if (it.acao_risco or "procedimento" in ints or "falha" in ints or "anomalia" in ints) and status == "ok":
            texto += "\n\n" + AVISO_PROFISSIONAL
        return fim(texto, status, motor=motores[0])

def pergunta_para_consulta(it: Interpretacao, falha: str | None = None, anom: dict | None = None,
                           usar_pergunta: bool = True) -> str:
    """Monta a consulta de recuperação: pergunta (se pedido) + falha provável + sensores citados ou responsáveis."""
    partes = [it.texto] if usar_pergunta else []
    if falha:
        partes.append(falha)
    if "procedimento" in it.intencoes:
        partes.append("verificações inspeção ações corretivas escalonamento")
    sens = [config.NOMES_SENSOR[s] for s in it.sensores]
    if anom and anom.get("sensores_responsaveis") and not sens:
        sens = [s["nome"] for s in anom["sensores_responsaveis"]]
    if sens:
        partes.append(" ".join(sens))
    return " ".join(partes) if partes else it.texto
