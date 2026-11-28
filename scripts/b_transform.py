import logging
from datetime import UTC, datetime

import pandas as pd

logger = logging.getLogger(__name__)

COLUNAS_OBRIGATORIAS = [
    "id",
    "symbol",
    "name",
    "current_price",
    "market_cap",
    "total_volume",
    "price_change_percentage_24h",
]

RENOMEAR = {
    "id": "moeda_id",
    "symbol": "simbolo",
    "name": "nome",
    "current_price": "preco_brl",
    "market_cap": "market_cap",
    "total_volume": "volume_24h",
    "price_change_percentage_24h": "variacao_24h",
}

COLUNAS_NUMERICAS = [
    "preco_brl",
    "market_cap",
    "volume_24h",
    "variacao_24h",
]

COLUNAS_DE_MERCADO = ["preco_brl", "market_cap", "volume_24h"]


def transform_data(data: list[dict]) -> pd.DataFrame:

    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("Nenhum dado foi retornado pela API.")

    ausentes = [coluna for coluna in COLUNAS_OBRIGATORIAS if coluna not in df.columns]
    if ausentes:
        raise ValueError(f"Colunas ausentes na resposta da API: {ausentes}")

    df = df[COLUNAS_OBRIGATORIAS].rename(columns=RENOMEAR)

    for coluna in COLUNAS_NUMERICAS:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    invalidos = int(df[COLUNAS_DE_MERCADO].isna().any(axis=1).sum())
    if invalidos:
        logger.warning("%s linha(s) sem dados de mercado descartada(s).", invalidos)
        df = df.dropna(subset=COLUNAS_DE_MERCADO)

    df["variacao_24h"] = df["variacao_24h"].fillna(0.0)
    df["data_extracao"] = datetime.now(UTC)

    df = df.drop_duplicates(subset=["moeda_id", "data_extracao"]).reset_index(drop=True)

    logger.info("Transformação concluída: %s moedas.", len(df))

    return df
