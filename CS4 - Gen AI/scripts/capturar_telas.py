"""Captura telas reais da interface Streamlit (requer: streamlit rodando em :8501 e playwright instalado)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out = Path(__file__).resolve().parent.parent / "evidencias" / "telas"; out.mkdir(parents=True, exist_ok=True)
PERGUNTAS = [("c1_falha", "O motor 5 está com vibração alta. Qual é a falha provável?"),
             ("c2_docs", "O que devo fazer no motor 5? Quais procedimentos de inspeção?"),
             ("c3_sem_info", "Qual o torque de aperto do parafuso do mancal do modelo XJ-900?"),
             ("c4_ambigua", "O motor está estranho?")]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1400, "height": 1800})
    for nome, q in PERGUNTAS:
        pg.goto("http://localhost:8501"); pg.wait_for_selector("textarea", timeout=30000)
        pg.fill("textarea", q); pg.keyboard.press("Enter")
        pg.wait_for_selector("text=Fontes consultadas", timeout=30000) if nome in ("c1_falha", "c2_docs") else pg.wait_for_timeout(5000)
        pg.wait_for_timeout(1500)
        pg.screenshot(path=str(out / f"{nome}.png"), full_page=False)
        print("ok", nome)
    b.close()
