"""Gerador com Claude (function calling). Exige ANTHROPIC_API_KEY. O cliente é injetável para testes."""
from __future__ import annotations
import json
import pandas as pd
from . import config, ferramentas as F
from .interpretador import interpretar
from .resposta import Contexto, Resposta, AVISO_PROFISSIONAL, AVISO_SIMULADO

PROMPT_SISTEMA = """Você é o assistente de manutenção preditiva da Forzy. Responda sempre em português do Brasil, de forma objetiva.

ESCOPO: monitoramento dos motores (sensores), anomalias, diagnóstico de falhas, histórico de manutenção e procedimentos técnicos. Recuse com gentileza perguntas fora desse escopo.

REGRAS:
1. Use SEMPRE as ferramentas para obter dados e documentação. Nunca invente valores, datas, scores, procedimentos ou fontes. Todo número da resposta deve vir de uma ferramenta.
2. Se a pergunta não identificar o motor (1 a 25) e o contexto também não, peça o motor antes de consultar dados. Se a pergunta for ambígua em outro ponto relevante, faça uma pergunta de esclarecimento curta.
3. Se as ferramentas não retornarem dados ou documentação suficientes, diga claramente que não há informação suficiente. Não complete com conhecimento próprio. Nunca afirme um diagnóstico quando a ferramenta indicar evidência insuficiente ou confiança baixa.
4. Anomalia não é falha confirmada. Explique o que o dado mostra e o grau de confiança.
5. Procedimentos devem vir apenas dos trechos recuperados em buscar_documentacao; cite o documento e a seção. Use o tipo de falha diagnosticado (ou citado pelo usuário) como filtro.
6. Ações com risco (desligar, intervir, liberar o equipamento) são decisão do técnico ou engenheiro responsável; lembre isso e mencione bloqueio e etiquetagem (LOTO) quando propuser inspeção física.
7. Períodos relativos ("últimos 7 dias", "hoje") referem-se ao fim dos dados disponíveis, informado abaixo. Informe o período efetivamente analisado.
8. Não inclua uma lista de fontes no texto; ela é anexada automaticamente."""

class GeradorClaude:
    def __init__(self, cliente=None) -> None:
        if cliente is None:
            import anthropic
            cliente = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.cliente = cliente

    def responder(self, pergunta: str, ctx: Contexto, inicio_dados: pd.Timestamp, fim_dados: pd.Timestamp) -> Resposta:
        sistema = PROMPT_SISTEMA + f"\n\nDADOS DISPONÍVEIS: de {inicio_dados:%d/%m/%Y %H:%M} a {fim_dados:%d/%m/%Y %H:%M}."
        if ctx.motor_id is not None:
            sistema += f"\nCONTEXTO DA INTERFACE: motor selecionado = {ctx.motor_id}."
        if ctx.inicio is not None and ctx.fim is not None:
            sistema += f"\nCONTEXTO DA INTERFACE: período selecionado = {ctx.inicio:%Y-%m-%d} a {ctx.fim:%Y-%m-%d}."
        msgs = [{"role": "user", "content": pergunta}]
        trilha, fontes = [], []
        resposta = None
        for _ in range(config.LLM_MAX_ITERACOES):
            resposta = self.cliente.messages.create(model=config.LLM_MODELO, max_tokens=1500, system=sistema,
                                                    tools=F.esquemas_anthropic(), messages=msgs)
            if resposta.stop_reason != "tool_use":
                break
            msgs.append({"role": "assistant", "content": resposta.content})
            resultados = []
            for bloco in resposta.content:
                if getattr(bloco, "type", None) != "tool_use":
                    continue
                try:
                    out = F.FUNCOES[bloco.name](**bloco.input)
                except Exception as exc:
                    out = {"erro": "falha_na_ferramenta", "mensagem": str(exc)}
                for f in out.get("fontes", []):
                    if f not in fontes:
                        fontes.append(f)
                trilha.append({"ferramenta": bloco.name, "entrada": bloco.input, "resumo": "erro" if out.get("erro") else "ok"})
                resultados.append({"type": "tool_result", "tool_use_id": bloco.id, "content": json.dumps(out, ensure_ascii=False, default=str)})
            msgs.append({"role": "user", "content": resultados})
        texto = "".join(b.text for b in resposta.content if getattr(b, "type", None) == "text").strip()
        if not texto:
            texto = "Não consegui concluir a resposta. Tente reformular a pergunta."
        it = interpretar(pergunta, fim_dados)
        if it.acao_risco:
            texto += "\n\n" + AVISO_PROFISSIONAL
        texto += "\n\n" + AVISO_SIMULADO
        return Resposta(texto, "ok", fontes, trilha, "llm", ctx)
