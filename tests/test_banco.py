import pytest

from vendas.analise import AnalisadorVendas
from vendas.banco import RepositorioVendas
from vendas.erros import BancoDadosError, DadosInvalidosError


def test_salvar_e_carregar_preserva_linhas_e_colunas(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    assert repo.salvar(df_gerado) == len(df_gerado)
    carregado = repo.carregar_todas()
    assert len(carregado) == len(df_gerado)
    assert list(carregado.columns) == list(df_gerado.columns)


def test_salvar_novamente_substitui_a_tabela(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    repo.salvar(df_gerado)
    repo.salvar(df_gerado.head(10))
    assert len(repo.carregar_todas()) == 10


def test_salvar_com_colunas_ausentes_levanta_erro(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    with pytest.raises(DadosInvalidosError):
        repo.salvar(df_gerado.drop(columns=["regiao"]))


def test_consulta_invalida_levanta_erro_de_banco(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    repo.salvar(df_gerado)
    with pytest.raises(BancoDadosError):
        repo.consultar("SELECT * FROM tabela_inexistente")


def test_restricao_de_quantidade_positiva_e_respeitada(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    invalido = df_gerado.copy()
    invalido.loc[invalido.index[0], "quantidade"] = 0
    with pytest.raises(BancoDadosError):
        repo.salvar(invalido)


def test_consulta_com_parametros(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    repo.salvar(df_gerado)
    resultado = repo.consultar("SELECT COUNT(*) AS n FROM vendas WHERE quantidade >= ?", (1,))
    assert int(resultado.loc[0, "n"]) == len(df_gerado)


def test_receita_em_sql_confere_com_receita_em_pandas(tmp_path, df_gerado):
    repo = RepositorioVendas(tmp_path / "teste.db")
    repo.salvar(df_gerado)
    sql = repo.receita_por_categoria().set_index("categoria")["receita"]
    pandas_ = AnalisadorVendas(df_gerado).receita_por("categoria")
    for categoria, valor in pandas_.items():
        assert sql[categoria] == pytest.approx(valor, rel=1e-4)
