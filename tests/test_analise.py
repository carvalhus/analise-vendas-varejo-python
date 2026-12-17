import pandas as pd
import pytest

from vendas.analise import AnalisadorVendas
from vendas.erros import DadosInvalidosError


def test_indicadores_com_valores_conhecidos(df_manual):
    ind = AnalisadorVendas(df_manual).indicadores()
    assert ind["receita_total"] == 430.0
    assert ind["n_vendas"] == 3
    assert ind["unidades_vendidas"] == 6
    assert ind["ticket_medio"] == pytest.approx(143.33, abs=0.01)


def test_desconto_nulo_e_tratado_como_zero(df_manual):
    analisador = AnalisadorVendas(df_manual)
    assert analisador.df.loc[1, "desconto"] == 0.0
    assert analisador.df.loc[1, "receita"] == 100.0


def test_receita_por_regiao_ordenada(df_manual):
    serie = AnalisadorVendas(df_manual).receita_por("regiao")
    assert list(serie.index) == ["Sul", "Norte"]
    assert serie["Sul"] == 280.0


def test_receita_por_dimensao_invalida_levanta_erro(df_manual):
    with pytest.raises(DadosInvalidosError):
        AnalisadorVendas(df_manual).receita_por("cor")


def test_receita_e_crescimento_mensal(df_manual):
    analisador = AnalisadorVendas(df_manual)
    mensal = analisador.receita_mensal()
    assert mensal["2025-01"] == 280.0
    assert mensal["2025-02"] == 150.0
    crescimento = analisador.crescimento_mensal()
    assert pd.isna(crescimento["2025-01"])
    assert crescimento["2025-02"] == pytest.approx(-46.43, abs=0.01)


def test_top_produtos(df_manual):
    top = AnalisadorVendas(df_manual).top_produtos(1)
    assert list(top.index) == ["Panela"]


def test_top_produtos_com_n_invalido(df_manual):
    with pytest.raises(DadosInvalidosError):
        AnalisadorVendas(df_manual).top_produtos(0)


def test_tabela_cruzada_soma_igual_receita_total(df_gerado):
    analisador = AnalisadorVendas(df_gerado)
    assert analisador.tabela_cruzada().to_numpy().sum() == pytest.approx(
        analisador.indicadores()["receita_total"], rel=1e-6
    )


def test_outlier_injetado_e_detectado(df_gerado):
    df = df_gerado.copy()
    df.loc[df.index[0], "quantidade"] = 5000
    outliers = AnalisadorVendas(df).detectar_outliers(z_limite=3.0)
    assert df.loc[df.index[0], "id_venda"] in set(outliers["id_venda"])


def test_sem_variacao_nao_ha_outliers(df_manual):
    df = pd.concat([df_manual.iloc[[0]]] * 5, ignore_index=True)
    df["id_venda"] = range(1, 6)
    assert AnalisadorVendas(df).detectar_outliers().empty


def test_dataframe_vazio_levanta_erro(df_manual):
    with pytest.raises(DadosInvalidosError):
        AnalisadorVendas(df_manual.iloc[0:0])


def test_colunas_ausentes_levantam_erro(df_manual):
    with pytest.raises(DadosInvalidosError):
        AnalisadorVendas(df_manual.drop(columns=["canal"]))


@pytest.mark.filterwarnings("ignore:Could not infer format")
def test_data_invalida_levanta_erro(df_manual):
    df = df_manual.copy()
    df.loc[0, "data"] = "não é data"
    with pytest.raises(DadosInvalidosError):
        AnalisadorVendas(df)


def test_resumo_e_serializavel_em_json(df_gerado):
    import json

    resumo = AnalisadorVendas(df_gerado).resumo()
    texto = json.dumps(resumo, ensure_ascii=False)
    assert "receita_total" in texto
    assert resumo["mes_de_maior_receita"].startswith("2025-")
