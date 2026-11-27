"""Avalia a recuperação: hit@1/hit@3 em consultas com documento esperado e abstenção em consultas sem resposta."""
import json, sys
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz))
from forzy import ferramentas as F

COM = [  # (consulta, arquivo esperado)
 ("o que fazer quando a temperatura da carcaça sobe", "POP-02_Superaquecimento.md"),
 ("como tratar vibração alta por desbalanceamento do rotor", "POP-01_Desbalanceamento.md"),
 ("queda de rotação e aumento de corrente rolamento", "POP-03_Falha_Mecanica.md"),
 ("pressão de óleo baixa vazamento na lubrificação", "POP-04_Vazamento_Pressao.md"),
 ("quando escalonar para o engenheiro de manutenção", "Criterios_Severidade_e_Escalonamento.md"),
 ("qual a periodicidade da manutenção preventiva", "Procedimento_Manutencao_Preventiva.md"),
 ("o que é LOTO bloqueio e etiquetagem", "Glossario.md"),
 ("o que significa z-score", "Glossario.md"),
 ("faixa nominal de temperatura da carcaça", "Guia_Interpretacao_Sensores.md"),
 ("o que é o baseline operacional de cada motor", "Guia_Interpretacao_Sensores.md"),
 ("como inspecionar acoplamento e chavetas com folga", "POP-01_Desbalanceamento.md"),
 ("obstrução das aletas de refrigeração e ventilador", "POP-02_Superaquecimento.md"),
 ("verificar vedações mangueiras e filtro de óleo", "POP-04_Vazamento_Pressao.md"),
 ("girar o eixo manualmente travamento ruído", "POP-03_Falha_Mecanica.md"),
 ("alerta persistente de 30 minutos é ruído de sensor", "Guia_Interpretacao_Sensores.md"),
 ("quem decide desligar o motor", "Criterios_Severidade_e_Escalonamento.md"),
 ("o que é NR-10", "Glossario.md"),
 ("o que é o Isolation Forest", "Glossario.md"),
 ("faixas de severidade baixo médio alto", "Criterios_Severidade_e_Escalonamento.md"),
 ("recalibração de sensores na revisão programada", "Procedimento_Manutencao_Preventiva.md"),
]
SEM = ["qual o torque de aperto do parafuso do mancal modelo XJ-900", "receita de bolo de chocolate",
       "quem ganhou a copa do mundo", "qual o preço do motor WEG W22", "como configurar o wifi do roteador",
       "qual a tensão nominal do enrolamento do motor 5", "qual a capacidade do reservatório de óleo em litros",
       "qual a previsão do tempo amanhã"]
h1 = h3 = 0
det = []
for q, esp in COM:
    r = F.buscar_documentacao(q)
    fontes = [t["fonte"] for t in r.get("trechos", [])]
    a, b = bool(fontes) and fontes[0] == esp, esp in fontes[:3]
    h1 += a; h3 += b
    det.append(dict(consulta=q, esperado=esp, obtidos=fontes, hit1=a, hit3=b))
abst = 0
for q in SEM:
    r = F.buscar_documentacao(q)
    ok = bool(r.get("sem_dados")); abst += ok
    det.append(dict(consulta=q, esperado="(sem resposta)", obtidos=[t["fonte"] for t in r.get("trechos", [])], abstencao_correta=ok))
m = dict(n_com_resposta=len(COM), hit_at_1=h1 / len(COM), hit_at_3=h3 / len(COM), n_sem_resposta=len(SEM),
         abstencao_correta=abst / len(SEM), score_minimo=0.12, detalhes=det)
(raiz / "evidencias" / "metricas_rag.json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
print({k: v for k, v in m.items() if k != "detalhes"})
for d in det:
    if d.get("hit1") is False or d.get("abstencao_correta") is False: print("MISS", d)
