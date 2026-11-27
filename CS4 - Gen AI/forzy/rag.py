"""Pipeline RAG: preparação, indexação e recuperação da documentação técnica.

Documentos .md (com front matter) -> divisão por seção (## ...) com limite de tamanho e sobreposição
-> índice TF-IDF (palavras 1-2 gramas, sem acentos, sublinear tf) -> recuperação por similaridade do cosseno
com filtros de metadados (tipo de documento, falha, ativo) e limiar mínimo de relevância.
"""
from __future__ import annotations
import re
import unicodedata
from dataclasses import dataclass, asdict
from pathlib import Path
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from . import config

TAMANHO_MAX = 900     # caracteres por trecho
SOBREPOSICAO = 150

STOPWORDS_PT = {"a","o","as","os","de","da","do","das","dos","e","em","no","na","nos","nas","um","uma","uns","umas",
    "para","por","com","sem","que","se","ao","aos","ou","como","qual","quais","quando","onde","sua","seu","suas",
    "seus","esta","este","esse","essa","isso","isto","ser","foi","sao","tem","ha","mais","muito","entre","sobre",
    "pelo","pela","pelos","pelas","me","meu","minha","eu","voce","nao","ja","so","tambem","la","aqui"}

def sem_acentos(txt: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", txt) if not unicodedata.combining(c))

def _preprocessar(txt: str) -> str:
    return sem_acentos(txt.lower())

@dataclass
class Trecho:
    id: str
    texto: str
    fonte: str          # nome do arquivo
    titulo_doc: str
    secao: str
    tipo_documento: str
    falha: str
    motor_id: int | None

def _ler_front_matter(conteudo: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", conteudo, re.S)
    if not m:
        return {}, conteudo
    meta = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2)

def _dividir_secao(texto: str) -> list[str]:
    if len(texto) <= TAMANHO_MAX:
        return [texto]
    partes, atual = [], ""
    for par in re.split(r"\n\s*\n|\n(?=\d+\.\s|- )", texto):
        if len(atual) + len(par) + 1 > TAMANHO_MAX and atual:
            partes.append(atual.strip())
            atual = atual[-SOBREPOSICAO:] + "\n" + par
        else:
            atual += "\n" + par
    if atual.strip():
        partes.append(atual.strip())
    return partes

def carregar_trechos(docs_dir: Path | None = None) -> list[Trecho]:
    docs_dir = docs_dir or config.DOCS_DIR
    trechos: list[Trecho] = []
    for arq in sorted(docs_dir.rglob("*.md")):
        meta, corpo = _ler_front_matter(arq.read_text(encoding="utf-8"))
        titulo_doc = meta.get("titulo", arq.stem)
        secoes = re.split(r"^## ", corpo, flags=re.M)
        introducao, resto = secoes[0], secoes[1:]
        blocos = [("Introdução", introducao)] + [(s.split("\n", 1)[0].strip(), s.split("\n", 1)[1] if "\n" in s else "") for s in resto]
        for nome_secao, texto in blocos:
            texto = re.sub(r"^# .*\n", "", texto).strip()
            texto = re.sub(r"^> .*$", "", texto, flags=re.M).strip()  # remove o aviso de documento simulado do trecho
            if len(texto) < 40:
                continue
            for i, parte in enumerate(_dividir_secao(texto)):
                trechos.append(Trecho(
                    id=f"{arq.stem}#{len(trechos)}", texto=f"{titulo_doc}. {nome_secao}. {parte}",
                    fonte=arq.name, titulo_doc=titulo_doc, secao=nome_secao,
                    tipo_documento=meta.get("tipo_documento", "documento"), falha=meta.get("falha", "geral"),
                    motor_id=int(meta["motor_id"]) if meta.get("motor_id") else None))
    return trechos

def construir_indice(destino: Path | None = None) -> dict:
    destino = destino or config.INDICE_DIR
    destino.mkdir(parents=True, exist_ok=True)
    trechos = carregar_trechos()
    vet = TfidfVectorizer(preprocessor=_preprocessar, ngram_range=(1, 2), stop_words=list(STOPWORDS_PT),
                          sublinear_tf=True, min_df=1, token_pattern=r"(?u)\b[a-z0-9_]+\b")
    matriz = vet.fit_transform([t.texto for t in trechos])
    joblib.dump({"vetorizador": vet, "matriz": matriz, "trechos": [asdict(t) for t in trechos]},
                destino / "indice_tfidf.joblib", compress=3)
    return {"n_trechos": len(trechos), "n_documentos": len({t.fonte for t in trechos}),
            "n_termos": len(vet.vocabulary_)}

class Recuperador:
    def __init__(self, destino: Path | None = None) -> None:
        pacote = joblib.load((destino or config.INDICE_DIR) / "indice_tfidf.joblib")
        self.vet, self.matriz = pacote["vetorizador"], pacote["matriz"]
        self.trechos = [Trecho(**t) for t in pacote["trechos"]]

    def buscar(self, consulta: str, k: int | None = None, falha: str | None = None,
               motor_id: int | None = None, tipo_documento: str | None = None,
               score_minimo: float | None = None, estrito: bool = False) -> list[dict]:
        k = k or config.RAG_TOP_K
        minimo = config.RAG_SCORE_MINIMO if score_minimo is None else score_minimo
        q = self.vet.transform([consulta])
        sim = (self.matriz @ q.T).toarray().ravel()
        # filtros por metadados
        for i, t in enumerate(self.trechos):
            if falha and (t.falha != falha if estrito else t.falha not in (falha, "geral")):
                sim[i] = -1
            if tipo_documento and t.tipo_documento != tipo_documento:
                sim[i] = -1
            if t.tipo_documento == "ficha_ativo" and (motor_id is None or t.motor_id != int(motor_id)):
                sim[i] = -1  # fichas de ativo só são recuperáveis quando o ativo é informado
        ordem = np.argsort(-sim)[:k]
        return [{"score": round(float(sim[i]), 3), "fonte": self.trechos[i].fonte, "titulo": self.trechos[i].titulo_doc,
                 "secao": self.trechos[i].secao, "texto": self.trechos[i].texto, "falha": self.trechos[i].falha}
                for i in ordem if sim[i] >= minimo]

_recuperador: Recuperador | None = None
def recuperador() -> Recuperador:
    global _recuperador
    if _recuperador is None:
        _recuperador = Recuperador()
    return _recuperador
