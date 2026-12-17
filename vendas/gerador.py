"""Geração de dados sintéticos de vendas de varejo."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .erros import DadosInvalidosError

COLUNAS = [
    "id_venda",
    "data",
    "regiao",
    "categoria",
    "produto",
    "quantidade",
    "preco_unitario",
    "desconto",
    "canal",
]

CATALOGO = {
    "Eletrônicos": {"Fone Bluetooth": 180.0, "Carregador Rápido": 90.0, "Caixa de Som": 250.0},
    "Casa": {"Jogo de Panelas": 320.0, "Aspirador Portátil": 210.0, "Luminária LED": 75.0},
    "Esporte": {"Bola de Futebol": 120.0, "Tênis de Corrida": 380.0, "Garrafa Térmica": 60.0},
    "Papelaria": {"Caderno Universitário": 28.0, "Kit de Canetas": 35.0, "Mochila": 150.0},
}

REGIOES = ["Sul", "Sudeste", "Nordeste", "Centro-Oeste", "Norte"]
PESOS_REGIOES = [0.20, 0.40, 0.20, 0.10, 0.10]

CANAIS = ["Loja física", "Site", "Aplicativo"]
PESOS_CANAIS = [0.45, 0.35, 0.20]

DESCONTOS = [0.0, 0.05, 0.10, 0.20]
PESOS_DESCONTOS = [0.60, 0.20, 0.15, 0.05]


class GeradorVendas:
    """Cria um DataFrame de vendas reproduzível a partir de uma semente.

    Os dados são totalmente fictícios. Há sazonalidade (mais vendas em
    novembro e dezembro) e uma pequena taxa de valores nulos em ``desconto``
    para exercitar a limpeza de dados.
    """

    def __init__(
        self,
        semente: int = 42,
        inicio: str = "2025-01-01",
        fim: str = "2025-12-31",
        taxa_nulos: float = 0.01,
    ) -> None:
        if not 0.0 <= taxa_nulos < 1.0:
            raise DadosInvalidosError("taxa_nulos deve estar entre 0 e 1 (exclusive).")
        self.semente = semente
        self.inicio = inicio
        self.fim = fim
        self.taxa_nulos = taxa_nulos

    def _pesos_por_dia(self, datas: pd.DatetimeIndex) -> np.ndarray:
        meses = datas.month.to_numpy()
        pesos = np.ones(len(datas))
        pesos += 0.8 * (meses == 11)
        pesos += 1.2 * (meses == 12)
        return pesos / pesos.sum()

    def gerar(self, n_registros: int = 5000) -> pd.DataFrame:
        """Gera ``n_registros`` vendas sintéticas."""
        if n_registros <= 0:
            raise DadosInvalidosError("n_registros deve ser maior que zero.")

        rng = np.random.default_rng(self.semente)
        datas = pd.date_range(self.inicio, self.fim, freq="D")
        if len(datas) == 0:
            raise DadosInvalidosError("Intervalo de datas vazio.")

        produtos = [
            (categoria, produto, preco)
            for categoria, itens in CATALOGO.items()
            for produto, preco in itens.items()
        ]
        indices = rng.integers(0, len(produtos), size=n_registros)
        categorias = np.array([produtos[i][0] for i in indices])
        nomes = np.array([produtos[i][1] for i in indices])
        precos_base = np.array([produtos[i][2] for i in indices])

        dados = pd.DataFrame(
            {
                "id_venda": np.arange(1, n_registros + 1),
                "data": rng.choice(datas.to_numpy(), size=n_registros, p=self._pesos_por_dia(datas)),
                "regiao": rng.choice(REGIOES, size=n_registros, p=PESOS_REGIOES),
                "categoria": categorias,
                "produto": nomes,
                "quantidade": rng.integers(1, 6, size=n_registros),
                "preco_unitario": np.round(precos_base * rng.normal(1.0, 0.05, n_registros), 2),
                "desconto": rng.choice(DESCONTOS, size=n_registros, p=PESOS_DESCONTOS),
                "canal": rng.choice(CANAIS, size=n_registros, p=PESOS_CANAIS),
            }
        )

        if self.taxa_nulos > 0:
            mascara = rng.random(n_registros) < self.taxa_nulos
            dados.loc[mascara, "desconto"] = np.nan

        dados["data"] = pd.to_datetime(dados["data"])
        return dados[COLUNAS]
