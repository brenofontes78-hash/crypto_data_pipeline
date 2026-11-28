import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from c_load import load_data, montar_url_conexao


def dataframe_exemplo(preco: float = 350000.0) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "moeda_id": ["bitcoin", "ethereum"],
            "simbolo": ["btc", "eth"],
            "nome": ["Bitcoin", "Ethereum"],
            "preco_brl": [preco, 18000.0],
            "market_cap": [7e12, 2e12],
            "volume_24h": [1.5e11, 8e10],
            "variacao_24h": [1.5, -2.0],
            "data_extracao": pd.Timestamp("2026-08-21 10:00:00", tz="UTC"),
        }
    )


def criar_engine(tmp_path):
    return create_engine(f"sqlite:///{tmp_path / 'teste.db'}")


def contar_registros(engine) -> int:
    with engine.connect() as conexao:
        return conexao.execute(text("SELECT COUNT(*) FROM precos_crypto")).scalar()


def test_carrega_todos_os_registros(tmp_path):

    engine = criar_engine(tmp_path)

    load_data(dataframe_exemplo(), engine=engine)

    assert contar_registros(engine) == 2


def test_recarga_atualiza_sem_duplicar(tmp_path):

    engine = criar_engine(tmp_path)

    load_data(dataframe_exemplo(), engine=engine)
    load_data(dataframe_exemplo(preco=360000.0), engine=engine)

    assert contar_registros(engine) == 2

    with engine.connect() as conexao:
        preco = conexao.execute(
            text("SELECT preco_brl FROM precos_crypto WHERE moeda_id = 'bitcoin'")
        ).scalar()

    assert preco == pytest.approx(360000.0)


def test_dataframe_vazio_gera_erro():

    with pytest.raises(ValueError, match="Nenhum dado"):
        load_data(pd.DataFrame())


def test_variaveis_ausentes_geram_erro(monkeypatch):

    for nome in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
        monkeypatch.delenv(nome, raising=False)

    with pytest.raises(RuntimeError, match="DB_HOST"):
        montar_url_conexao()


def test_url_escapa_caracteres_especiais(monkeypatch):

    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "5432")
    monkeypatch.setenv("DB_NAME", "cripto")
    monkeypatch.setenv("DB_USER", "etl")
    monkeypatch.setenv("DB_PASSWORD", "senha@123/xyz")

    url = montar_url_conexao()

    assert url.drivername == "postgresql+psycopg2"
    assert url.host == "localhost"
    assert url.port == 5432
    assert url.database == "cripto"
    assert url.password == "senha@123/xyz"
