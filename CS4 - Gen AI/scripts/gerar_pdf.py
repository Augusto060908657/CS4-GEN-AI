"""Gera documentacao/Documentacao_Final_Sprint4.pdf a partir dos artefatos reais em evidencias/ (métricas, cenários, telas, figuras)."""
import json, re, sys
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz))
import numpy as np
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage,
                                PageBreak, KeepTogether, Preformatted)

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("D", FD + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("D-B", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("D-I", FD + "DejaVuSans-Oblique.ttf")); pdfmetrics.registerFont(TTFont("D-BI", FD + "DejaVuSans-BoldOblique.ttf"))
pdfmetrics.registerFont(TTFont("M", FD + "DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("D", normal="D", bold="D-B", italic="D-I", boldItalic="D-BI")

AZ = colors.HexColor("#1F3A5F"); CZ = colors.HexColor("#F2F5F9")
S = dict(
    corpo=ParagraphStyle("corpo", fontName="D", fontSize=9, leading=13, alignment=TA_JUSTIFY, spaceAfter=5),
    h1=ParagraphStyle("h1", fontName="D-B", fontSize=15, leading=19, textColor=AZ, spaceBefore=6, spaceAfter=8),
    h2=ParagraphStyle("h2", fontName="D-B", fontSize=11, leading=14, textColor=AZ, spaceBefore=8, spaceAfter=4),
    cel=ParagraphStyle("cel", fontName="D", fontSize=7.6, leading=10),
    celb=ParagraphStyle("celb", fontName="D-B", fontSize=7.6, leading=10, textColor=colors.white),
    leg=ParagraphStyle("leg", fontName="D-I", fontSize=7.8, leading=10, alignment=TA_CENTER, textColor=colors.HexColor("#444444"), spaceAfter=8),
    cod=ParagraphStyle("cod", fontName="M", fontSize=6.6, leading=9, backColor=CZ, borderPadding=4, spaceAfter=8, leftIndent=4),
    resp=ParagraphStyle("resp", fontName="D", fontSize=7.4, leading=10, backColor=CZ, borderPadding=5, spaceAfter=8, leftIndent=5, rightIndent=5),
    bul=ParagraphStyle("bul", fontName="D", fontSize=9, leading=13, leftIndent=12, bulletIndent=2, spaceAfter=2),
)
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def md(t):
    t = esc(t); t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t); t = re.sub(r"`(.+?)`", r'<font name="M" size="8">\1</font>', t); return t
def P(t, s="corpo"): return Paragraph(md(t), S[s])
def H1(t): return Paragraph(esc(t), S["h1"])
def H2(t): return Paragraph(esc(t), S["h2"])
def B(items): return [Paragraph(md(i), S["bul"], bulletText="•") for i in items]
def COD(t): return Preformatted(t, S["cod"])
def RESP(t): return Paragraph("<br/>".join(esc(l) for l in t.split("\n")), S["resp"])
def T(linhas, larg, cab=True):
    d = [[Paragraph(md(str(c)), S["celb" if (cab and i == 0) else "cel"]) for c in l] for i, l in enumerate(linhas)]
    t = Table(d, colWidths=[w * cm for w in larg], repeatRows=1 if cab else 0)
    est = [("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#B8C2D0")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if cab: est += [("BACKGROUND", (0, 0), (-1, 0), AZ)]
    est += [("BACKGROUND", (0, i), (-1, i), CZ) for i in range(2, len(d), 2)]
    t.setStyle(TableStyle(est)); return t
def IMG(path, largura_cm, legenda):
    w, h = Image.open(path).size
    return KeepTogether([RLImage(str(path), width=largura_cm * cm, height=largura_cm * cm * h / w), Paragraph(esc(legenda), S["leg"])])

def recortar_tela(path):
    im = Image.open(path).convert("RGB"); a = np.array(im); h, w, _ = a.shape
    area = a[:h - 160, 300:w - 60]; linhas = np.where((area < 245).any(axis=(1, 2)))[0]
    fim = min(h, int(linhas.max()) + 30); out = raiz / "evidencias" / "telas" / (path.stem + "_recorte.png")
    im.crop((280, 0, w, fim)).save(out); return out

M = lambda n: json.loads((raiz / "evidencias" / n).read_text(encoding="utf-8"))
ma, mc, mr, cen = M("metricas_anomalias.json"), M("metricas_classificador.json"), M("metricas_rag.json"), M("cenarios.json")
emb = M("embeddings_colab.json")
pc = lambda x, n=1: f"{100 * x:.{n}f}".replace(".", ",") + "%"
f3 = lambda x: f"{x:.3f}".replace(".", ",")
FIG = raiz / "evidencias" / "figuras"; TEL = raiz / "evidencias" / "telas"
REPO = "https://github.com/Augusto060908657/CS3---Gen-Ai"

st = []
# ------------------------------------------------------------------ capa
st += [Spacer(1, 4 * cm), Paragraph("Sprint 4 — Generative AI &amp; Advanced Net", ParagraphStyle("t0", fontName="D", fontSize=12, textColor=colors.HexColor("#666666"), alignment=TA_CENTER)),
       Spacer(1, .5 * cm), Paragraph("Documentação Final da Solução", ParagraphStyle("t1", fontName="D-B", fontSize=25, leading=30, textColor=AZ, alignment=TA_CENTER)),
       Spacer(1, .3 * cm), Paragraph("Assistente de Manutenção Preditiva com RAG para a Forzy", ParagraphStyle("t2", fontName="D", fontSize=14, leading=18, alignment=TA_CENTER)),
       Spacer(1, 2.5 * cm), Paragraph("Octavio Augusto Ramalho Brandão Pires — RM 555696", ParagraphStyle("t3", fontName="D-B", fontSize=11, alignment=TA_CENTER)),
       Spacer(1, .4 * cm), Paragraph("Repositório: " + REPO, ParagraphStyle("t4", fontName="D", fontSize=9, alignment=TA_CENTER)),
       Spacer(1, 3 * cm),
       T([["Convenção de status usada neste documento"],
          ["**Implementado e validado**: executado neste projeto com evidência (métricas, testes ou capturas de tela)."],
          ["**Implementado, validação parcial**: o código existe e foi testado em condições limitadas (a limitação é explicitada)."],
          ["**Pendência / melhoria futura**: não implementado."],
          ["**Dados simulados**: toda a base de sensores e toda a documentação técnica indexada são sintéticas, produzidas pela equipe."]], [15.5])]
st += [PageBreak()]

# ------------------------------------------------------------------ 1
st += [H1("1. Visão geral da solução")]
st += [H2("1.1 Problema e público-alvo"),
       P("A Forzy precisa antecipar falhas em motores industriais e reduzir paradas não planejadas. As informações necessárias estão dispersas: séries de sensores, "
         "histórico de manutenção e procedimentos técnicos. A solução reúne essas três fontes em um assistente conversacional que responde, em português, perguntas sobre o "
         "estado dos motores, indica anomalias e a falha mais provável, e recupera os procedimentos de troubleshooting aplicáveis."),
       P("**Público-alvo:** técnicos de manutenção, engenheiros de confiabilidade e supervisores de planta, que precisam priorizar inspeções e consultar procedimentos com rapidez."),
       H2("1.2 Benefícios esperados"),
       *B(["Vigilância contínua: o detector de anomalias sinaliza desvios do padrão de cada motor antes de a falha se caracterizar plenamente.",
           "Diagnóstico assistido: o classificador nomeia a falha catalogada mais provável quando há evidência suficiente.",
           "Consulta unificada: dados, histórico e procedimentos em uma única pergunta, com as fontes visíveis.",
           "Honestidade sobre os limites: o assistente pede esclarecimentos, declara quando não há informação e remete decisões de risco ao responsável."]),
       H2("1.3 Escopo e funcionalidades"),
       P("O escopo cobre 25 motores simulados, cinco sensores, 100 dias de operação e um corpus técnico com 33 documentos. Estado de cada funcionalidade:")]
st += [T([["Funcionalidade", "Estado", "Evidência"],
          ["Detector de anomalias não supervisionado (Isolation Forest), com baseline por motor", "Implementado e validado", f"F1 {f3(ma['f1'])}, ROC-AUC {f3(ma['roc_auc'])} no teste temporal (seção 4); métricas da Sprint 3 reproduzidas pelo serviço de produção"],
          ["Faixas de severidade (baixo, médio, alto) do score", "Implementado e validado", "Severidade simulada média por faixa: " + ", ".join(f"{k} {str(v).replace('.', ',')}%" for k, v in ma["severidade_real_media_por_faixa"].items())],
          ["Classificador de falhas (4 classes)", "Implementado e validado (dados sintéticos)", f"Acurácia {pc(mc['comparacao_modelos']['Random Forest']['acuracia'])}, F1 macro {f3(mc['comparacao_modelos']['Random Forest']['f1_macro'])}"],
          ["RAG sobre documentação técnica (TF-IDF, filtros por falha e ativo)", "Implementado e validado", f"hit@1 {pc(mr['hit_at_1'], 0)}, hit@3 {pc(mr['hit_at_3'], 0)}, abstenção correta {pc(mr['abstencao_correta'], 1)}"],
          ["Consultas sobre sensores, anomalias, falhas, manutenção e ranking de motores", "Implementado e validado", "13 cenários automatizados, todos aprovados (seção 7)"],
          ["Interface web (Streamlit) com filtros de ativo e período, fontes e trilha de ferramentas", "Implementado e validado", "Capturas de tela reais (seção 7)"],
          ["Modo offline (regras + redator determinístico)", "Implementado e validado", "Usado em todos os testes desta documentação"],
          ["Modo Claude com function calling", "Implementado, validação parcial", "Laço de ferramentas testado com cliente simulado; não foi executado contra a API real neste ambiente (sem chave)"],
          ["Avaliação de leitura pontual informada pelo usuário", "Implementado, validação parcial", "Ferramenta testada diretamente; exposta no modo Claude, sem regra de linguagem natural no modo offline"],
          ["Recuperação por embeddings (comparação com TF-IDF)", "Avaliado experimentalmente, não integrado", "Notebook de apoio executado no Colab; resultado misto, seção 5.8"],
          ["Dados reais da Forzy, autenticação, deploy", "Pendência", "Seção 9"]], [6.0, 3.4, 8.1]), PageBreak()]

# ------------------------------------------------------------------ 2
st += [H1("2. Documentação dos dados")]
st += [P("**Todos os dados desta solução são simulados.** A extração da base histórica da Forzy não pôde ser concluída. A base foi gerada pelo script `scripts/gerar_banco_anomalias.py` "
         "(semente fixa 101); regenerá-la produz leituras idênticas às entregues (verificado comparando as 360.000 linhas). O esquema completo está em `BANCO_ANOMALIAS.md`."),
       T([["Fonte", "Formato e local", "Conteúdo", "Origem"],
          ["Sensores", "Tabela `leituras` (SQLite, `dados/motor_anomalias.db`)", "360.000 linhas: 25 motores × 14.400 leituras, 1 a cada 10 min, de 01/01/2026 00:00 a 10/04/2026 23:50 (100 dias)", "**Simulada**"],
          ["Cadastro dos ativos", "Tabela `motores`", "fabricante (WEG, Siemens, ABB, Toshiba), modelo, potência (7,9 a 21,9 kW), ano de instalação (2018 a 2025), planta (Norte, Sul, Leste), criticidade (Alta, Média, Baixa)", "**Simulada**"],
          ["Histórico operacional", "Tabela `eventos_manutencao`", "70 eventos de manutenção preventiva (data, tipo, descrição), a cada 25 a 42 dias por motor", "**Simulada**"],
          ["Registros de falhas", "Colunas ocultas de `leituras`: `tipo_falha_real`, `severidade_pct`, `anomalia_real`", "Falhas simuladas como rampas graduais (4 a 9 por motor). Usadas **somente** como gabarito de avaliação e como alvo do classificador; o detector não as vê", "**Simulada**"],
          ["Documentação técnica", "`docs_tecnicos/*.md` (8 documentos) + `fichas_ativos/` (25 fichas geradas do banco)", "4 POPs de troubleshooting, guia de sensores, critérios de severidade, manutenção preventiva, glossário e fichas dos ativos", "**Simulada** (escrita pela equipe a partir de boas práticas gerais)"]],
         [2.5, 4.4, 7.4, 3.2]), Spacer(1, 6),
       H2("2.1 Variáveis, unidades e identificação dos ativos"),
       T([["Variável", "Unidade", "Faixa nominal (simulada)", "Papel"],
          ["`rotacao_rpm`", "rpm", "1.700 a 1.850", "entrada dos modelos"], ["`vibracao_mm_s`", "mm/s (RMS)", "varia por motor", "entrada dos modelos"],
          ["`temperatura_c`", "°C (carcaça)", "60 a 75, com ciclo diário", "entrada dos modelos"], ["`corrente_a`", "A", "10 a 14", "entrada dos modelos"],
          ["`pressao_bar`", "bar (lubrificação)", "4 a 6", "entrada dos modelos"],
          ["`motor_id`", "—", "1 a 25", "identificação do ativo (chave estrangeira)"],
          ["`severidade_pct`, `anomalia_real` (≥ 35%), `tipo_falha_real`", "% / binário / texto", "—", "gabarito; nunca é feature do detector"]], [5.2, 3.0, 4.3, 5.0]), Spacer(1, 6),
       H2("2.2 Tratamentos aplicados"),
       *B(["Valores ausentes (queda aleatória de 0,25% por sensor e uma falha de comunicação de 6 a 14 h em 2 motores; medido: 0,31% de faltantes em cada sensor): interpolação linear por motor, preservando a continuidade das janelas móveis.",
           "Normalização por motor: z-score contra o baseline individual (média e desvio dos 3 primeiros dias, 432 leituras), guardado em `dados/baselines_por_motor.json`.",
           "Features de janela: média móvel de 1 h (6 leituras) e primeira diferença do z-score; no total, 15 features (5 sensores × 3).",
           "Divisão temporal: os primeiros 75% de cada motor para treino (270.000 linhas) e os últimos 25% para teste (90.000 linhas), sem embaralhamento.",
           "Fichas dos ativos geradas automaticamente do banco (cadastro, baseline e manutenções) para indexação no RAG."]),
       H2("2.3 Limitações dos dados"),
       *B(["Sintéticos: padrões, ruído e falhas seguem o gerador, não a física real dos equipamentos. Os resultados não se transferem automaticamente aos dados reais.",
           "Falhas com assinaturas bem separáveis entre si, o que favorece o classificador (seção 4).",
           "Um único período de 100 dias: não há sazonalidade anual nem mudança de regime de produção.",
           "Baseline calculado nos 3 primeiros dias, com a hipótese de que o motor estava saudável nesse intervalo.",
           "Documentos técnicos escritos pela equipe: não substituem manuais de fabricante nem procedimentos oficiais da Forzy."]), PageBreak()]

# ------------------------------------------------------------------ 3
st += [H1("3. Arquitetura da solução")]
st += [P("A interface recebe a pergunta e os filtros de ativo e período. O assistente interpreta a pergunta, decide quais ferramentas chamar e compõe a resposta. "
         "As ferramentas acessam o banco (somente leitura), aplicam os modelos treinados e consultam o índice RAG. Os modelos das sprints anteriores entram como ferramentas: "
         "o detector da Sprint 3 alimenta `avaliar_anomalias`, e o classificador de falhas é acionado por `diagnosticar_falha` apenas sobre as leituras em alerta, fluxo proposto na Sprint 3."),
       IMG(FIG / "arquitetura.png", 13.5, "Figura 1 — Arquitetura e fluxo de informações, da pergunta do usuário à resposta com fontes."),
       H2("3.1 Fluxo de informações"),
       *B(["**Entrada:** pergunta em texto livre + filtros opcionais (motor e período) na interface.",
           "**Interpretação:** extração de motor, período, sensores, falha citada e intenções (modo offline, por regras) ou decisão do Claude por function calling (modo llm).",
           "**Execução das ferramentas:** consulta SQL, cálculo de score de anomalia, classificação da falha e busca no índice RAG.",
           "**Composição:** o redator determinístico (offline) ou o Claude (llm) escreve a resposta usando apenas os resultados das ferramentas.",
           "**Saída:** texto, fontes consultadas, trilha de ferramentas executadas e aviso ao responsável quando aplicável."]),
       H2("3.2 Componentes, tecnologias e responsabilidades"),
       T([["Componente", "Arquivo", "Tecnologia", "Responsabilidade"],
          ["Acesso a dados", "`forzy/dados.py`", "SQLite, pandas", "Leituras, cadastro e eventos; conexão somente leitura"],
          ["Serviço de anomalias", "`forzy/anomalia.py`", "scikit-learn", "Reaplica o pipeline da Sprint 3: z-score, janelas, scaler e Isolation Forest; score, alerta, severidade, sensores responsáveis, persistência, tendência"],
          ["Classificador", "`forzy/classificador.py`", "scikit-learn", "Falha mais provável sobre leituras em alerta (mín. 6 alertas e confiança ≥ 55%)"],
          ["RAG", "`forzy/rag.py`", "TF-IDF (scikit-learn)", "Divisão em trechos, índice, recuperação com filtros e porta de relevância"],
          ["Ferramentas", "`forzy/ferramentas.py`", "Python", "7 funções com esquema para tool use; devolvem dados e fontes, nunca texto inventado"],
          ["Interpretador", "`forzy/interpretador.py`", "Regras e regex", "Motor, período, sensores, falha, intenções e ações de risco (modo offline)"],
          ["Redator", "`forzy/redator.py`", "Python", "Texto em pt-BR a partir dos resultados, sem acrescentar dados"],
          ["Assistente", "`forzy/assistente.py`", "Python", "Orquestração, esclarecimentos, ausência de dados, contexto da conversa, avisos"],
          ["Gerador Claude", "`forzy/llm.py`", "API Anthropic (tool use)", "Laço de function calling; fontes anexadas pelo código, não pelo modelo"],
          ["Interface", "`app/streamlit_app.py`, `forzy/cli.py`", "Streamlit", "Chat, filtros de ativo e período, exemplos, fontes e ferramentas"]], [2.6, 3.5, 2.9, 8.5]), PageBreak()]

# ------------------------------------------------------------------ 4
mrf = mc["comparacao_modelos"]; rel = mc["relatorio_rf"]; cm_ = ma["matriz_confusao"]
st += [H1("4. Documentação dos modelos de inteligência artificial")]
st += [P("**Observação sobre a Sprint 2.** O repositório recebido contém os artefatos da Sprint 3, mas não o `chatbot.py`, o `motor.db` nem o modelo da Sprint 2. Por isso o classificador de falhas foi **retreinado** nesta sprint "
         "sobre a base da Sprint 3, com as mesmas quatro classes. As métricas da Sprint 2 não foram reproduzidas."),
       H2("4.1 Baseline operacional (estatístico)"),
       P("Para cada motor, média e desvio-padrão de cada sensor nos 3 primeiros dias de operação. Cada leitura vira um z-score relativo ao próprio motor, e não a um limiar global, porque a análise exploratória "
         "mostrou variação relevante entre motores. Os valores estão em `dados/baselines_por_motor.json` e são exibidos nas respostas (média ± desvio e z médio)."),
       H2("4.2 Detector de anomalias (Isolation Forest)"),
       T([["Item", "Descrição"],
          ["Variáveis", "15 features: z-score, média móvel de 1 h e variação, para rotação, vibração, temperatura, corrente e pressão. Rótulos de falha e severidade não entram."],
          ["Preparação", "Interpolação por motor; z-score por baseline; janelas por motor; StandardScaler ajustado no treino."],
          ["Treino", "300 árvores, `contamination` = 8%, semente 42, 270.000 leituras de treino (primeiros 75% de cada motor). Sem rótulos."],
          ["Avaliação", "Últimos 25% de cada motor (90.000 leituras), com `anomalia_real` como gabarito."],
          ["Comparação", "Local Outlier Factor treinado em amostra de 20.000 leituras: ROC-AUC 0,504 (próximo do acaso). Escolha do Isolation Forest justificada por ser não supervisionado, lidar com 15 variáveis, ter custo baixo e gerar score contínuo."]], [3.0, 14.5]), Spacer(1, 6),
       T([["Precisão", "Recall", "F1", "ROC-AUC", "PR-AUC", "Matriz de confusão (verd. neg. / falso pos. / falso neg. / verd. pos.)"],
          [f3(ma["precisao"]), f3(ma["recall"]), f3(ma["f1"]), f3(ma["roc_auc"]), f3(ma["pr_auc"]), f"{cm_[0][0]:,} / {cm_[0][1]} / {cm_[1][0]} / {cm_[1][1]:,}".replace(",", ".")]], [1.8, 1.8, 1.6, 1.8, 1.8, 8.7]),
       P("Estas métricas foram **recalculadas pelo serviço de produção** (`scripts/validar_anomalias.py`, fora do notebook) e coincidem com as da Sprint 3, o que valida a integração dos artefatos. "
         "Parte dos falsos positivos e negativos é esperada: o gabarito só marca anomalia com severidade ≥ 35%, enquanto o modelo detecta desvios na fase inicial da rampa."),
       IMG(FIG / "anomalias_metricas.png", 16.5, "Figura 2 — Detector de anomalias no conjunto de teste temporal."),
       H2("4.3 Faixas de severidade"),
       P(f"Score ≤ {f3(ma['limiar_alerta'])} (limiar aprendido): **baixo**. Entre {f3(ma['limiar_alerta'])} e {f3(ma['limiar_alto'])}: **médio**. Score ≥ {f3(ma['limiar_alto'])} (percentil 75 dos scores dos alertas do treino, calculado sem rótulos): **alto**. "
         "Validação contra a severidade simulada no teste: média de " + ", ".join(f"{v}% na faixa {k}".replace(".", ",") for k, v in ma["severidade_real_media_por_faixa"].items()) + "."),
       IMG(FIG / "motor5_serie.png", 14.5, "Figura 3 — Motor 5, últimos 30 dias: sensores, score de anomalia e alertas do modelo contra o gabarito simulado."),
       H2("4.4 Classificador de falhas"),
       T([["Item", "Descrição"],
          ["Alvo e variáveis", "`tipo_falha_real` (Desbalanceamento, Falha mecânica, Superaquecimento, Vazamento de pressão); as mesmas 15 features do detector."],
          ["Dados", f"Leituras com anomalia confirmada (severidade ≥ 35%): {mc['n_treino']:,} no treino e {mc['n_teste']:,} no teste, com a mesma divisão temporal.".replace(",", ".")],
          ["Modelos comparados", "Baseline de classe majoritária, regressão logística e Random Forest (300 árvores, `min_samples_leaf` = 3, classes balanceadas, semente 42)."],
          ["Justificativa", "O Random Forest teve o melhor resultado, é robusto a escalas e fornece importâncias. A regressão logística ficou muito próxima, sinal de que as classes são quase linearmente separáveis nos dados sintéticos."]], [3.0, 14.5]), Spacer(1, 6),
       T([["Modelo", "Acurácia", "F1 macro"]] + [[k, pc(v["acuracia"]), f3(v["f1_macro"])] for k, v in mrf.items()], [7, 3, 3]),
       P(f"Por classe (Random Forest, F1): " + "; ".join(f"{k} {f3(rel[k]['f1-score'])}" for k in mc["classes"]) + f". Acurácia sobre todas as leituras em alerta do teste, incluindo severidades baixas ({mc['n_leituras_em_alerta_teste']:,} leituras): {pc(mc['acuracia_leituras_em_alerta_teste'])}.".replace(",", ".")),
       P("Os erros se concentram nas leituras de severidade baixa (início da rampa de degradação). Acurácia por faixa de severidade simulada, medida no notebook de apoio: **9,4%** abaixo de 10% (32 leituras), **90,9%** de 10% a 35% (711), **99,7%** de 35% a 50% (727) e **100%** acima de 50% (6.845). Ou seja, a acurácia global alta vem das leituras de severidade média e alta."),
       P("**Ressalva importante:** acurácia próxima de 100% reflete a separabilidade das falhas **no gerador sintético**, e não desempenho esperado em dados reais. O resultado só indica que o pipeline funciona de ponta a ponta."),
       IMG(FIG / "classificador_confusao.png", 8.5, "Figura 4 — Matriz de confusão do classificador no teste."),
       H2("4.5 Regras de uso dos modelos no assistente"),
       *B(["O diagnóstico só é calculado se houver alertas (mínimo de 6 leituras em alerta, cerca de 1 hora). Caso contrário, o assistente declara evidência insuficiente.",
           "A confiança do diagnóstico é a probabilidade média sobre as leituras em alerta do período; abaixo de 55% o resultado é apresentado como inconclusivo.",
           "Se a segunda classe tiver 25% ou mais, o assistente avisa que há mais de um padrão no período."]), PageBreak()]

# ------------------------------------------------------------------ 5
st += [H1("5. Documentação da arquitetura RAG")]
st += [IMG(FIG / "rag.png", 11.5, "Figura 5 — Indexação e recuperação de contexto."),
       H2("5.1 Preparação e indexação"),
       *B(["**Corpus:** 8 documentos Markdown com metadados em front matter (`titulo`, `tipo_documento`, `falha`, `sensores`, `simulado`) e 25 fichas de ativo geradas do banco (`motor_id` nos metadados).",
           "**Divisão:** por seção (`##`); seções acima de 900 caracteres são quebradas por parágrafo ou item, com sobreposição de 150 caracteres. Resultado: **115 trechos** de 33 documentos (maior trecho: 546 caracteres; mediana: 300; portanto nenhum precisou ser quebrado).",
           "**Representação:** TF-IDF com unigramas e bigramas, sem acentos, minúsculas, stopwords do português e `sublinear_tf`; 2.346 termos. Cada trecho recebe o título do documento e da seção como prefixo.",
           "**Índice:** `indice_rag/indice_tfidf.joblib`, gerado por `scripts/construir_indice.py`."]),
       H2("5.2 Recuperação e filtros"),
       *B(["Similaridade do cosseno entre a consulta e os trechos.",
           "**Porta de relevância:** se nenhum trecho da base atinge cosseno de 0,12, a ferramenta devolve ausência de informação e o assistente não responde com conteúdo próprio.",
           "**Filtro por falha:** quando a falha é conhecida (citada pelo usuário ou diagnosticada), a busca se restringe ao POP daquela falha e devolve até 4 seções (verificações, inspeção, ações, escalonamento).",
           "**Filtro por ativo:** as fichas dos ativos só são recuperáveis quando o motor é informado, e apenas a ficha do motor pedido.",
           "**Filtro por período:** aplica-se às **ferramentas de dados** (SQL), não ao índice de documentos, que não tem dimensão temporal. O período vem da pergunta ou do filtro da interface; sem período, o padrão é de 7 dias (30 no ranking) contados do fim dos dados."]),
       H2("5.3 Como os dados operacionais e os resultados dos modelos chegam ao assistente"),
       P("Dados operacionais e saídas dos modelos **não** são indexados como texto. São expostos como ferramentas: `consultar_sensores`, `historico_manutencao`, `ranking_motores`, `avaliar_anomalias`, `diagnosticar_falha` e `avaliar_leitura_pontual`. "
         "Cada uma devolve números e uma lista de fontes. A recuperação de documentos é a ferramenta `buscar_documentacao`. Essa separação evita que valores numéricos sejam parafraseados incorretamente a partir de texto indexado."),
       H2("5.4 Modelos utilizados"),
       T([["Papel", "Modelo", "Observação"],
          ["Geração (modo llm)", "`claude-sonnet-5-5`, configurável em `FORZY_LLM_MODELO`", "Function calling com até 6 iterações; não executado contra a API real neste ambiente"],
          ["Geração (modo offline)", "Redator determinístico (`forzy/redator.py`)", "Sem LLM; usado em todos os testes documentados"],
          ["Recuperação", "TF-IDF lexical", "**O sistema entregue não usa modelo de embeddings.** Escolha deliberada: sem dependência externa e totalmente reproduzível. A comparação experimental com embeddings está na seção 5.8"],
          ["Recuperação (experimento, não integrado)", "`paraphrase-multilingual-MiniLM-L12-v2`", "Usado apenas no notebook de apoio para comparar com o TF-IDF (seção 5.8)"],
          ["Anomalias e falhas", "Isolation Forest e Random Forest", "Seção 4"]], [3.4, 6.1, 8.0]),
       H2("5.5 Instruções de geração das respostas (modo llm)"),
       P("O prompt de sistema (`forzy/llm.py`) determina: responder em português; usar sempre as ferramentas e nunca inventar valores, datas, scores ou procedimentos; pedir o motor quando a pergunta e o contexto não o identificam; "
         "declarar ausência de informação em vez de completar com conhecimento próprio; não afirmar diagnóstico quando a ferramenta indica evidência insuficiente ou confiança baixa; tratar anomalia como desvio e não como falha confirmada; "
         "citar o documento e a seção dos procedimentos; remeter decisões de risco ao técnico ou engenheiro responsável, mencionando LOTO; interpretar períodos relativos a partir do fim dos dados, que o prompt informa."),
       H2("5.6 Apresentação das fontes"),
       P("Cada resposta lista as fontes consultadas: consulta ao banco (tabela, motor e intervalo), artefato de modelo usado e documento com seção (por exemplo, `POP-03_Falha_Mecanica.md › Ações corretivas típicas`). "
         "Na interface, as fontes e a trilha de ferramentas (nome, entrada e resumo) ficam em seções expansíveis. No modo llm, a lista é montada pelo código a partir dos resultados das ferramentas, e não escrita pelo modelo."),
       H2("5.7 Avaliação da recuperação"),
       P(f"Conjunto rotulado de {mr['n_com_resposta']} consultas com documento esperado e {mr['n_sem_resposta']} consultas sem resposta na base (`scripts/avaliar_rag.py`). "
         f"Resultados: hit@1 = {pc(mr['hit_at_1'], 0)}, hit@3 = {pc(mr['hit_at_3'], 0)} e abstenção correta = {pc(mr['abstencao_correta'], 1)} ({int(mr['abstencao_correta'] * mr['n_sem_resposta'])} de {mr['n_sem_resposta']}). "
         "**Erros no hit@1 (4 de 20).** (1) \"quando escalonar para o engenheiro de manutenção\": o documento esperado ficou entre os 3 primeiros, mas atrás do POP-01. (2) \"faixa nominal de temperatura da carcaça\" e (3) \"quem decide desligar o motor\": o POP-02 veio em 1º lugar e o documento esperado ficou fora dos 3 primeiros (são os 2 erros de hit@3); o POP-02 também contém essas informações, então são acertos parciais contados como erro por haver um único documento esperado. (4) \"alerta persistente de 30 minutos é ruído de sensor\": o Glossário veio à frente do Guia de sensores, e ambos definem persistência. "
         "**Abstenção (7 de 8):** a consulta não recusada foi \"capacidade do reservatório de óleo em litros\", que recuperou o POP-04 apenas por coincidência de termos (cosseno 0,241), embora a capacidade não conste em nenhum documento. Esse falso positivo lexical é uma limitação conhecida (seção 9)."),
       IMG(FIG / "rag_metricas.png", 7.5, "Figura 6 — Métricas da recuperação."),
       H2("5.8 Experimento com embeddings (notebook de apoio)"),
       P("Para testar a melhoria prevista na seção 9.2, o notebook `notebooks/Comprovacao_Sprint4_Colab.ipynb` (executado no Google Colab, sem chave de API) comparou três recuperadores sobre os mesmos 115 trechos: **TF-IDF** (o sistema entregue), **embeddings** do modelo `paraphrase-multilingual-MiniLM-L12-v2` e um **híbrido** (fusão por Reciprocal Rank Fusion com pesos iguais, porta de relevância pelos embeddings). O experimento **não foi integrado** ao código do assistente. Os valores abaixo vêm das saídas do notebook (`evidencias/embeddings_colab.json`)."),
       T([["Conjunto principal (20 com resposta + 8 sem)", "hit@1", "hit@3", "Abstenção correta"],
          ["TF-IDF (limiar 0,12)", pc(emb["principal"]["TF-IDF (projeto)"]["hit1"], 0), pc(emb["principal"]["TF-IDF (projeto)"]["hit3"], 0), pc(emb["principal"]["TF-IDF (projeto)"]["abstencao"], 1)],
          ["Embeddings (limiar 0,572)", pc(emb["principal"]["Embeddings"]["hit1"], 0), pc(emb["principal"]["Embeddings"]["hit3"], 0), pc(emb["principal"]["Embeddings"]["abstencao"], 1)],
          ["Híbrido (RRF)", pc(emb["principal"]["Híbrido (RRF)"]["hit1"], 0), pc(emb["principal"]["Híbrido (RRF)"]["hit3"], 0), pc(emb["principal"]["Híbrido (RRF)"]["abstencao"], 1)]], [7.5, 3.0, 3.0, 4.0]), Spacer(1, 5),
       T([["Conjunto extra, fora da calibração (6 paráfrases + 4 fora do escopo)", "hit@1", "hit@3", "Abstenção correta"],
          ["TF-IDF", pc(emb["extra"]["TF-IDF (projeto)"]["hit1"], 0), pc(emb["extra"]["TF-IDF (projeto)"]["hit3"], 0), pc(emb["extra"]["TF-IDF (projeto)"]["abstencao"], 0)],
          ["Embeddings", pc(emb["extra"]["Embeddings"]["hit1"], 0), pc(emb["extra"]["Embeddings"]["hit3"], 0), pc(emb["extra"]["Embeddings"]["abstencao"], 0)],
          ["Híbrido (RRF)", pc(emb["extra"]["Híbrido (RRF)"]["hit1"], 0), pc(emb["extra"]["Híbrido (RRF)"]["hit3"], 0), pc(emb["extra"]["Híbrido (RRF)"]["abstencao"], 0)]], [7.5, 3.0, 3.0, 4.0]),
       P("**Leitura dos resultados.**"),
       *B(["Os embeddings **não melhoraram o hit@1** (70% contra 80%) e melhoraram um pouco o hit@3 (95% contra 90%, diferença de uma consulta em 20).",
           "O ganho apareceu na **rejeição de consultas fora do escopo**: os embeddings recusaram as 4 consultas do conjunto extra, enquanto o TF-IDF respondeu a duas (\"salário de um técnico de manutenção\" e \"capacidade do tanque de óleo\"); também recusaram o falso positivo \"capacidade do reservatório de óleo\" (cosseno 0,493 abaixo do limiar de 0,572). No conjunto principal a taxa foi igual (87,5%), porque outra consulta sem resposta ainda passou.",
           "O limiar dos embeddings, calibrado para responder a todas as 20 consultas principais, ficou alto e recusou 2 das 6 paráfrases legítimas. O TF-IDF também recusou 2 (outras duas).",
           "Os métodos erram em pontos diferentes: o TF-IDF acerta com palavras em comum (\"óleo\", \"pressão\", \"rotor\") e os embeddings acertaram \"frequência das revisões\" e \"acionar o engenheiro\". A fusão simples por RRF não aproveitou essa complementaridade e foi pior nas paráfrases (17%)."]),
       P("**Cuidados.** A calibração dos limiares foi feita nas próprias consultas do conjunto principal (otimista); o conjunto extra tem apenas 10 consultas; foi testado um único modelo de embeddings e uma única forma de fusão. Os números orientam a decisão, mas não a encerram."),
       P("**Conclusão.** Com este modelo e esta calibração, a troca do TF-IDF por embeddings **não se justifica pelo ranking**; o benefício demonstrado é a melhor rejeição de consultas sem resposta na base. Por isso a melhoria foi mantida como pendência (seções 7.2 e 9.2) e não como mudança já validada."), PageBreak()]

# ------------------------------------------------------------------ 6
st += [H1("6. Documentação funcional do assistente")]
st += [H2("6.1 Funcionalidades"),
       *B(["Estado de um motor: anomalias, diagnóstico provável e tabela de sensores contra o baseline (\"Como está o motor 5?\").",
           "Falha ou anomalia com diagnóstico (\"Qual é a falha provável do motor 5?\").",
           "Histórico de manutenção: última revisão, dias desde então e intervalo médio.",
           "Ranking de motores por proporção de leituras em alerta.",
           "Procedimentos técnicos e conceitos, recuperados dos documentos com a fonte.",
           "Combinação de dados e documentação (\"O que devo fazer no motor 5?\").",
           "Perguntas de acompanhamento que reaproveitam o motor da conversa (\"E a temperatura dele?\").",
           "Filtros de ativo e período na barra lateral."]),
       H2("6.2 Como usar a interface"),
       *B(["1. Execute `streamlit run app/streamlit_app.py` e abra `http://localhost:8501`.",
           "2. (Opcional) Na barra lateral, escolha um motor e/ou marque \"Filtrar por período\". Os filtros valem como padrão quando a pergunta não os informa.",
           "3. Digite a pergunta no campo inferior ou clique em um dos exemplos.",
           "4. Leia a resposta e abra \"Fontes consultadas\" e \"Ferramentas executadas\" para verificar a origem de cada informação.",
           "5. Use \"Limpar conversa\" para reiniciar. O modo de geração (offline ou llm) e o intervalo dos dados aparecem na barra lateral."]),
       H2("6.3 Exemplos de perguntas e respostas"),
       T([["Pergunta", "Resposta do assistente (resumo)"],
          ["Como está o motor 3?", "Mostra 0,1% das leituras em alerta, alerta isolado e não persistente, tendência estável; não emite diagnóstico por falta de alertas; tabela de sensores."],
          ["O motor 5 está com vibração alta. Qual é a falha provável?", "26,2% de alertas, vibração +11,6 desvios acima do baseline, diagnóstico Falha mecânica (95,0%), fontes e aviso ao responsável."],
          ["Quando foi a última manutenção do motor 7?", "Lista 29/01, 10/03 e 07/04/2026; última há 3 dias do fim dos dados; intervalo médio de 34 dias."],
          ["Quais motores têm mais anomalias?", "Tabela dos 5 motores com maior % de alertas nos últimos 30 dias, com severidade de pico, planta e criticidade."],
          ["O que fazer se o motor 1 está superaquecendo?", "Anomalias e diagnóstico do motor 1, mais as seções do POP da falha diagnosticada, com o aviso de LOTO e de decisão do responsável."],
          ["O que é LOTO?", "Definição do glossário, com a fonte `Glossario.md`."]], [6.0, 11.5]),
       H2("6.4 Perguntas ambíguas, ausência de informação e avaliação profissional"),
       T([["Situação", "Comportamento"],
          ["Pergunta ambígua (sem motor e sem contexto)", "Não consulta dados; pede o motor (1 a 25) com um exemplo. Se há motor na conversa ou nos filtros, usa-o e informa isso na resposta."],
          ["Motor inexistente", "Informa que o motor não existe e qual o intervalo válido."],
          ["Período sem dados", "Informa o período pedido e a cobertura da base (01/01/2026 a 10/04/2026). Datas inválidas geram pedido de correção."],
          ["Informação fora da documentação", "A porta de relevância bloqueia a resposta; o assistente diz que não encontrou a informação, não inventa e orienta consultar o manual do fabricante ou o responsável."],
          ["Poucos alertas ou confiança baixa", "Não sugere diagnóstico; explica a evidência insuficiente. Se há dois padrões, avisa."],
          ["Fora do escopo", "Recusa com gentileza e lista os temas atendidos."],
          ["Decisões de risco (desligar, intervir, continuar operando)", "Apresenta os dados de apoio, declara que não cabe ao assistente autorizar ou vetar a operação e remete ao técnico ou engenheiro responsável, com LOTO e profissional habilitado."],
          ["Período não informado", "Usa os últimos 7 dias dos dados e informa isso na resposta."]], [5.2, 12.3]), PageBreak()]

# ------------------------------------------------------------------ 7
def exc(txt, n=16):
    ls = [l for l in txt.split("\n") if l.strip() and not l.startswith("|") and not l.startswith("_Base")]
    out = ls[:n]
    return "\n".join(out)
def cena(id_):
    return next(c for c in cen if c["id"] == id_)
st += [H1("7. Testes e resultados")]
ok = sum(c["aprovado"] for c in cen)
st += [P(f"**Método.** Os testes executam o assistente em modo offline contra o banco, os modelos e o índice reais. Cada cenário define entrada, resultado esperado e verificações automáticas (status, ferramentas acionadas e conteúdo). "
         f"Os cenários C1 e C2 comparam o diagnóstico com o **gabarito oculto** (falha real dominante nas leituras em alerta do período). Resultado: **{ok} de {len(cen)} cenários aprovados**, além de 10 testes de componentes (23 testes pytest no total). "
         "Registro completo em `evidencias/cenarios.md` e `evidencias/cenarios.json`. As capturas de tela são da interface real em execução."),
       T([["#", "Cenário", "Entrada", "Esperado", "Obtido", "Resultado"]] +
         [[c["id"], c["titulo"], c["pergunta"], c["esperado"], f"status `{c['status_obtido']}`; ferramentas: " + (", ".join(c["ferramentas"]) or "nenhuma"), "Aprovado" if c["aprovado"] else "Reprovado"] for c in cen],
         [1.0, 2.6, 3.4, 4.5, 4.0, 2.0]), PageBreak()]
for cid, tela, analise in [
    ("C1", "c1_falha", "O detector sinalizou alertas persistentes e o classificador apontou a mesma falha do gabarito. A resposta explicita a confiança, mostra os sensores responsáveis e lembra que a decisão é do responsável. "
                       "A pergunta mencionava vibração, mas os sensores que mais se afastaram foram rotação e vibração, coerente com falha mecânica. O assistente mostrou o que o dado indica, sem apenas repetir a hipótese do usuário."),
    ("C2", "c2_docs", "A consulta combinou dados operacionais (alertas, diagnóstico) e documentação (seções do POP-03 filtradas pela falha diagnosticada), com fontes citadas e menção a LOTO e escalonamento. "
                      "Nenhum procedimento foi gerado pelo modelo: todo o conteúdo veio dos trechos recuperados."),
    ("C3", "c3_sem_info", "A informação (torque de aperto de um parafuso de modelo específico) não consta na documentação. A porta de relevância evitou a recuperação de trechos apenas vagamente relacionados, e o assistente declarou a ausência de informação sem inventar valores.")]:
    c = cena(cid)
    st += [H2(f"{cid} — {c['titulo']}  ({'APROVADO' if c['aprovado'] else 'REPROVADO'})"),
           P(f"**Entrada:** {c['pergunta']}"), P(f"**Resultado esperado:** {c['esperado']}"),
           P("**Resultado obtido (trecho do registro de execução):**"), RESP(exc(c["resposta"], 11 if cid != "C3" else 8).replace("**", "")),
           P(f"Verificações: " + "; ".join(f"{'✔' if v else '✘'} {n}" for n, v in c["checks"]) + f". Ferramentas: {', '.join(c['ferramentas'])}. Tempo: {str(c['tempo_s']).replace('.', ',')} s."),
           P(f"**Análise da equipe:** {analise}"),
           IMG(recortar_tela(TEL / f"{tela}.png"), 14.5, f"Figura — Captura de tela da interface no cenário {cid}.")]
    if cid != "C3": st += [PageBreak()]
st += [PageBreak(), H2("Cenário adicional C4 — pergunta ambígua"), IMG(recortar_tela(TEL / "c4_ambigua.png"), 11, "Captura de tela do cenário C4: o assistente pede o motor antes de consultar dados."),
       H2("7.1 Defeitos encontrados durante os testes e correções"),
       P("Os testes foram executados desde as primeiras versões e revelaram problemas reais, corrigidos antes desta entrega:"),
       T([["Defeito observado", "Causa", "Correção"],
          ["\"Qual a previsão do tempo amanhã?\" era tratada como manutenção e pedia o motor", "A palavra-chave `revisao` casava dentro de `previsao`", "Palavras-chave passaram a casar apenas no início de palavra (teste de regressão em `test_componentes.py`)"],
          ["Pergunta sobre torque de parafuso retornava trechos do POP-03 como se respondessem", "O filtro por falha (\"mancal\") desligava o limite de relevância", "Porta de relevância na base inteira antes de qualquer filtro (cenário C3)"],
          ["\"O que é o baseline?\" e \"Qual o intervalo de manutenção?\" pediam o motor", "Intenções de dados capturavam perguntas conceituais", "Palavras de conceito (intervalo, periodicidade, o que é) direcionam para a documentação"],
          ["\"Como está o motor 1?\" acionava procedimentos", "O termo `como ` era tratado como pedido de procedimento", "Substituído por expressões específicas (\"como corrigir\", \"como tratar\"...)"],
          ["\"Posso continuar operando o motor 5 com vibração alta?\" devolvia só a tabela de sensores", "Intenção de risco não acionava anomalias e diagnóstico", "Ação de risco passa a acionar anomalias e diagnóstico, e a resposta declara que a decisão é do responsável"],
          ["\"O que é LOTO?\" sem resposta", "O termo só aparecia em trechos longos dos POPs", "Criação do glossário com definições curtas"],
          ["Cenário C12 reprovado na 1ª execução", "Erro de desenho do teste: a janela escolhida continha uma falha real do motor 3 e o assistente estava certo", "Janela trocada para os últimos 7 dias (1 alerta isolado)"]], [5.6, 5.0, 6.9]),
       H2("7.2 Pendências (funcionalidades não implementadas ou não validadas)"),
       *B(["**Execução contra a API real do Claude:** o código do modo llm existe e o laço de ferramentas foi testado com cliente simulado, mas não houve chamada real. Recomenda-se repetir os cenários C1 a C13 com `ANTHROPIC_API_KEY` e registrar os resultados.",
           "Integração de embeddings ao recuperador: avaliada no notebook de apoio (seção 5.8), sem ganho de hit@1 com o modelo testado. A decisão depende de um conjunto de consultas maior, de outros modelos e de fusão ponderada.",
           "Cenários com dados e documentos reais da Forzy; validação por especialistas de manutenção.",
           "Regras de linguagem natural para informar leituras isoladas no modo offline (a ferramenta existe).",
           "Comparação de mais de 3 motores por pergunta; memória de conversa além do motor corrente.",
           "Autenticação, registro de uso e feedback do usuário, implantação em servidor."]), PageBreak()]

# ------------------------------------------------------------------ 8
st += [H1("8. Manual de instalação e execução")]
st += [H2("8.1 Pré-requisitos"),
       *B(["Python 3.11 ou superior e `pip`; cerca de 150 MB livres.", "Opcional: chave da API da Anthropic (modo llm). Sem ela, o assistente funciona integralmente no modo offline.",
           "Para regenerar figuras e este PDF (opcional): Graphviz instalado no sistema e `requirements-dev.txt`."]),
       H2("8.2 Instalação e dependências"),
       COD("git clone " + REPO + ".git\ncd \"CS4 - Gen AI\"\npython -m venv .venv\nsource .venv/bin/activate        # Windows: .venv\\Scripts\\activate\npip install -r requirements.txt"),
       P("`scikit-learn` está fixado em 1.8.0 porque os artefatos `.joblib` da Sprint 3 foram serializados nessa versão. Esta instalação foi verificada em um ambiente virtual limpo, com os 23 testes aprovados."),
       H2("8.3 Variáveis de ambiente e serviços externos"),
       COD("cp .env.example .env      # Windows: copy .env.example .env"),
       T([["Variável", "Padrão", "Função"],
          ["`FORZY_MODO`", "`auto`", "`auto` usa Claude se houver chave; `offline` nunca usa rede; `llm` exige chave"],
          ["`ANTHROPIC_API_KEY`", "vazio", "Chave da API da Anthropic. Obtida no console da Anthropic; **nunca** deve ser versionada (o `.env` está no `.gitignore`)"],
          ["`FORZY_LLM_MODELO`", "`claude-sonnet-5-5`", "Modelo usado no modo llm"],
          ["`FORZY_DB_PATH`", "`dados/motor_anomalias.db`", "Caminho alternativo do banco"],
          ["`FORZY_RAG_TOP_K`, `FORZY_RAG_SCORE_MINIMO`", "3 e 0,12", "Quantidade de trechos e limiar de relevância"]], [4.5, 4.0, 9.0]),
       H2("8.4 Preparação dos dados (os artefatos já acompanham o repositório)"),
       COD("cd dados && python ../scripts/gerar_banco_anomalias.py && cd ..   # opcional: recria o banco (semente 101)\npython scripts/construir_indice.py         # fichas dos ativos + índice RAG\npython scripts/validar_anomalias.py        # reproduz métricas e calibra faixas de severidade\npython scripts/treinar_classificador.py    # treina o classificador de falhas\npython scripts/avaliar_rag.py              # avalia a recuperação"),
       H2("8.5 Inicialização e uso"),
       COD("streamlit run app/streamlit_app.py                           # interface web, http://localhost:8501\npython -m forzy.cli \"Como está o motor 5 nos últimos 7 dias?\"  # linha de comando\npython -m forzy.cli --modo offline                               # conversa interativa\npython -m pytest tests -q                                        # 23 testes\npython scripts/executar_cenarios.py                              # registro dos cenários"),
       H2("8.6 Problemas comuns"),
       T([["Sintoma", "Solução"],
          ["Aviso `InconsistentVersionWarning` do scikit-learn", "Instale a versão fixada: `pip install scikit-learn==1.8.0`"],
          ["`FORZY_MODO=llm exige ANTHROPIC_API_KEY`", "Defina a chave no `.env` ou use `FORZY_MODO=offline`"],
          ["Erro de arquivo `indice_tfidf.joblib` ausente", "Execute `python scripts/construir_indice.py`"],
          ["Falha de rede no modo llm", "O assistente volta ao modo offline e avisa na resposta"],
          ["Porta 8501 ocupada", "`streamlit run app/streamlit_app.py --server.port 8502`"]], [6.5, 11.0]), PageBreak()]

# ------------------------------------------------------------------ 9
st += [H1("9. Limitações e continuidade")]
st += [T([["Área", "Limitação conhecida", "Impacto"],
          ["Dados", "Base e documentos sintéticos; um único período de 100 dias; baseline nos 3 primeiros dias", "Métricas não se transferem aos dados reais; regime de operação diferente exige novo baseline"],
          ["Modelos", "Classificador com métricas próximas de 100% por separabilidade sintética; contaminação do Isolation Forest fixada em 8% com base na proporção observada; LOF fraco neste espaço", "Risco de superestimar o desempenho; calibração necessária com taxa real de falhas"],
          ["Modelos", "Diagnóstico agregado por período: uma janela com dois episódios mistura classes (observado no motor 1, com 64,8% e 34,1%). Dia a dia, o diagnóstico coincide com o gabarito: Falha mecânica em 04/04 e 05/04 e Superaquecimento de 06/04 em diante (em 08/04 havia só 4 alertas e o assistente não diagnosticou)", "Diagnóstico menos preciso em janelas longas; o assistente avisa quando há dois padrões"],
          ["Modelos", "O classificador erra principalmente em severidade baixa: 9,4% de acurácia abaixo de 10% de severidade e 90,9% entre 10% e 35% (seção 4.4)", "Diagnósticos no início da degradação são menos confiáveis que os de falhas já desenvolvidas"],
          ["Recuperação", "TF-IDF lexical, sem sinônimos nem semântica; falso positivo em \"capacidade do reservatório de óleo\"; hit@1 de 80% e erros em consultas parafraseadas. Embeddings (MiniLM) rejeitaram melhor consultas fora do escopo, mas não superaram o TF-IDF em hit@1 (seção 5.8)", "Consultas com palavras coincidentes podem trazer trecho não pertinente; paráfrases podem não ser encontradas"],
          ["Assistente", "Modo offline depende de regras de linguagem; formulações fora dos padrões podem pedir esclarecimento ou ser mal interpretadas; no máximo 3 motores por pergunta", "Cobertura de linguagem limitada; o modo llm mitiga, mas não foi validado com a API real"],
          ["Assistente", "Período relativo conta a partir do fim dos dados (10/04/2026), não da data atual", "Em produção com ingestão contínua, o fim dos dados acompanha o presente"],
          ["Segurança", "Sem autenticação, controle de acesso ou registro de auditoria", "Uso restrito a ambiente de demonstração"]], [2.4, 8.4, 6.7]), Spacer(1, 6),
       H2("9.1 Condições de uso"),
       *B(["Usar como apoio à investigação e à priorização, nunca como autoridade para parar, liberar ou intervir em equipamentos.",
           "Não usar em produção com a base sintética. Antes disso, retreinar baselines e modelos com dados reais e substituir o corpus pelos manuais e POPs oficiais.",
           "Revisar os alertas persistentes (30 minutos ou mais) com mais atenção que os pontuais."]),
       H2("9.2 Melhorias propostas e prioridade"),
       T([["Prioridade", "Ação", "Motivo"],
          ["1 (alta)", "Executar e registrar os cenários no modo Claude com a API real; ajustar o prompt conforme os resultados", "Fecha a principal lacuna de validação"],
          ["1 (alta)", "Ingerir dados e documentos reais da Forzy; recalibrar baseline, limiar e faixas", "Condição para qualquer uso operacional"],
          ["2 (média)", "Ampliar o conjunto de consultas (idealmente com perguntas reais de técnicos), testar outros modelos de embeddings e busca híbrida com pesos ajustados (por exemplo BM25 + embeddings), com limiar calibrado em dados separados", "O experimento da seção 5.8 mostrou ganho só na rejeição de consultas fora do escopo e nenhum ganho de hit@1; a fusão simples não ajudou"],
          ["2 (média)", "Diagnóstico por episódio (segmentar sequências de alertas) em vez de média do período", "Resolve a mistura de padrões"],
          ["3 (baixa)", "Autenticação, logs, feedback do usuário, implantação e monitoramento de deriva dos modelos", "Maturidade de produto"]], [2.4, 9.3, 5.8]), PageBreak()]

# ------------------------------------------------------------------ 10
st += [H1("10. Organização da entrega final")]
st += [P(f"A entrega é composta por este PDF e pelo código-fonte do projeto, disponível em **{REPO}** e no arquivo compactado entregue junto. O repositório contém `README.md` com a visão geral, a estrutura dos arquivos e as instruções de execução."),
       T([["Caminho", "Conteúdo"],
          ["`README.md`, `requirements.txt`, `requirements-dev.txt`, `.env.example`, `.gitignore`", "Visão geral, instalação, execução, dependências e modelo de configuração (sem credenciais)"],
          ["`forzy/`", "Pacote Python da solução"], ["`app/streamlit_app.py`", "Interface web"],
          ["`dados/`", "Banco SQLite (40 MB) e baselines por motor"], ["`modelos/`", "Isolation Forest, scaler, classificador de falhas e faixas de severidade"],
          ["`docs_tecnicos/`, `indice_rag/`", "Corpus do RAG (simulado), fichas dos ativos e índice"],
          ["`scripts/`", "Geração do banco, treino, índice, avaliações, figuras, telas e PDF"],
          ["`tests/`", "13 cenários e testes de componentes (pytest)"],
          ["`notebooks/`", "Análise exploratória e treinamento (Sprint 3) e `Comprovacao_Sprint4_Colab.ipynb`, notebook de apoio para Google Colab, entregue **com as saídas da execução**: reexecuta e verifica as afirmações deste PDF, inclusive a comparação TF-IDF × embeddings"],
          ["`evidencias/`", "Métricas em JSON, registro dos cenários, figuras e capturas de tela"],
          ["`documentacao/`", "Este PDF e o material da Sprint 3 (`sprint3/`)"], ["`BANCO_ANOMALIAS.md`", "Esquema do banco"]], [6.5, 11.0]),
       H2("10.1 Verificação de reprodutibilidade realizada"),
       *B(["Instalação a partir de `requirements.txt` em ambiente virtual limpo, seguida de 23 testes aprovados.",
           "Regeneração do banco com o script e a semente fixa: 360.000 leituras idênticas às entregues.",
           "Reprodução das métricas do detector da Sprint 3 pelo serviço de produção (F1 0,891; ROC-AUC 0,993).",
           "Notebook de apoio executado no Google Colab sem erros: 29 verificações confirmaram os números deste PDF; a 30ª, sobre embeddings, resultou em conclusão mista, documentada na seção 5.8.",
           "Imagens e telas deste documento geradas a partir de execuções reais, pelos scripts em `scripts/`."]),
       H2("10.2 Referências internas"),
       *B(["Documentação da Sprint 3: `documentacao/sprint3/Documentacao_Sprint3.docx.pdf` e `README_Sprint3.md`.",
           "Notebooks: `notebooks/analise_exploratoria_anomalias.ipynb` e `notebooks/treinamento_anomalias.ipynb` (Sprint 3).",
           "Notebook de apoio desta sprint: `notebooks/Comprovacao_Sprint4_Colab.ipynb` (com saídas). Não é uma nova implementação: reexecuta os artefatos entregues, confere os números do PDF e compara TF-IDF com embeddings (seção 5.8). Funciona sem chave de API."])]

# ------------------------------------------------------------------ build
def rodape(c, d):
    c.saveState(); c.setFont("D", 7.5); c.setFillColor(colors.HexColor("#777777"))
    if d.page > 1:
        c.drawString(2 * cm, 1.2 * cm, "Forzy · Assistente de Manutenção Preditiva · Sprint 4"); c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Página {d.page}")
    c.restoreState()
out = raiz / "documentacao" / "Documentacao_Final_Sprint4.pdf"
doc = BaseDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
                      title="Documentação Final — Assistente de Manutenção Preditiva (Sprint 4)", author="Octavio Augusto Ramalho Brandão Pires")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=rodape)])
doc.build(st); print("gerado", out)
