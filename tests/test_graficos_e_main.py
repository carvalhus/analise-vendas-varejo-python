import json

from main import main
from vendas.analise import AnalisadorVendas
from vendas.graficos import GeradorGraficos


def test_graficos_sao_criados_e_nao_estao_vazios(tmp_path, df_gerado):
    analisador = AnalisadorVendas(df_gerado)
    graficos = GeradorGraficos(tmp_path / "g")
    caminhos = [
        graficos.receita_mensal(analisador.receita_mensal()),
        graficos.receita_por_categoria(analisador.receita_por("categoria")),
        graficos.mapa_calor(analisador.tabela_cruzada()),
    ]
    for caminho in caminhos:
        assert caminho.exists()
        assert caminho.stat().st_size > 1000


def test_fluxo_completo_gera_todos_os_arquivos(tmp_path):
    codigo = main(["--registros", "400", "--semente", "5", "--saida", str(tmp_path)])
    assert codigo == 0
    assert (tmp_path / "dados_sinteticos.csv").exists()
    assert (tmp_path / "vendas.db").exists()
    assert (tmp_path / "graficos" / "receita_mensal.png").exists()
    relatorio = json.loads((tmp_path / "relatorio.json").read_text(encoding="utf-8"))
    assert relatorio["indicadores"]["n_vendas"] == 400


def test_fluxo_completo_e_reproduzivel(tmp_path):
    main(["--registros", "300", "--semente", "9", "--saida", str(tmp_path / "a")])
    main(["--registros", "300", "--semente", "9", "--saida", str(tmp_path / "b")])
    a = (tmp_path / "a" / "relatorio.json").read_text(encoding="utf-8")
    b = (tmp_path / "b" / "relatorio.json").read_text(encoding="utf-8")
    assert a == b


def test_quantidade_invalida_retorna_codigo_de_erro(tmp_path, capsys):
    codigo = main(["--registros", "0", "--saida", str(tmp_path)])
    assert codigo == 1
    assert "Erro" in capsys.readouterr().err
