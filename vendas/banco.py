"""Persistência e consultas SQL em SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .erros import BancoDadosError, DadosInvalidosError
from .gerador import COLUNAS

SQL_CRIAR_TABELA = """
CREATE TABLE IF NOT EXISTS vendas (
    id_venda INTEGER PRIMARY KEY,
    data TEXT NOT NULL,
    regiao TEXT NOT NULL,
    categoria TEXT NOT NULL,
    produto TEXT NOT NULL,
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),
    desconto REAL,
    canal TEXT NOT NULL
)
"""

CONSULTA_RECEITA_CATEGORIA = """
SELECT
    categoria,
    ROUND(SUM(quantidade * preco_unitario * (1 - COALESCE(desconto, 0))), 2) AS receita,
    COUNT(*) AS n_vendas
FROM vendas
GROUP BY categoria
ORDER BY receita DESC
"""


class RepositorioVendas:
    """Grava e consulta vendas em um arquivo SQLite."""

    def __init__(self, caminho: str | Path) -> None:
        self.caminho = str(caminho)

    def _conectar(self) -> sqlite3.Connection:
        try:
            return sqlite3.connect(self.caminho)
        except sqlite3.Error as exc:
            raise BancoDadosError(f"Não foi possível abrir o banco: {exc}") from exc

    def salvar(self, df: pd.DataFrame) -> int:
        """Recria a tabela ``vendas`` e grava o DataFrame. Retorna o total de linhas."""
        faltantes = set(COLUNAS) - set(df.columns)
        if faltantes:
            raise DadosInvalidosError(f"Colunas ausentes: {sorted(faltantes)}")

        dados = df[COLUNAS].copy()
        dados["data"] = pd.to_datetime(dados["data"]).dt.strftime("%Y-%m-%d")

        conexao = self._conectar()
        try:
            with conexao:
                conexao.execute("DROP TABLE IF EXISTS vendas")
                conexao.execute(SQL_CRIAR_TABELA)
                dados.to_sql("vendas", conexao, if_exists="append", index=False)
        except (sqlite3.Error, pd.errors.DatabaseError, ValueError) as exc:
            raise BancoDadosError(f"Falha ao gravar vendas: {exc}") from exc
        finally:
            conexao.close()
        return len(dados)

    def consultar(self, sql: str, parametros: tuple = ()) -> pd.DataFrame:
        """Executa uma consulta SELECT e devolve um DataFrame."""
        conexao = self._conectar()
        try:
            return pd.read_sql_query(sql, conexao, params=parametros)
        except (sqlite3.Error, pd.errors.DatabaseError) as exc:
            raise BancoDadosError(f"Falha na consulta: {exc}") from exc
        finally:
            conexao.close()

    def carregar_todas(self) -> pd.DataFrame:
        """Lê toda a tabela ``vendas`` com a coluna de data convertida."""
        dados = self.consultar("SELECT * FROM vendas")
        dados["data"] = pd.to_datetime(dados["data"])
        return dados

    def receita_por_categoria(self) -> pd.DataFrame:
        """Receita e número de vendas por categoria, calculados em SQL."""
        return self.consultar(CONSULTA_RECEITA_CATEGORIA)
