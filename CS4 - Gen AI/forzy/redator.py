"""Redator determinístico (modo offline): transforma os resultados das ferramentas em texto, sem inventar dados."""
from __future__ import annotations
from .resposta import br, dh, d
from . import config

def _sens_txt(s: dict) -> str:
    return (f"{s['nome']} ({'+' if s['z_medio'] > 0 else ''}{br(s['z_medio'], 1)} desvios-padrão do baseline, "
            f"média de {br(s['valor_medio'], 1)} {s['unidade']}, {s['direcao']} do normal)")

def bloco_anomalias(r: dict) -> str:
    if r["n_alertas"] == 0:
        return (f"**Anomalias:** nenhum alerta em {r['n_leituras']} leituras. O comportamento está dentro do padrão do motor "
                f"(score máximo {br(r['score_maximo'], 3)}, limiar de alerta {br(r['limiar_alerta'], 3)}).")
    l = [f"**Anomalias:** {br(r['pct_alertas'], 1)}% das leituras em alerta ({r['n_alertas']} de {r['n_leituras']}). "
         f"Severidade de pico: **{r['severidade_pico']}** (score máximo {br(r['score_maximo'], 3)}; limiar de alerta {br(r['limiar_alerta'], 3)})."]
    l.append(f"- Primeiro alerta: {dh(r['primeiro_alerta'])}. Último alerta: {dh(r['ultimo_alerta'])}.")
    if r.get("sensores_responsaveis"):
        l.append("- Sensores que mais se afastam do baseline: " + "; ".join(_sens_txt(s) for s in r["sensores_responsaveis"]) + ".")
    l.append(f"- Persistência: {br(r['pct_alertas_persistentes'], 1)}% dos alertas fazem parte de sequências de 30 minutos ou mais"
             + (" (desvio sustentado, pouco compatível com ruído de sensor)." if r["pct_alertas_persistentes"] >= 80 else
                " (parte relevante dos alertas é pontual e pode ser ruído de sensor)."))
    if "tendencia" in r:
        l.append(f"- Tendência no período: **{r['tendencia']}** ({br(r['pct_alertas_1a_metade'], 1)}% de alertas na 1ª metade contra "
                 f"{br(r['pct_alertas_2a_metade'], 1)}% na 2ª).")
    return "\n".join(l)

def bloco_diagnostico(r: dict) -> str:
    if r.get("motivo") == "poucos_alertas":
        return (f"**Diagnóstico:** há apenas {r['n_alertas']} leituras em alerta no período, evidência insuficiente para indicar um tipo de falha. "
                "Não vou sugerir um diagnóstico sem esse respaldo.")
    dist = ", ".join(f"{k} {br(100 * v, 1)}%" for k, v in r["distribuicao"].items())
    if r["conclusivo"]:
        txt = (f"**Diagnóstico provável:** **{r['falha_mais_provavel']}** (confiança do classificador {br(100 * r['confianca'], 1)}%, "
               f"média sobre {r['n_alertas']} leituras em alerta). Distribuição: {dist}.")
        segunda = list(r["distribuicao"].items())[1]
        if segunda[1] >= 0.25:
            txt += (f" Atenção: {segunda[0]} também aparece com {br(100 * segunda[1], 1)}%, o que sugere mais de um padrão de falha "
                    "dentro do período (episódios diferentes ou falhas simultâneas). Restringir o período ajuda a separá-los.")
        return txt
    return (f"**Diagnóstico inconclusivo:** a classe mais provável é {r['falha_mais_provavel']}, mas com confiança de apenas "
            f"{br(100 * r['confianca'], 1)}% (mínimo adotado: 55%). Distribuição: {dist}. Recomenda-se avaliação do técnico responsável.")

def bloco_sensores(r: dict) -> str:
    p = r["periodo"]
    linhas = [f"**Sensores** ({r['n_leituras']} leituras, {dh(p['inicio'])} a {dh(p['fim'])}):",
              "", "| Sensor | Média | Mín. | Máx. | Última | Baseline (média ± dp) | z médio |", "|---|---|---|---|---|---|---|"]
    for s in r["sensores"].values():
        linhas.append(f"| {s['nome'].capitalize()} ({s['unidade']}) | {br(s['media'], 2)} | {br(s['minimo'], 2)} | {br(s['maximo'], 2)} | "
                      f"{br(s['ultimo'], 2)} | {br(s['baseline_media'], 2)} ± {br(s['baseline_desvio'], 2)} | {br(s['z_medio'], 1)} |")
    falt = [s for s in r["sensores"].values() if s["pct_faltantes"] > 0]
    if falt:
        linhas.append("")
        linhas.append("Dados faltantes: " + ", ".join(f"{s['nome']} {br(s['pct_faltantes'], 2)}%" for s in falt) + ".")
    return "\n".join(linhas)

def bloco_manutencao(r: dict, periodo_explicito: bool) -> str:
    if r["n_eventos"] == 0:
        extra = f" Última manutenção registrada: {dh(r['ultima_manutencao'])}." if r.get("ultima_manutencao") else ""
        return "**Manutenção:** não há eventos registrados no período solicitado." + extra
    l = [f"**Manutenção:** {r['n_eventos']} evento(s) registrado(s)" + (" no período" if periodo_explicito else "") + ":"]
    for e in r["eventos"][-8:]:
        l.append(f"- {d(e['data'])}: {e['tipo']}. {e['descricao']}")
    if len(r["eventos"]) > 8:
        l.append(f"- (mostrando os 8 mais recentes de {len(r['eventos'])})")
    l.append(f"- A última manutenção foi em {d(r['ultima_manutencao'])}, {r['dias_desde_ultima']} dia(s) antes do fim dos dados ({d(r['data_referencia'])})."
             + (f" Intervalo médio entre revisões: {br(r['intervalo_medio_dias'], 1)} dias." if r.get("intervalo_medio_dias") else ""))
    return "\n".join(l)

def bloco_ranking(r: dict) -> str:
    l = [f"**Motores com maior proporção de leituras em alerta** ({d(r['periodo']['inicio'])} a {d(r['periodo']['fim'])}):", "",
         "| # | Motor | % em alerta | Severidade de pico | Planta | Criticidade |", "|---|---|---|---|---|---|"]
    for i, x in enumerate(r["ranking"], 1):
        l.append(f"| {i} | {x['motor_id']} | {br(x['pct_alertas'], 1)}% | {x['severidade_pico']} | {x['planta']} | {x['criticidade']} |")
    return "\n".join(l)

def bloco_docs(r: dict) -> str:
    l = ["**O que a documentação técnica indica:**"]
    for t in r["trechos"]:
        corpo = t["texto"].split(". ", 2)[-1] if t["texto"].count(". ") >= 2 else t["texto"]
        corpo = corpo.strip()
        if len(corpo) > 650:
            corpo = corpo[:650].rsplit(" ", 1)[0] + " [...]"
        l.append(f"> **{t['titulo']} › {t['secao']}** (relevância {br(t['score'], 2)})\n> " + corpo.replace("\n", "\n> "))
    return "\n\n".join(l)
