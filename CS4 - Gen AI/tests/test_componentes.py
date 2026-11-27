import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from types import SimpleNamespace
import pandas as pd
from forzy import anomalia, dados, ferramentas as F, rag, config
from forzy.assistente import Assistente
from forzy.interpretador import interpretar

REF = pd.Timestamp("2026-04-10 23:50")

def test_metricas_sprint3_reproduzidas():
    m = json.loads((config.RAIZ / "evidencias" / "metricas_anomalias.json").read_text())
    assert abs(m["f1"] - 0.891) < 0.002 and abs(m["roc_auc"] - 0.993) < 0.002

def test_banco_somente_leitura():
    import sqlite3
    with dados.conexao() as con:
        try:
            con.execute("DELETE FROM motores"); assert False
        except sqlite3.OperationalError:
            pass

def test_interpretador_motor_e_periodo():
    it = interpretar("Como está o motor 12 nos últimos 3 dias?", REF)
    assert it.motores == [12] and it.periodo_explicito and (REF - it.inicio).days == 2
    it = interpretar("Motor 4 em março", REF)
    assert it.inicio == pd.Timestamp("2026-03-01") and it.fim.month == 3
    it = interpretar("motor 4 entre 05/03/2026 e 10/03/2026", REF)
    assert it.inicio.day == 5 and it.fim.day == 10

def test_palavra_chave_nao_casa_no_meio():
    assert "manutencao" not in interpretar("Qual a previsão do tempo?", REF).intencoes

def test_motor_inexistente_e_validacao():
    assert F.avaliar_anomalias(99)["erro"] == "motor_inexistente"

def test_rag_filtro_por_ativo():
    r = rag.recuperador().buscar("manutenção preventiva histórico", motor_id=7)
    assert r and all(t["fonte"] != "motor_08.md" for t in r)

def test_rag_sem_ficha_sem_ativo():
    r = rag.recuperador().buscar("cadastro fabricante planta criticidade", k=10, score_minimo=0)
    assert all(not t["fonte"].startswith("motor_") for t in r)

def test_leitura_pontual():
    b = json.loads(config.BASELINES_PATH.read_text())["1"]["media"]
    normal = F.avaliar_leitura_pontual(1, **{k: v for k, v in b.items()})
    anormal = F.avaliar_leitura_pontual(1, rotacao_rpm=1400, vibracao_mm_s=9, temperatura_c=100, corrente_a=16, pressao_bar=3)
    assert not normal["alerta"] and anormal["alerta"] and anormal["severidade"] == "alto"

def test_modo_llm_com_cliente_simulado():
    """Valida o laço de function calling com um cliente falso (a API real não é chamada)."""
    class Fake:
        def __init__(self): self.n = 0; self.messages = self
        def create(self, **kw):
            self.n += 1
            if self.n == 1:
                bloco = SimpleNamespace(type="tool_use", name="historico_manutencao", input={"motor_id": 7}, id="t1")
                return SimpleNamespace(stop_reason="tool_use", content=[bloco])
            ult = kw["messages"][-1]["content"][0]
            assert ult["type"] == "tool_result" and "2026-04-07" in ult["content"]
            return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="Última manutenção em 07/04/2026.")])
    a = Assistente(modo="llm", cliente_llm=Fake())
    r = a.responder("Quando foi a última manutenção do motor 7?")
    assert r.modo == "llm" and "07/04/2026" in r.texto and any("eventos_manutencao" in f for f in r.fontes)

def test_llm_falha_cai_para_offline():
    class Quebrado:
        messages = None
        def __init__(self): self.messages = self
        def create(self, **kw): raise ConnectionError("sem rede")
    r = Assistente(modo="llm", cliente_llm=Quebrado()).responder("Quando foi a última manutenção do motor 7?")
    assert "modo offline" in r.texto and "07/04/2026" in r.texto
