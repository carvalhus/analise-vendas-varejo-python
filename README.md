# Análise de Vendas de Varejo com Python

Projeto de demonstração de análise de dados com Python, SQLite e visualização, feito com dados 100% sintéticos.

> **Aviso importante:** todos os dados são fictícios e gerados por código. Este projeto foi criado em dezembro de 2026 para compor um portfólio técnico e didático. Não há cliente, empresa real, uso comercial ou histórico de produção associado a ele.

## Contexto

Equipes de varejo costumam receber tabelas de vendas e precisam responder perguntas simples com rapidez: quanto se vendeu, onde, em qual canal, em que mês e quais produtos puxam o resultado. Este projeto reproduz esse cenário de ponta a ponta, em um formato que também serve de material de ensino para Python e análise de dados.

## Problema

Dado um conjunto de 5.000 vendas fictícias de 2025, com sazonalidade e valores nulos propositais, o projeto precisa:

1. gerar os dados de forma reproduzível;
2. gravá-los em um banco SQLite e consultá-los com SQL;
3. limpar e analisar os dados com Pandas e NumPy;
4. produzir indicadores, um relatório em JSON e gráficos.

## Tecnologias

- Python 3.10 ou superior
- NumPy e Pandas para geração, limpeza e análise
- SQLite (módulo `sqlite3`) e SQL para persistência e consulta
- Matplotlib e Seaborn para os gráficos
- Pytest para os testes automatizados

## Participação

**Luis Felipe Carvalho** é o autor e responsável por este projeto de demonstração: definiu o escopo, desenvolveu o código e os testes e documentou o resultado. O desenvolvimento contou com apoio de um assistente de IA (Claude, da Anthropic).

## Resultado demonstrável

Ao executar `python main.py` com a semente padrão (42), nas versões de bibliotecas testadas, o programa produz:

- `saida/dados_sinteticos.csv`: as 5.000 vendas geradas;
- `saida/vendas.db`: o banco SQLite com a tabela `vendas`;
- `saida/relatorio.json`: indicadores e rankings;
- `saida/graficos/`: três gráficos em PNG (receita mensal, receita por categoria e mapa de calor região por categoria);
- uma saída no terminal com os indicadores.

Valores observados na execução de referência:

| Indicador | Valor |
|---|---|
| Número de vendas | 5.000 |
| Receita total (sintética) | R$ 2.283.760,48 |
| Ticket médio | R$ 456,75 |
| Categoria de maior receita | Casa (R$ 750.010,05 em SQL) |
| Mês de maior receita | 2025-12 |

Os valores de receita em SQL e em Pandas diferem em centavos porque o Pandas arredonda a receita de cada venda. Um teste automatizado garante que a diferença permaneça desprezível.

## Estrutura do projeto

```text
analise-vendas-varejo-python/
├── main.py                  # fluxo completo e interface de linha de comando
├── requirements.txt
├── pytest.ini
├── .gitignore
├── README.md
├── vendas/
│   ├── __init__.py
│   ├── erros.py             # exceções do projeto
│   ├── gerador.py           # GeradorVendas: dados sintéticos com NumPy
│   ├── banco.py             # RepositorioVendas: SQLite e consultas SQL
│   ├── analise.py           # AnalisadorVendas: indicadores com Pandas
│   └── graficos.py          # GeradorGraficos: Matplotlib e Seaborn
└── tests/
    ├── conftest.py
    ├── test_gerador.py
    ├── test_banco.py
    ├── test_analise.py
    └── test_graficos_e_main.py
```

## Como executar

1. Instale o Python 3.10 ou superior e o Git.
2. Clone o repositório e entre na pasta:

   ```bash
   git clone https://github.com/carvalhus/analise-vendas-varejo-python.git
   cd analise-vendas-varejo-python
   ```

3. Crie e ative um ambiente virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Linux e macOS
   .venv\Scripts\activate           # Windows
   ```

4. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

5. Execute o projeto:

   ```bash
   python main.py
   ```

   Opções disponíveis: `--registros 8000`, `--semente 7` e `--saida outra_pasta`.

6. Execute os testes:

   ```bash
   pytest
   ```

   A suíte tem 37 testes e deve terminar sem falhas.

## Decisões de projeto

- **POO:** cada responsabilidade tem uma classe (`GeradorVendas`, `RepositorioVendas`, `AnalisadorVendas`, `GeradorGraficos`).
- **Modularização:** um módulo por responsabilidade e um `main.py` que apenas orquestra.
- **Tratamento de exceções:** erros próprios (`DadosInvalidosError`, `BancoDadosError`) e códigos de saída no terminal.
- **Reprodutibilidade:** o gerador usa `numpy.random.default_rng` com semente.
- **SQL e Pandas juntos:** a receita por categoria é calculada nos dois e comparada em teste.
- **Gráficos sem interface:** o backend `Agg` permite rodar em servidores e em testes.

## Limitações

- Os dados são sintéticos. Os padrões (por exemplo, a alta em novembro e dezembro) foram escritos no gerador, então não representam o comportamento de um negócio real.
- O projeto não faz previsão nem inferência estatística. Ele cobre estatística descritiva e detecção simples de valores atípicos.

## Possíveis evoluções

- Painel interativo com Plotly.
- Séries temporais com sazonalidade e previsão.
- Integração contínua com GitHub Actions executando o `pytest`.
