import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pytest
from cenarios import CENARIOS
from forzy.assistente import Assistente
from forzy.resposta import Contexto

@pytest.fixture(scope="module")
def assistente():
    return Assistente(modo="offline")

@pytest.mark.parametrize("c", CENARIOS, ids=[c["id"] for c in CENARIOS])
def test_cenario(assistente, c):
    r = assistente.responder(c["pergunta"], c.get("contexto") or Contexto())
    assert r.status == c["status"]
    usadas = [x["ferramenta"] for x in r.ferramentas]
    for f in c["ferramentas"]:
        assert f in usadas
    for nome, check in c["checks"]:
        assert check(r), nome
