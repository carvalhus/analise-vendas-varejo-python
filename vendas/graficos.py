"""Gráficos com Matplotlib e Seaborn."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend sem interface gráfica, adequado para scripts e testes

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


class GeradorGraficos:
    """Gera e salva gráficos em uma pasta de saída."""

    def __init__(self, pasta_saida: str | Path) -> None:
        self.pasta = Path(pasta_saida)
        self.pasta.mkdir(parents=True, exist_ok=True)
        sns.set_theme(style="whitegrid")

    def _salvar(self, figura: plt.Figure, nome: str) -> Path:
        caminho = self.pasta / nome
        figura.tight_layout()
        figura.savefig(caminho, dpi=120)
        plt.close(figura)
        return caminho

    def receita_mensal(self, serie: pd.Series) -> Path:
        figura, eixo = plt.subplots(figsize=(9, 4.5))
        sns.lineplot(x=serie.index.tolist(), y=serie.to_numpy(), marker="o", ax=eixo)
        eixo.set_title("Receita mensal (dados sintéticos)")
        eixo.set_xlabel("Mês")
        eixo.set_ylabel("Receita (R$)")
        eixo.tick_params(axis="x", rotation=45)
        return self._salvar(figura, "receita_mensal.png")

    def receita_por_categoria(self, serie: pd.Series) -> Path:
        figura, eixo = plt.subplots(figsize=(8, 4.5))
        sns.barplot(
            x=serie.to_numpy(), y=serie.index.tolist(), orient="h", color="#2a6f97", ax=eixo
        )
        eixo.set_title("Receita por categoria (dados sintéticos)")
        eixo.set_xlabel("Receita (R$)")
        eixo.set_ylabel("Categoria")
        return self._salvar(figura, "receita_por_categoria.png")

    def mapa_calor(self, tabela: pd.DataFrame) -> Path:
        figura, eixo = plt.subplots(figsize=(8, 4.5))
        sns.heatmap(tabela, annot=True, fmt=".0f", cmap="YlGnBu", ax=eixo)
        eixo.set_title("Receita por região e categoria (R$)")
        eixo.set_xlabel("Categoria")
        eixo.set_ylabel("Região")
        return self._salvar(figura, "mapa_calor_regiao_categoria.png")
