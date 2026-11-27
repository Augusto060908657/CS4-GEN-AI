"""Executa os cenários e grava evidencias/cenarios.json e evidencias/cenarios.md (registro de execução)."""
import json, sys, time
from pathlib import Path
raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz)); sys.path.insert(0, str(raiz / "tests"))
from cenarios import CENARIOS
from forzy.assistente import Assistente
from forzy.resposta import Contexto

a = Assistente(modo="offline")
saida, md = [], ["# Registro de execução dos cenários (modo offline)\n"]
for c in CENARIOS:
    t = time.time()
    r = a.responder(c["pergunta"], c.get("contexto") or Contexto())
    seg = round(time.time() - t, 2)
    usadas = [x["ferramenta"] for x in r.ferramentas]
    res = [(n, bool(f(r))) for n, f in c["checks"]]
    ok = r.status == c["status"] and all(f in usadas for f in c["ferramentas"]) and all(v for _, v in res)
    saida.append(dict(id=c["id"], titulo=c["titulo"], pergunta=c["pergunta"], esperado=c["esperado"], status_esperado=c["status"],
                      status_obtido=r.status, ferramentas=usadas, checks=res, aprovado=ok, tempo_s=seg, resposta=r.texto, fontes=r.fontes))
    md.append(f"## {c['id']} — {c['titulo']}  [{'APROVADO' if ok else 'REPROVADO'}]\n**Entrada:** {c['pergunta']}\n\n**Esperado:** {c['esperado']}\n\n"
              f"**Status:** esperado `{c['status']}`, obtido `{r.status}` · **Ferramentas:** {usadas} · {seg}s\n\n"
              + "\n".join(f"- {'✔' if v else '✘'} {n}" for n, v in res) + f"\n\n**Resposta:**\n\n{r.texto}\n\n**Fontes:** {r.fontes}\n")
(raiz / "evidencias" / "cenarios.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1))
(raiz / "evidencias" / "cenarios.md").write_text("\n".join(md), encoding="utf-8")
for s in saida:
    print(s["id"], "OK " if s["aprovado"] else "FALHA", s["status_obtido"], [n for n, v in s["checks"] if not v])
print(f"{sum(s['aprovado'] for s in saida)}/{len(saida)} aprovados")
