"""CLI do ARA 950: demo, recomendar, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, PEDIDO_DEMO, grafico_svg, recomendar
from .server import PORTA_PADRAO, servir


def _gb(valor: float) -> str:
    return f"{valor:.2f}".replace(".", ",") + " GB"


def _num(valor: float, casas: int = 1) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def imprimir_resultado(r: dict) -> None:
    ap = r["aparelho"]
    print("ARA 950 — Modelos Pequenos (mochila de bolso)")
    print(AVISO)
    print()
    print(f"aparelho: {ap['nome']} · RAM {ap['ram_gb']:.0f} GB "
          f"(reserva do sistema {_gb(ap['reserva_sistema_gb'])}, "
          f"disponível {_gb(ap['ram_disponivel_gb'])}) · "
          f"banda estimada {ap['banda_gb_s']:.0f} GB/s")
    print(f"tarefa: {r['tarefa']} — {r['tarefa_descricao']} · "
          f"contexto {r['contexto_tokens']} tokens · "
          f"margem de folga {r['margem_folga_pct']:.0f}%")
    print()
    print("NA MOCHILA (cabe com folga, melhor primeiro — estimativas):")
    if not r["na_mochila"]:
        print("  (nada coube com essa folga — tente margem menor ou "
              "aparelho maior)")
    for a in r["na_mochila"]:
        e = a["escolha"]
        marca = "★ recomendado" if a["posicao"] == 1 else f"  #{a['posicao']}"
        print(f"{marca}: {a['nome']} Q{e['bits']} · arquivo {_gb(e['tamanho_gb'])}"
              f" · RAM {_gb(e['ram_necessaria_gb'])} "
              f"(folga {_gb(e['folga_gb'])}) · "
              f"~{_num(e['velocidade_tok_s'])} tok/s · "
              f"aptidão {_num(e['aptidao_estimada'])}/10 · "
              f"pontuação {_num(e['pontuacao'], 2)}")
    print()
    print("FORA DA MOCHILA (não cabe nem na menor quantização):")
    if not r["fora_da_mochila"]:
        print("  (tudo coube)")
    for a in r["fora_da_mochila"]:
        print(f"  {a['nome']}: precisaria de pelo menos "
              f"{_gb(a['menor_ram_possivel_gb'])} de RAM estimada")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara950",
        description=(
            "ARA 950 — Modelos Pequenos (mochila de bolso). IA capaz "
            "rodando no seu bolso, sem nuvem — em estimativas rotuladas "
            "com modelos fictícios; nada é baixado ou executado."))
    parser.add_argument("--version", action="version",
                        version=f"ara950 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="celular médio + conversa (fictício, fixo)")

    p_rec = sub.add_parser(
        "recomendar", help="recomenda a partir de um JSON de aparelho/tarefa")
    p_rec.add_argument("arquivo", nargs="?",
                       help="JSON do pedido (veja exemplo/aparelho.json)")
    p_rec.add_argument("--aparelho", default=None,
                       help="id do catálogo (celular_entrada, celular_medio, "
                            "notebook_leve, notebook_forte, desktop)")
    p_rec.add_argument("--tarefa", default=None)
    p_rec.add_argument("--contexto", type=int, default=None,
                       help="tokens de contexto em uso")
    p_rec.add_argument("--margem-folga-pct", type=float, default=None)

    p_graf = sub.add_parser("grafico", help="SVG da demo: RAM × mochila")
    p_graf.add_argument("arquivo", nargs="?",
                        help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser("serve",
                             help=f"mochila web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(recomendar(PEDIDO_DEMO))
        elif args.comando == "recomendar":
            pedido: dict = {}
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    pedido = json.load(f)
                if not isinstance(pedido, dict):
                    raise ValueError("arquivo precisa conter um objeto JSON")
            if args.aparelho is not None:
                pedido["aparelho"] = args.aparelho
            if args.tarefa is not None:
                pedido["tarefa"] = args.tarefa
            if args.contexto is not None:
                pedido["contexto_tokens"] = args.contexto
            if args.margem_folga_pct is not None:
                pedido["margem_folga_pct"] = args.margem_folga_pct
            imprimir_resultado(recomendar(pedido))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
