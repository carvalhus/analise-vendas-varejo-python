import pandas as pd
import pytest

from vendas.erros import DadosInvalidosError
from vendas.gerador import CANAIS, COLUNAS, REGIOES, GeradorVendas


def test_gera_quantidade_e_colunas_esperadas():
    df = GeradorVendas().gerar(300)
    assert len(df) == 300
    assert list(df.columns) == COLUNAS


def test_mesma_semente_gera_mesmos_dados():
    a = GeradorVendas(semente=1).gerar(200)
    b = GeradorVendas(semente=1).gerar(200)
    pd.testing.assert_frame_equal(a, b)


def test_sementes_diferentes_geram_dados_diferentes():
    a = GeradorVendas(semente=1).gerar(200)
    b = GeradorVendas(semente=2).gerar(200)
    assert not a["preco_unitario"].equals(b["preco_unitario"])


def test_valores_dentro_dos_dominios(df_gerado):
    assert df_gerado["quantidade"].between(1, 5).all()
    assert (df_gerado["preco_unitario"] > 0).all()
    assert set(df_gerado["regiao"]).issubset(set(REGIOES))
    assert set(df_gerado["canal"]).issubset(set(CANAIS))
    assert df_gerado["id_venda"].is_unique


def test_datas_dentro_do_intervalo():
    df = GeradorVendas(inicio="2025-03-01", fim="2025-03-31").gerar(200)
    assert df["data"].min() >= pd.Timestamp("2025-03-01")
    assert df["data"].max() <= pd.Timestamp("2025-03-31")


def test_nulos_em_desconto_respeitam_a_taxa():
    com_nulos = GeradorVendas(taxa_nulos=0.2).gerar(2000)
    sem_nulos = GeradorVendas(taxa_nulos=0.0).gerar(2000)
    assert 0.1 < com_nulos["desconto"].isna().mean() < 0.3
    assert sem_nulos["desconto"].isna().sum() == 0


def test_sazonalidade_concentra_vendas_em_novembro_e_dezembro():
    df = GeradorVendas(semente=3).gerar(4000)
    participacao = df["data"].dt.month.isin([11, 12]).mean()
    assert participacao > 0.22  # sem sazonalidade seria cerca de 0,167


@pytest.mark.parametrize("n", [0, -5])
def test_quantidade_invalida_levanta_erro(n):
    with pytest.raises(DadosInvalidosError):
        GeradorVendas().gerar(n)


@pytest.mark.parametrize("taxa", [-0.1, 1.0, 2.0])
def test_taxa_de_nulos_invalida_levanta_erro(taxa):
    with pytest.raises(DadosInvalidosError):
        GeradorVendas(taxa_nulos=taxa)
