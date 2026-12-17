"""Executa o fluxo completo: gerar, gravar, consultar, analisar e visualizar."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vendas.analise import AnalisadorVendas
from vendas.banco import RepositorioVendas
from vendas.erros import VendasError
from vendas.gerador import GeradorVendas
from vendas.graficos import GeradorGraficos


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Análise de vendas com dados sintéticos.")
    parser.add_argument("--registros", type=int, default=5000, help="quantidade de vendas geradas")
    parser.add_argument("--semente", type=int, default=42, help="semente do gerador aleatório")
    parser.add_argument("--saida", default="saida", help="pasta onde os arquivos serão gravados")
    return parser


def executar(registros: int, semente: int, saida: Path) -> dict:
    saida.mkdir(parents=True, exist_ok=True)

    dados = GeradorVendas(semente=semente).gerar(registros)
    dados.to_csv(saida / "dados_sinteticos.csv", index=False)

    repositorio = RepositorioVendas(saida / "vendas.db")
    repositorio.salvar(dados)
    receita_sql = repositorio.receita_por_categoria()

    analisador = AnalisadorVendas(repositorio.carregar_todas())
    resumo = analisador.resumo()

    graficos = GeradorGraficos(saida / "graficos")
    graficos.receita_mensal(analisador.receita_mensal())
    graficos.receita_por_categoria(analisador.receita_por("categoria"))
    graficos.mapa_calor(analisador.tabela_cruzada())

    (saida / "relatorio.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("Indicadores gerais")
    for chave, valor in resumo["indicadores"].items():
        print(f"  {chave}: {valor}")
    print("\nReceita por categoria (consulta SQL)")
    print(receita_sql.to_string(index=False))
    print("\nTop 5 produtos por receita")
    print(analisador.top_produtos(5).to_string())
    print(f"\nMês de maior receita: {resumo['mes_de_maior_receita']}")
    print(f"Arquivos gerados em: {saida.resolve()}")
    return resumo


def main(argv: list[str] | None = None) -> int:
    argumentos = criar_parser().parse_args(argv)
    try:
        executar(argumentos.registros, argumentos.semente, Path(argumentos.saida))
    except VendasError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
