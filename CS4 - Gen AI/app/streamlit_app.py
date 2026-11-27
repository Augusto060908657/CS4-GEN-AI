"""Interface web do assistente.  Execução:  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
import streamlit as st
from forzy import dados
from forzy.assistente import Assistente
from forzy.resposta import Contexto

st.set_page_config(page_title="Forzy · Assistente de Manutenção Preditiva", page_icon="🛠️", layout="wide")

@st.cache_resource
def carregar() -> Assistente:
    return Assistente()

assistente = carregar()
ini_dados, fim_dados = dados.intervalo_disponivel()

EXEMPLOS = [
    "Como está o motor 5 nos últimos 7 dias?",
    "O que fazer se o motor 1 está superaquecendo? Quais procedimentos?",
    "Quais motores têm mais anomalias?",
    "Quando foi a última manutenção do motor 7?",
    "O que é LOTO?",
    "Qual o torque de aperto do parafuso do mancal modelo XJ-900?",
]

with st.sidebar:
    st.header("Filtros")
    motor_sel = st.selectbox("Ativo (motor)", ["Todos / informar na pergunta"] + list(range(1, 26)))
    usar_periodo = st.checkbox("Filtrar por período")
    periodo = None
    if usar_periodo:
        periodo = st.date_input("Período", value=(fim_dados.date() - pd.Timedelta(days=6), fim_dados.date()),
                                min_value=ini_dados.date(), max_value=fim_dados.date())
    st.divider()
    st.caption(f"Modo de geração: **{assistente.modo}**" + (" (Claude + function calling)" if assistente.modo == "llm" else " (regras + redator determinístico)"))
    st.caption(f"Dados disponíveis: {ini_dados:%d/%m/%Y} a {fim_dados:%d/%m/%Y}")
    st.divider()
    st.subheader("Exemplos")
    for i, ex in enumerate(EXEMPLOS):
        if st.button(ex, key=f"ex{i}", use_container_width=True):
            st.session_state["pergunta_pendente"] = ex
    if st.button("Limpar conversa", use_container_width=True):
        st.session_state["msgs"] = []
        st.session_state["ctx"] = Contexto()

st.title("🛠️ Assistente de Manutenção Preditiva — Forzy")
st.info("Base de dados e documentação técnica **simuladas** (demonstração acadêmica). As respostas apoiam a investigação; "
        "decisões de intervenção cabem ao técnico ou engenheiro responsável.", icon="ℹ️")

st.session_state.setdefault("msgs", [])
st.session_state.setdefault("ctx", Contexto())

for m in st.session_state["msgs"]:
    with st.chat_message(m["papel"]):
        st.markdown(m["texto"])
        if m.get("fontes"):
            with st.expander(f"Fontes consultadas ({len(m['fontes'])})"):
                st.markdown("\n".join(f"- {f}" for f in m["fontes"]))
        if m.get("ferramentas"):
            with st.expander("Ferramentas executadas"):
                st.table(pd.DataFrame(m["ferramentas"]).astype(str))

pergunta = st.chat_input("Pergunte sobre sensores, anomalias, falhas, manutenção ou procedimentos") or st.session_state.pop("pergunta_pendente", None)
if pergunta:
    ctx = st.session_state["ctx"]
    ctx = Contexto(motor_id=motor_sel if isinstance(motor_sel, int) else ctx.motor_id,
                   inicio=pd.Timestamp(periodo[0]) if periodo and len(periodo) == 2 else None,
                   fim=(pd.Timestamp(periodo[1]) + pd.Timedelta(hours=23, minutes=50)) if periodo and len(periodo) == 2 else None)
    st.session_state["msgs"].append({"papel": "user", "texto": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)
    with st.chat_message("assistant"):
        with st.spinner("Consultando dados, modelos e documentação..."):
            r = assistente.responder(pergunta, ctx)
        st.markdown(r.texto)
        if r.fontes:
            with st.expander(f"Fontes consultadas ({len(r.fontes)})"):
                st.markdown("\n".join(f"- {f}" for f in r.fontes))
        if r.ferramentas:
            with st.expander("Ferramentas executadas"):
                st.table(pd.DataFrame(r.ferramentas).astype(str))
    st.session_state["ctx"] = r.contexto or ctx
    st.session_state["msgs"].append({"papel": "assistant", "texto": r.texto, "fontes": r.fontes, "ferramentas": r.ferramentas})
