import pandas as pd
from datetime import datetime


def transform_data(data):
    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("Nenhum dado foi retornado pela API.")

    colunas_obrigatorias = [
        "id",
        "symbol",
        "name",
        "current_price",
        "market_cap",
        "total_volume",
        "price_change_percentage_24h"
    ]

    colunas_faltantes = [
        col for col in colunas_obrigatorias
        if col not in df.columns
    ]

    if colunas_faltantes:
        raise ValueError(
            f"Colunas ausentes na resposta da API: {colunas_faltantes}"
        )

    df = df[colunas_obrigatorias]

    df = df.rename(columns={
        "id": "moeda_id",
        "symbol": "simbolo",
        "name": "nome",
        "current_price": "preco_brl",
        "market_cap": "market_cap",
        "total_volume": "volume_24h",
        "price_change_percentage_24h": "variacao_24h"
    })

    colunas_numericas = [
        "preco_brl",
        "market_cap",
        "volume_24h",
        "variacao_24h"
    ]

    for col in colunas_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["data_extracao"] = datetime.now()

    return df