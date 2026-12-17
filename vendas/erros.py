"""Exceções específicas do projeto."""


class VendasError(Exception):
    """Erro base do projeto."""


class DadosInvalidosError(VendasError):
    """Dados ausentes, vazios ou fora do esquema esperado."""


class BancoDadosError(VendasError):
    """Falha ao ler ou gravar no SQLite."""
