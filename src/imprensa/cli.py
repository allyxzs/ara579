"""CLI do ARA 579 Relações Públicas."""
import argparse
import json
import sys
from datetime import date

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara579",
        description="ARA 579 Relações Públicas — sala de imprensa local: "
                    "releases, contatos, menções e checklist de crise.")
    p.add_argument("--version", action="version",
                   version=f"ara579 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")

    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG de menções por tom")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a sala de imprensa local")
    s.add_argument("--porta", type=int, default=server.PORTA)

    pa = sub.add_parser("painel", help="painel completo de um arquivo JSON")
    pa.add_argument("arquivo", help="JSON {releases, contatos, mencoes, crise}")
    pa.add_argument("--hoje", default=None, help="AAAA-MM-DD (padrão: hoje)")

    cr = sub.add_parser("crise", help="avalia o checklist de crise de um JSON")
    cr.add_argument("arquivo", help="JSON {severidade, checklist} ou painel")

    av = sub.add_parser("avancar", help="avança o status de um release")
    av.add_argument("titulo")
    av.add_argument("status_atual", choices=core.STATUS_RELEASE)
    av.add_argument("novo_status", choices=core.STATUS_RELEASE)

    args = p.parse_args(argv)
    hoje = args.hoje if getattr(args, "hoje", None) else date.today().isoformat()
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "painel":
            _imprimir(core.analisar(core.carregar_json(args.arquivo), hoje))
        elif args.comando == "crise":
            dados = core.carregar_json(args.arquivo)
            crise = dados.get("crise", dados)
            _imprimir(core.avaliar_crise(crise.get("checklist") or [],
                                         crise.get("severidade", "media")))
        elif args.comando == "avancar":
            release = {"titulo": args.titulo, "status": args.status_atual}
            _imprimir(core.avancar_status(release, args.novo_status))
    except (core.ErroImprensa, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
