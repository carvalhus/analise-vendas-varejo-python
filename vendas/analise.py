"""Indicadores e análises de vendas com Pandas e NumPy."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .erros import DadosInvalidosError
from .gerador import COLUNAS

DIMENSOES_VALIDAS = {"regiao", "categoria", "canal", "produto"}


class AnalisadorVendas:
    """Calcula indicadores sobre um DataFrame de vendas.

    A receita de cada venda é ``quantidade * preco_unitario * (1 - desconto)``.
    Descontos nulos são tratados como zero.
    """

    def __init__(self, df: pd.DataFrame) -> None:
        self._validar(df)
        self.df = self._preparar(df)

    @staticmethod
    def _validar(df: pd.DataFrame) -> None:
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DadosInvalidosError("Informe um DataFrame não vazio.")
        faltantes = set(COLUNAS) - set(df.columns)
        if faltantes:
            raise DadosInvalidosError(f"Colunas ausentes: {sorted(faltantes)}")

    @staticmethod
    def _preparar(df: pd.DataFrame) -> pd.DataFrame:
        dados = df.copy()
        dados["data"] = pd.to_datetime(dados["data"], errors="coerce")
        if dados["data"].isna().any():
            raise DadosInvalidosError("Existem datas inválidas no conjunto de dados.")
        dados["desconto"] = dados["desconto"].fillna(0.0)
        dados["receita"] = (
            dados["quantidade"] * dados["preco_unitario"] * (1 - dados["desconto"])
        ).round(2)
        dados["mes"] = dados["data"].dt.to_period("M").astype(str)
        return dados

    def indicadores(self) -> dict:
        """Indicadores gerais do período."""
        receita_total = float(self.df["receita"].sum())
        n_vendas = int(len(self.df))
        return {
            "receita_total": round(receita_total, 2),
            "n_vendas": n_vendas,
            "unidades_vendidas": int(self.df["quantidade"].sum()),
            "ticket_medio": round(receita_total / n_vendas, 2),
            "desconto_medio_pct": round(float(self.df["desconto"].mean()) * 100, 2),
        }

    def receita_por(self, dimensao: str) -> pd.Series:
        """Receita total por regiao, categoria, canal ou produto (ordem decrescente)."""
        if dimensao not in DIMENSOES_VALIDAS:
            raise DadosInvalidosError(
                f"Dimensão inválida: {dimensao!r}. Use uma de {sorted(DIMENSOES_VALIDAS)}."
            )
        return self.df.groupby(dimensao)["receita"].sum().round(2).sort_values(ascending=False)

    def receita_mensal(self) -> pd.Series:
        """Receita por mês, em ordem cronológica."""
        return self.df.groupby("mes")["receita"].sum().round(2).sort_index()

    def crescimento_mensal(self) -> pd.Series:
        """Variação percentual da receita em relação ao mês anterior."""
        return (self.receita_mensal().pct_change() * 100).round(2)

    def top_produtos(self, n: int = 5) -> pd.Series:
        """Os ``n`` produtos com maior receita."""
        if n <= 0:
            raise DadosInvalidosError("n deve ser maior que zero.")
        return self.receita_por("produto").head(n)

    def detectar_outliers(self, z_limite: float = 3.0) -> pd.DataFrame:
        """Vendas cuja receita está a mais de ``z_limite`` desvios padrão da média."""
        valores = self.df["receita"].to_numpy(dtype=float)
        desvio = valores.std()
        if desvio == 0:
            return self.df.iloc[0:0]
        z = (valores - valores.mean()) / desvio
        return self.df[np.abs(z) > z_limite]

    def tabela_cruzada(self) -> pd.DataFrame:
        """Receita por região (linhas) e categoria (colunas)."""
        return self.df.pivot_table(
            index="regiao", columns="categoria", values="receita", aggfunc="sum", fill_value=0.0
        ).round(2)

    def resumo(self) -> dict:
        """Resumo serializável em JSON com os principais resultados."""
        return {
            "indicadores": self.indicadores(),
            "receita_por_categoria": self.receita_por("categoria").to_dict(),
            "receita_por_regiao": self.receita_por("regiao").to_dict(),
            "receita_por_canal": self.receita_por("canal").to_dict(),
            "top_5_produtos": self.top_produtos(5).to_dict(),
            "receita_mensal": self.receita_mensal().to_dict(),
            "mes_de_maior_receita": str(self.receita_mensal().idxmax()),
            "n_outliers_z3": int(len(self.detectar_outliers())),
        }
