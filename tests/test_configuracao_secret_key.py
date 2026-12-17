from __future__ import annotations

import pytest

from app.core.config import Settings

CHAVE_PADRAO = "dev-secret-change-me"


def _configuracao(ambiente: str, chave: str) -> Settings:
    # Settings lê o ambiente quando a classe é definida; a instância nova
    # recebe os valores do teste, sem depender de variáveis de ambiente.
    configuracao = Settings()
    configuracao.environment = ambiente
    configuracao.secret_key = chave
    return configuracao


def test_producao_recusa_a_chave_padrao() -> None:
    with pytest.raises(ValueError, match="APP_SECRET_KEY"):
        _configuracao("production", CHAVE_PADRAO).validate()


def test_producao_recusa_chave_com_31_caracteres() -> None:
    with pytest.raises(ValueError, match="APP_SECRET_KEY"):
        _configuracao("production", "a" * 31).validate()


def test_producao_aceita_chave_com_32_caracteres() -> None:
    _configuracao("production", "b" * 32).validate()


def test_desenvolvimento_avisa_quando_usa_a_chave_padrao() -> None:
    with pytest.warns(UserWarning, match="secret_key padrao"):
        _configuracao("development", CHAVE_PADRAO).validate()
