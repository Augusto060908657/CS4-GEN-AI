"""Gera as fichas dos ativos e constrói o índice RAG (indice_rag/indice_tfidf.joblib)."""
import json, subprocess, sys
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz))
subprocess.run([sys.executable, str(raiz / "scripts" / "gerar_fichas_ativos.py")], check=True)
from forzy import rag
print(json.dumps(rag.construir_indice(), indent=1))
