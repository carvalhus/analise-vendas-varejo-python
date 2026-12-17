import pandas as pd
import pytest

from vendas.gerador import GeradorVendas


@pytest.fixture
def df_gerado() -> pd.DataFrame:
    return GeradorVendas(semente=7).gerar(500)


@pytest.fixture
def df_manual() -> pd.DataFrame:
    """Três vendas com receita conhecida: 180, 100 e 150 (total 430)."""
    return pd.DataFrame(
        {
            "id_venda": [1, 2, 3],
            "data": ["2025-01-10", "2025-01-20", "2025-02-05"],
            "regiao": ["Sul", "Sul", "Norte"],
            "categoria": ["Casa", "Casa", "Esporte"],
            "produto": ["Panela", "Panela", "Bola"],
            "quantidade": [2, 1, 3],
            "preco_unitario": [100.0, 100.0, 50.0],
            "desconto": [0.1, None, 0.0],
            "canal": ["Site", "Loja física", "Aplicativo"],
        }
    )
