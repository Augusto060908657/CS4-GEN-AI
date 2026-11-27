"""Interface de linha de comando.  Uso:  python -m forzy.cli "pergunta"   ou   python -m forzy.cli  (modo interativo)"""
import argparse, sys
from .assistente import Assistente
from .resposta import Contexto

def main() -> None:
    ap = argparse.ArgumentParser(description="Assistente de manutenção preditiva da Forzy")
    ap.add_argument("pergunta", nargs="?", help="Pergunta única. Sem argumento, abre o modo interativo.")
    ap.add_argument("--modo", choices=["auto", "offline", "llm"], default=None)
    ap.add_argument("--motor", type=int, default=None, help="Filtro de ativo (contexto da conversa)")
    args = ap.parse_args()
    a = Assistente(modo=args.modo)
    ctx = Contexto(motor_id=args.motor)
    print(f"[modo: {a.modo}]", file=sys.stderr)
    perguntas = [args.pergunta] if args.pergunta else None
    while True:
        p = perguntas.pop(0) if perguntas else (input("\nPergunta (ou 'sair'): ") if args.pergunta is None else None)
        if p is None or p.strip().lower() in {"sair", "exit", "quit"}:
            break
        r = a.responder(p, ctx)
        ctx = r.contexto or ctx
        print("\n" + r.texto)
        if r.fontes:
            print("\nFontes consultadas:\n" + "\n".join(f"  - {f}" for f in r.fontes))
        if args.pergunta:
            break

if __name__ == "__main__":
    main()
