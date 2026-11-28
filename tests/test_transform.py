from datetime import UTC

import pytest

from b_transform import transform_data


def moeda(**alteracoes) -> dict:
    base = {
        "id": "bitcoin",
        "symbol": "btc",
        "name": "Bitcoin",
        "current_price": 350000.0,
        "market_cap": 7_000_000_000_000.0,
        "total_volume": 150_000_000_000.0,
        "price_change_percentage_24h": 1.5,
    }
    base.update(alteracoes)
    return base


def test_colunas_sao_renomeadas_e_convertidas():

    df = transform_data([moeda(current_price="350000.5", market_cap="7e12")])

    assert list(df.columns) == [
        "moeda_id",
        "simbolo",
        "nome",
        "preco_brl",
        "market_cap",
        "volume_24h",
        "variacao_24h",
        "data_extracao",
    ]
    assert df["preco_brl"].iloc[0] == pytest.approx(350000.5)
    assert df["market_cap"].iloc[0] == pytest.approx(7e12)


def test_data_de_extracao_usa_utc():

    df = transform_data([moeda()])

    assert df["data_extracao"].dt.tz == UTC


def test_variacao_ausente_vira_zero():

    df = transform_data([moeda(price_change_percentage_24h=None)])

    assert df["variacao_24h"].iloc[0] == 0.0


def test_linha_sem_preco_e_descartada():

    df = transform_data(
        [
            moeda(),
            moeda(id="ethereum", symbol="eth", name="Ethereum", current_price=None),
        ]
    )

    assert len(df) == 1
    assert df["moeda_id"].iloc[0] == "bitcoin"


def test_duplicatas_da_mesma_coleta_sao_removidas():

    df = transform_data([moeda(), moeda()])

    assert len(df) == 1


def test_lista_vazia_gera_erro():

    with pytest.raises(ValueError, match="Nenhum dado"):
        transform_data([])


def test_coluna_ausente_gera_erro():

    dados = moeda()
    del dados["market_cap"]

    with pytest.raises(ValueError, match="market_cap"):
        transform_data([dados])
